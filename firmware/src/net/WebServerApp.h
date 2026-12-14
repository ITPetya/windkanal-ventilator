// SPDX-License-Identifier: MIT
// HTTP and WebSocket interface: operation, telemetry, configuration.
// =====================================================================
// Weboberflaeche und API
//
// Vollstaendige Beschreibung der Schnittstelle: docs/Steuerung-API.md
//
// Aufbau:
//   * statische Dateien aus LittleFS (/www/...), ausgeliefert mit
//     ESPAsyncWebServer
//   * REST unter /api/... fuer alle Befehle und Einstellungen
//   * WebSocket /ws fuer Live-Messwerte (Standard 10 Hz) und die
//     Lebenszeichen der Bedienoberflaeche
//   * OTA ueber POST /api/ota (Firmware) und /api/ota/fs (Oberflaeche),
//     zusaetzlich ArduinoOTA fuer "pio run -t upload" ueber WLAN
//
// Zugriffsschutz: Anmeldung mit Passwort gegen einen gesalzenen
// SHA-256-Hash, danach ein Sitzungsschluessel (128 bit Zufall) als
// Bearer-Token bzw. als Parameter der WebSocket-Adresse. Fehlversuche
// werden gezaehlt und nach kMaxLoginFails fuer kLockoutMs gesperrt.
// Was dieser Schutz nicht leistet, steht in docs/Steuerung-API.md.
//
// Totmann: Jedes Lebenszeichen - WebSocket-Nachricht {"t":"hb"} oder
// POST /api/heartbeat - frischt die Frist auf. Kommt 2 s keines, faehrt
// der Motor herunter. Das gilt fuer die Weboberflaeche genauso wie fuer
// den Messrechner.
// =====================================================================
#pragma once

#include <ArduinoJson.h>
#include <cstdint>
#include <string>
#include <vector>

#include "App.h"
#include "WifiManager.h"

class AsyncWebServer;
class AsyncWebSocket;
class AsyncWebServerRequest;

namespace wk {

/// Sitzungsverwaltung: wenige gleichzeitige Clients (Handy +
/// Messrechner), daher eine einfache Liste.
class SessionStore {
 public:
  static constexpr std::size_t kMaxSessions = 6;
  static constexpr uint32_t kLifetimeMs = 12UL * 3600UL * 1000UL;

  std::string create(uint32_t now_ms);
  bool valid(const std::string& token, uint32_t now_ms);
  void remove(const std::string& token);
  void clear() { sessions_.clear(); }
  std::size_t count() const { return sessions_.size(); }

 private:
  struct Session {
    std::string token;
    uint32_t created_ms = 0;
  };
  std::vector<Session> sessions_;
};

class WebServerApp {
 public:
  static constexpr int kMaxLoginFails = 5;
  static constexpr uint32_t kLockoutMs = 30000;
  // Es gibt kein Standardpasswort. Hier stand bis zur
  // Veroeffentlichung `kDefaultPassword = "windkanal"`. Fuer ein
  // Projekt zum Nachbauen waere das dasselbe wie gar keins: Wer den
  // Quelltext liest, kennt das Passwort jedes Nachbaus. Stattdessen
  // wuerfelt jedes Geraet beim ersten Start seine eigenen - siehe
  // lib/core/Credentials.h.

  void begin(App& app, WifiManager& wifi);
  void loop();

  /// Anzahl verbundener WebSocket-Clients.
  uint32_t clients() const;

 private:
  // --- Hilfen ---------------------------------------------------------
  bool authorized(AsyncWebServerRequest* request);
  void sendJson(AsyncWebServerRequest* request, int code, const std::string& json);
  void sendResult(AsyncWebServerRequest* request, const CommandResult& res);
  void sendUnauthorized(AsyncWebServerRequest* request);

  std::string statusJson();
  std::string infoJson();
  std::string blockedJson();
  JsonDocument featuresJson();
  std::string telemetryJson();

  // --- Handler --------------------------------------------------------
  void registerRoutes();
  void handleCommand(AsyncWebServerRequest* request, const std::string& body);
  void handleConfigPost(AsyncWebServerRequest* request, const std::string& body);
  void handleBlockedPost(AsyncWebServerRequest* request, const std::string& body);
  void handleResonancePost(AsyncWebServerRequest* request, const std::string& body);
  void handleLogin(AsyncWebServerRequest* request, const std::string& body);
  void handlePasswordPost(AsyncWebServerRequest* request, const std::string& body);
  void sendCsv(AsyncWebServerRequest* request);

  void pushTelemetry();
  void pushEvents();

  // Angemeldete WebSocket-Clients. Die Anmeldung laeuft ueber die erste
  // Nachricht ({"t":"auth","token":"..."}), nicht ueber die Adresse:
  // ein Token in der URL landet in Verlauf und Protokollen.
  void rememberClient(uint32_t id);
  void forgetClient(uint32_t id);
  bool clientAuthorized(uint32_t id) const;

  App* app_ = nullptr;
  WifiManager* wifi_ = nullptr;
  AsyncWebServer* server_ = nullptr;
  AsyncWebSocket* ws_ = nullptr;
  SessionStore sessions_;
  std::vector<uint32_t> ws_clients_;

  int login_fails_ = 0;
  uint32_t lockout_until_ms_ = 0;
  uint32_t last_telemetry_ms_ = 0;
  uint32_t last_event_seq_ = 0;
  bool ota_running_ = false;
  /// Steht das Anmeldepasswort noch auf dem gewuerfelten Erstwert?
  /// Solange das so ist, laesst die Oberflaeche nichts anderes zu, als
  /// es zu aendern.
  bool password_is_initial_ = false;

  /// Der Klartext der gewuerfelten Zugangsdaten - nur in der Sitzung
  /// nach dem allerersten Start, damit die Anzeige ihn zeigen kann.
  /// Wird beim Aendern geleert und nie gespeichert.
  std::string initial_ui_pass_;
  std::string initial_ap_pass_;

 public:
  /// Klartext der Erst-Zugangsdaten fuer Anzeige und Konsole, oder
  /// leer. Leer heisst: schon geaendert, oder das Geraet lief vorher
  /// schon einmal.
  const std::string& initialUiPassword() const { return initial_ui_pass_; }
  const std::string& initialApPassword() const { return initial_ap_pass_; }

  /// Muss das Anmeldepasswort noch geaendert werden?
  bool passwordIsInitial() const { return password_is_initial_; }

  // --- Fuer das Zuruecksetzen ueber die serielle Konsole ------------
  //
  // Salz und Pruefsumme werden hier gebildet und nicht in main.cpp
  // nachgebaut: Zwei Stellen, die dasselbe Verfahren kennen, laufen
  // frueher oder spaeter auseinander, und dann passt ein Passwort
  // nicht mehr zu seiner Pruefsumme.
  std::string newSalt() const;
  std::string hashPassword(const std::string& salt,
                           const std::string& password) const;

  /// Nach dem Zuruecksetzen: alle Sitzungen beenden und den Klartext
  /// uebernehmen, damit die Anzeige ihn zeigen kann.
  void forgetSessionsAfterPasswordReset(const std::string& plain);
};

}  // namespace wk
