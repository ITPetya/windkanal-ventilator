// SPDX-License-Identifier: MIT
// Joins a known network, otherwise opens its own access point.
#include "WifiManager.h"

#include "Credentials.h"

#include <Arduino.h>
#include <ESPmDNS.h>
#include <WiFi.h>
#include <esp_sntp.h>

namespace wk {

void WifiManager::begin(Config& cfg, EventLog& log) {
  cfg_ = &cfg;
  log_ = &log;

  WiFi.persistent(false);
  WiFi.setHostname(cfg.net.hostname.c_str());
  WiFi.setAutoReconnect(true);
  // Energiesparen aus: sonst steigt die Latenz der WebSocket-Pakete
  // sprunghaft, und der Totmann wuerde grundlos ausloesen.
  WiFi.setSleep(false);

  bool ok = false;
  if (!cfg.net.sta_ssid.empty()) {
    ok = tryConnect(cfg.net.sta_ssid, cfg.net.sta_pass);
  }
  if (!ok && !cfg.net.sta_ssid2.empty()) {
    ok = tryConnect(cfg.net.sta_ssid2, cfg.net.sta_pass2);
  }
  if (ok) {
    mode_ = NetMode::Station;
    log_->info("net.sta",
               "WLAN verbunden mit " + cfg.net.sta_ssid + ", IP " + ip(),
               millis());
    // Uhrzeit holen, damit das Ereignisprotokoll echte Zeitstempel
    // bekommt. Scheitert das (kein Internet), bleiben die Laufzeiten.
    configTzTime("CET-1CEST,M3.5.0/2,M10.5.0/3", "pool.ntp.org", "time.nist.gov");
  } else {
    startAccessPoint();
  }
  startMdns();
}

bool WifiManager::tryConnect(const std::string& ssid, const std::string& pass) {
  if (ssid.empty()) return false;
  log_->info("net.try", "Verbindungsversuch mit " + ssid, millis());
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid.c_str(), pass.c_str());
  const uint32_t t0 = millis();
  while (millis() - t0 < kConnectTimeoutMs) {
    if (WiFi.status() == WL_CONNECTED) return true;
    delay(200);
  }
  WiFi.disconnect();
  log_->warn("net.fail", ssid + " nicht erreichbar", millis());
  return false;
}

void WifiManager::startAccessPoint() {
  // Fehler 16.12.2026: Der Zugangspunkt startete, bevor die Zugangsdaten
  // geprueft waren (WebServerApp::begin). Fehlte das Passwort oder stand
  // noch ein altes, gewuerfeltes drin, lief das WLAN mit etwas anderem,
  // als die Konsole anzeigte. WPA2 braucht mindestens 8 Zeichen.
  if (cfg_->net.ap_pass.size() < 8) cfg_->net.ap_pass = credentials::kDefaultApPassword;
  WiFi.mode(WIFI_AP);
  const bool ok = WiFi.softAP(cfg_->net.ap_ssid.c_str(), cfg_->net.ap_pass.c_str(),
                              /*channel=*/6, /*ssid_hidden=*/0,
                              /*max_connection=*/4);
  mode_ = ok ? NetMode::AccessPoint : NetMode::Off;
  if (log_ != nullptr) {
    if (ok) {
      log_->warn("net.ap",
                 "Eigener Zugangspunkt \"" + cfg_->net.ap_ssid + "\", IP " + ip(),
                 millis());
    } else {
      log_->error("net.ap", "Zugangspunkt konnte nicht gestartet werden",
                  millis());
    }
  }
}

void WifiManager::startMdns() {
  if (mdns_started_ || cfg_ == nullptr) return;
  if (MDNS.begin(cfg_->net.hostname.c_str())) {
    MDNS.addService("http", "tcp", 80);
    mdns_started_ = true;
  }
}

void WifiManager::reconnect() {
  if (cfg_ == nullptr) return;
  if (!cfg_->net.sta_ssid.empty() && tryConnect(cfg_->net.sta_ssid, cfg_->net.sta_pass)) {
    mode_ = NetMode::Station;
    return;
  }
  if (!cfg_->net.sta_ssid2.empty() &&
      tryConnect(cfg_->net.sta_ssid2, cfg_->net.sta_pass2)) {
    mode_ = NetMode::Station;
    return;
  }
  startAccessPoint();
}

void WifiManager::loop() {
  const uint32_t now = millis();
  if (now - last_check_ms_ < 2000) return;
  last_check_ms_ = now;

  if (mode_ == NetMode::Station) {
    if (WiFi.status() == WL_CONNECTED) {
      disconnected_since_ms_ = 0;
      return;
    }
    if (disconnected_since_ms_ == 0) {
      disconnected_since_ms_ = now;
      log_->warn("net.lost", "WLAN-Verbindung verloren", now);
    }
    // WiFi.setAutoReconnect kuemmert sich; nach kFallbackAfterMs wird
    // auf den eigenen Zugangspunkt gewechselt, damit die Anlage
    // bedienbar bleibt.
    if (now - disconnected_since_ms_ > kFallbackAfterMs) {
      log_->warn("net.fallback",
                 "WLAN dauerhaft weg - eigener Zugangspunkt wird gestartet", now);
      disconnected_since_ms_ = 0;
      mdns_started_ = false;
      startAccessPoint();
      startMdns();
    }
  }
}

bool WifiManager::connected() const {
  if (mode_ == NetMode::Station) return WiFi.status() == WL_CONNECTED;
  return mode_ == NetMode::AccessPoint;
}

std::string WifiManager::ip() const {
  if (mode_ == NetMode::AccessPoint) return WiFi.softAPIP().toString().c_str();
  return WiFi.localIP().toString().c_str();
}

std::string WifiManager::ssid() const {
  if (mode_ == NetMode::AccessPoint) return cfg_ ? cfg_->net.ap_ssid : "";
  return WiFi.SSID().c_str();
}

int WifiManager::rssi() const {
  return (mode_ == NetMode::Station) ? WiFi.RSSI() : 0;
}

std::string WifiManager::describe() const {
  const std::string host = cfg_ ? cfg_->net.hostname : "windkanal";
  switch (mode_) {
    case NetMode::Station:
      return "WLAN \"" + ssid() + "\" (" + std::to_string(rssi()) +
             " dBm) - Bedienung: http://" + ip() + "/ oder http://" + host +
             ".local/";
    case NetMode::AccessPoint:
      return "Eigener Zugangspunkt \"" + ssid() +
             "\" - verbinden und http://" + ip() + "/ oeffnen";
    case NetMode::Off:
    default:
      return "kein Netz";
  }
}

}  // namespace wk
