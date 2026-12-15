// SPDX-License-Identifier: MIT
// Joins a known network, otherwise opens its own access point.
// =====================================================================
// WLAN: bekannte Netze, sonst eigener Zugangspunkt
//
// Ablauf beim Start:
//   1. Sind SSIDs konfiguriert, wird der Reihe nach versucht, sich zu
//      verbinden (je kConnectTimeoutMs, Standard 12 s).
//   2. Gelingt das nicht, wird ein eigener Zugangspunkt aufgespannt
//      (WPA2, Passwort aus der Konfiguration, Standard-SSID
//      "Windkanal-Ventilator"). Damit ist die Anlage auch im Keller
//      ohne vorhandenes WLAN bedienbar.
//   3. mDNS: erreichbar unter http://<hostname>.local (Standard
//      windkanal.local). Auf dem Handy funktioniert das unter iOS
//      direkt, unter Android je nach Version nicht - deshalb wird die
//      IP-Adresse immer auch auf der seriellen Konsole ausgegeben.
//
// Im Betrieb wird die Verbindung ueberwacht und bei Abriss neu
// aufgebaut; faellt das vorhandene WLAN weg, wird nach
// kFallbackAfterMs auf den eigenen Zugangspunkt umgeschaltet, damit die Bedienung nicht
// verloren geht. WICHTIG: Der Verlust der Bedienverbindung fuehrt
// ueber den Totmann (2 s) zum Herunterfahren - das ist Absicht und
// unabhaengig von diesem Modul.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>

#include "Config.h"
#include "EventLog.h"

namespace wk {

enum class NetMode : uint8_t { Off = 0, Station, AccessPoint };

class WifiManager {
 public:
  static constexpr uint32_t kConnectTimeoutMs = 12000;
  static constexpr uint32_t kRetryIntervalMs = 30000;
  static constexpr uint32_t kFallbackAfterMs = 60000;

  void begin(Config& cfg, EventLog& log);
  void loop();

  NetMode mode() const { return mode_; }
  bool connected() const;
  std::string ip() const;
  std::string ssid() const;
  int rssi() const;
  /// Eine Zeile Klartext fuer Konsole und Oberflaeche.
  std::string describe() const;

  /// Erzwingt den eigenen Zugangspunkt (z. B. aus der Oberflaeche).
  void startAccessPoint();
  /// Versucht sofort einen neuen Verbindungsaufbau.
  void reconnect();

 private:
  bool tryConnect(const std::string& ssid, const std::string& pass);
  void startMdns();

  Config* cfg_ = nullptr;
  EventLog* log_ = nullptr;
  NetMode mode_ = NetMode::Off;
  uint32_t last_check_ms_ = 0;
  uint32_t disconnected_since_ms_ = 0;
  bool mdns_started_ = false;
};

}  // namespace wk
