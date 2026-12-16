// SPDX-License-Identifier: MIT
// HTTP and WebSocket interface: operation, telemetry, configuration.
#include "WebServerApp.h"

#include "Credentials.h"
#include "ProjectInfo.h"

#include <ArduinoJson.h>
#include <ArduinoOTA.h>
#include <AsyncTCP.h>
#include <ESPAsyncWebServer.h>
#include <LittleFS.h>
#include <Update.h>
#include <esp_random.h>

#include <cstdio>
#include <memory>

#include "DisplayModel.h"
#include "Sha256.h"

namespace wk {

namespace {

/// Puffer fuer den Rumpf einer POST-Anfrage. ESPAsyncWebServer liefert
/// ihn in Haeppchen; gesammelt wird in einem Objekt am Request.
struct BodyBuffer {
  std::string data;
};

BodyBuffer* bodyOf(AsyncWebServerRequest* request) {
  if (request->_tempObject == nullptr) {
    request->_tempObject = new BodyBuffer();
  }
  return static_cast<BodyBuffer*>(request->_tempObject);
}

std::string randomToken() {
  char buf[33];
  for (int i = 0; i < 4; ++i) {
    const uint32_t r = esp_random();
    std::snprintf(buf + i * 8, 9, "%08x", r);
  }
  return std::string(buf, 32);
}

std::string jsonError(const std::string& message) {
  JsonDocument doc;
  doc["ok"] = false;
  doc["error"] = message;
  std::string out;
  serializeJson(doc, out);
  return out;
}

std::string jsonOk() { return "{\"ok\":true}"; }

/// Liest `field` als Text aus dem Rumpf; leer, wenn nicht vorhanden.
std::string strField(JsonObjectConst o, const char* field) {
  if (o.isNull()) return "";
  const char* v = o[field];
  return (v != nullptr) ? std::string(v) : std::string();
}

/// Bezeichnung des anfordernden Geraets fuer die Anzeige.
///
/// Es gibt keine Benutzerverwaltung - alle teilen sich ein Passwort.
/// Was es gibt, ist die Adresse im Netz, und die reicht fuer den
/// Zweck: Wer am Kasten steht, soll erkennen, ob die Anforderung vom
/// Messrechner oder von einem Handy kommt. Erfinden wir stattdessen
/// einen Namen, waere das die schlechtere Auskunft - sie saehe nach
/// Wissen aus, das niemand hat.
std::string clientName(AsyncWebServerRequest* request) {
  if (request == nullptr) return "unbekannt";
  const IPAddress ip = request->client()->remoteIP();
  char buf[32];
  std::snprintf(buf, sizeof(buf), "%u.%u.%u.%u", ip[0], ip[1], ip[2], ip[3]);
  return std::string("Geraet ") + buf;
}

/// Liest `field` als Zahl. `ok` wird false, wenn das Feld fehlt oder
/// keine Zahl ist.
///
/// Warum nicht `o[field] | 0.0f`: Dieser Ausdruck liefert fuer ein
/// FEHLENDES und fuer ein FALSCH GETYPTES Feld denselben Wert wie fuer
/// eine echte 0. `{"cmd":"throttle","value":"42.3"}` - die Zahl in
/// Anfuehrungszeichen, ein naheliegender Fehler in einem
/// Messrechnerprogramm - waere damit stillschweigend als "Gas 0 %"
/// durchgegangen und haette den Ventilator heruntergefahren, quittiert
/// mit {"ok":true}. Eine Ablehnung mit Klartext ist hier das
/// Freundlichere.
float numField(JsonObjectConst o, const char* field, bool& ok) {
  ok = false;
  if (o.isNull()) return 0.0f;
  JsonVariantConst v = o[field];
  if (v.isNull() || !v.is<float>()) return 0.0f;
  ok = true;
  return v.as<float>();
}

}  // namespace

// =====================================================================
// Sitzungen
// =====================================================================

std::string SessionStore::create(uint32_t now_ms) {
  if (sessions_.size() >= kMaxSessions) sessions_.erase(sessions_.begin());
  Session s;
  s.token = randomToken();
  s.created_ms = now_ms;
  sessions_.push_back(s);
  return s.token;
}

bool SessionStore::valid(const std::string& token, uint32_t now_ms) {
  if (token.size() != 32) return false;
  for (auto it = sessions_.begin(); it != sessions_.end();) {
    if (now_ms - it->created_ms > kLifetimeMs) {
      it = sessions_.erase(it);
    } else {
      ++it;
    }
  }
  for (const Session& s : sessions_) {
    if (constantTimeEquals(s.token, token)) return true;
  }
  return false;
}

void SessionStore::remove(const std::string& token) {
  for (auto it = sessions_.begin(); it != sessions_.end(); ++it) {
    if (it->token == token) {
      sessions_.erase(it);
      return;
    }
  }
}

void WebServerApp::rememberClient(uint32_t id) {
  for (uint32_t existing : ws_clients_) {
    if (existing == id) return;
  }
  if (ws_clients_.size() >= SessionStore::kMaxSessions) {
    ws_clients_.erase(ws_clients_.begin());
  }
  ws_clients_.push_back(id);
}

void WebServerApp::forgetClient(uint32_t id) {
  for (auto it = ws_clients_.begin(); it != ws_clients_.end(); ++it) {
    if (*it == id) {
      ws_clients_.erase(it);
      return;
    }
  }
}

bool WebServerApp::clientAuthorized(uint32_t id) const {
  for (uint32_t existing : ws_clients_) {
    if (existing == id) return true;
  }
  return false;
}

// =====================================================================
// Start
// =====================================================================

/// Steht das Anmeldepasswort noch auf dem Standardwert?
///
/// Gerechnet, nicht gemerkt: Pruefsumme des Standardworts mit dem
/// gespeicherten Salz gegen die gespeicherte Pruefsumme. Dadurch
/// stimmt die Antwort auch dann noch, wenn jemand den Standardwert
/// spaeter wieder einstellt - und es gibt keinen zweiten Schalter in
/// der Konfiguration, der dazu im Widerspruch stehen koennte.
bool WebServerApp::usesDefaultPassword() const {
  const NetConfig& net = app_->config().net;
  if (net.ui_pass_hash.empty()) return false;
  return constantTimeEquals(
      passwordHash(net.ui_pass_salt, credentials::kDefaultUiPassword),
      net.ui_pass_hash);
}

void WebServerApp::begin(App& app, WifiManager& wifi) {
  app_ = &app;
  wifi_ = &wifi;

  NetConfig& net = app_->config().net;

  // --- Zugangsdaten beim Start ---------------------------------------
  //
  // Fehlende Passwoerter bekommen ihren Standardwert (Oberflaeche
  // "windkanal", Zugangspunkt "windkanal24"); das OTA-Passwort wird
  // weiterhin gewuerfelt. Die Begruendung steht in Credentials.h.
  //
  // Dazu die Rueckwanderung: Geraete, die mit der Zwischenfassung
  // gelaufen sind, tragen ein gewuerfeltes Erstpasswort, das niemand
  // mehr kennt (gespeichert ist nur die Pruefsumme). Ein solches
  // Geraet waere nach dem Update nicht mehr erreichbar. Steht
  // `ui_pass_initial` noch, wird das Anmeldepasswort deshalb beim
  // Start auf den Standardwert zurueckgesetzt.
  //
  // Dass das Zuruecksetzen den Zugang oeffnet, ist beabsichtigt: Das
  // Passwort, das es ersetzt, kennt niemand - es schuetzt also
  // niemanden, es sperrt nur aus.
  const bool need_ui = net.ui_pass_hash.empty();
  const bool need_ap = net.ap_pass.empty();
  const bool need_ota = net.ota_pass.empty();
  // Ein Altbestand: Hash vorhanden, aber noch der gewuerfelte Erstwert.
  const bool rolled_ui = !need_ui && net.ui_pass_initial;
  // Beim Zugangspunkt geht es nicht ueber ein Merkmal in der
  // Konfiguration, sondern ueber die Form: looksGenerated() trifft nur
  // auf den gewuerfelten Vorrat in Vierergruppen zu. Ein selbst
  // gesetztes Passwort faellt da praktisch nie hinein - und wenn, dann
  // nur zusammen mit einem noch gewuerfelten Anmeldepasswort.
  const bool rolled_ap = rolled_ui && credentials::looksGenerated(net.ap_pass);

  if (need_ui || need_ap || need_ota || rolled_ui || rolled_ap) {
    const credentials::Initial fresh = credentials::makeInitial(
        &esp_random, need_ui || rolled_ui, need_ap || rolled_ap, need_ota);
    if (need_ui || rolled_ui) {
      net.ui_pass_salt = randomToken();
      net.ui_pass_hash = passwordHash(net.ui_pass_salt, fresh.ui);
    }
    if (need_ap || rolled_ap) {
      net.ap_pass = fresh.ap;
      // Der Zugangspunkt laeuft schon (WifiManager::begin kommt vorher) -
      // mit dem alten Passwort. Neu starten, damit gilt, was angezeigt wird.
      if (wifi_ != nullptr && wifi_->mode() == NetMode::AccessPoint) wifi_->startAccessPoint();
    }
    if (need_ota) net.ota_pass = fresh.ota;
    // Das Merkmal aus der Zwischenfassung wird nicht mehr gefuehrt.
    // Ob der Standardwert gilt, steht im Hash, nicht in einem Schalter,
    // der auseinanderlaufen kann.
    net.ui_pass_initial = false;
    app_->storage().saveConfig(app_->config(), app_->log());
    if (rolled_ui) {
      app_->log().warn(
          "web.password_default",
          "Gewuerfeltes Erstpasswort gefunden - Anmeldepasswort auf den "
          "Standardwert zurueckgesetzt, in der Oberflaeche aendern",
          millis());
    } else if (need_ui) {
      app_->log().warn(
          "web.password_default",
          "Erster Start: Anmeldepasswort steht auf dem Standardwert - in "
          "der Oberflaeche aendern",
          millis());
    }
  }
  password_is_initial_ = usesDefaultPassword();

  server_ = new AsyncWebServer(80);
  ws_ = new AsyncWebSocket("/ws");
  registerRoutes();
  server_->begin();

  // --- OTA ueber espota (pio run -e esp32_stufe1-ota -t upload) ------
  ArduinoOTA.setHostname(net.hostname.c_str());
  if (!net.ota_pass.empty()) ArduinoOTA.setPassword(net.ota_pass.c_str());
  ArduinoOTA.onStart([this]() {
    // Sicherheitsregel: ein Update nur im gesperrten Zustand.
    app_->log().warn("ota.start", "OTA-Update ueber espota begonnen", millis());
    app_->controller().emergencyStop(millis());
    app_->esc().idle();
    ota_running_ = true;
  });
  ArduinoOTA.onEnd([this]() {
    app_->log().info("ota.end", "OTA-Update fertig, Neustart", millis());
  });
  ArduinoOTA.onError([this](ota_error_t err) {
    app_->log().error("ota.error",
                      "OTA-Fehler " + std::to_string(static_cast<int>(err)),
                      millis());
    ota_running_ = false;
  });
  ArduinoOTA.begin();

  app_->log().info("web.start",
                   "Weboberflaeche auf Port 80, WebSocket /ws", millis());
}

void WebServerApp::loop() {
  ArduinoOTA.handle();
  if (ota_running_) return;
  pushTelemetry();
  pushEvents();
  // Abgemeldete Clients aufraeumen
  // Hoechstens 3 Verbindungen: Nach einem Neuladen der Seite bleibt die
  // alte Verbindung sonst stehen, bis TCP sie aufgibt, und sammelt Daten.
  if (ws_ != nullptr) ws_->cleanupClients(3);
}

uint32_t WebServerApp::clients() const {
  return (ws_ != nullptr) ? ws_->count() : 0;
}

// =====================================================================
// Antworthilfen
// =====================================================================

void WebServerApp::sendJson(AsyncWebServerRequest* request, int code,
                            const std::string& json) {
  AsyncWebServerResponse* r =
      request->beginResponse(code, "application/json; charset=utf-8", json.c_str());
  r->addHeader("Cache-Control", "no-store");
  request->send(r);
}

void WebServerApp::sendResult(AsyncWebServerRequest* request,
                              const CommandResult& res) {
  if (res.ok) {
    sendJson(request, 200, jsonOk());
  } else {
    sendJson(request, 409, jsonError(res.reason));
  }
}

void WebServerApp::sendUnauthorized(AsyncWebServerRequest* request) {
  sendJson(request, 401, jsonError("nicht angemeldet"));
}

bool WebServerApp::authorized(AsyncWebServerRequest* request) {
  std::string token;
  if (request->hasHeader("Authorization")) {
    const String h = request->header("Authorization");
    if (h.startsWith("Bearer ")) token = h.substring(7).c_str();
  }
  if (token.empty() && request->hasParam("t")) {
    token = request->getParam("t")->value().c_str();
  }
  return sessions_.valid(token, millis());
}

// =====================================================================
// Statusdaten
// =====================================================================

std::string WebServerApp::telemetryJson() {
  JsonDocument doc;
  doc["t"] = "tel";
  const ControllerStatus& st = app_->controller().status();
  const SensorSnapshot& s = app_->sensors().snapshot();

  doc["ms"] = millis();
  // Boot-Kennung und Laufzeit in JEDER Telemetrie. Damit erkennt die
  // Oberflaeche einen Neustart der Steuerung sicher und sofort - und
  // unterscheidet ihn von einer abgelaufenen Sitzung, einer
  // abgerissenen WebSocket-Verbindung oder einem Browser, der im
  // Hintergrund gedrosselt wurde. Die drei sehen sonst gleich aus.
  doc["boot_id"] = app_->boot().boot_id;
  doc["uptime_s"] = millis() / 1000u;
  doc["state"] = toString(st.state);
  doc["mode"] = toString(st.mode);
  doc["enabled"] = st.enabled;

  // Freigabe. Sie steht in der Telemetrie und nicht nur im Status,
  // weil die Restzeiten laufend herunterzaehlen - wer anfordert, soll
  // nicht raten muessen, wie lange er noch hat.
  {
    const ReleaseGate& g = app_->release();
    const uint32_t now_ms = millis();
    // --- Schutzeinrichtungen -----------------------------------------
  JsonObject gd = doc["guards"].to<JsonObject>();
  gd["enabled"] = app_->config().guards.enabled;
  gd["mounted"] = app_->guards().mounted();
  gd["raw_closed"] = app_->guards().rawClosed();

  JsonObject rel = doc["release"].to<JsonObject>();
    rel["state"] = toString(g.state());
    rel["text"] = releaseStateText(g.state());
    rel["granted"] = g.releaseGranted();
    rel["active"] = App::releaseGateActive();
    rel["remaining_ms"] = g.remainingMs(now_ms);
    rel["display"] = g.displayPresent(now_ms);
    rel["no_display_ok"] = g.allowWithoutDisplay();
    if (g.lastEnd() != ReleaseEnd::None) {
      rel["last_end"] = releaseEndCode(g.lastEnd());
      rel["last_end_text"] = releaseEndText(g.lastEnd());
    }
    const ReleasePrompt p = g.prompt(now_ms);
    if (p.active) {
      JsonObject pr = rel["prompt"].to<JsonObject>();
      pr["reconfirm"] = p.is_reconfirm;
      pr["remaining_ms"] = p.remaining_ms;
      pr["who"] = p.who;
    }
  }

  doc["test_mode"] = st.test_mode;
  doc["sweep"] = st.sweep_active;
  doc["n_req"] = st.n_request_rpm;
  doc["n_set"] = st.n_target_rpm;
  doc["n_cmd"] = st.n_cmd_rpm;
  doc["n_act"] = s.n_valid ? s.n_rpm : 0.0f;
  doc["n_valid"] = s.n_valid;
  doc["n_limit"] = st.n_limit_rpm;
  doc["n_trip"] = st.n_trip_rpm;
  doc["thr"] = st.throttle_pct;
  doc["thr_req"] = st.throttle_request_pct;
  // Gasgrenze: in Stufe 1 die einzige Drehzahlbegrenzung, deshalb
  // immer mitgesendet.
  doc["thr_limit"] = st.throttle_limit_pct;
  doc["esc_us"] = app_->esc().lastUs();
  doc["u"] = s.voltage_v;
  doc["i"] = s.current_a;
  doc["p"] = s.power_w;
  doc["pwr_valid"] = s.power_valid;
  doc["vib"] = s.vib_rms_g;
  doc["vib_peak"] = s.vib_peak_g;
  doc["vib_o1"] = s.vib_order1_g;
  doc["vib_ob"] = s.vib_order9_g;
  doc["vib_valid"] = s.vib_valid;
  doc["temp"] = s.temp_c;
  doc["temp_valid"] = s.temp_valid;
  doc["vib_blade_valid"] = s.vib_blade_valid;
  doc["warn"] = st.warnings;
  doc["adj"] = st.setpoint_adjusted;
  doc["trav"] = st.traversing;
  doc["arm_ms"] = st.arming_remaining_ms;
  doc["hb_ms"] = st.heartbeat_age_ms;
  doc["fault"] = toString(st.fault.code);
  if (st.fault.active()) {
    doc["fault_text"] = faultText(st.fault.code);
    doc["fault_value"] = st.fault.value;
    doc["fault_limit"] = st.fault.limit;
    doc["fault_sev"] = toString(st.fault.severity);
  }
  JsonObject pid = doc["pid"].to<JsonObject>();
  pid["ff"] = st.pid.ff;
  pid["p"] = st.pid.p;
  pid["i"] = st.pid.i;
  pid["d"] = st.pid.d;
  pid["sat"] = st.pid.saturated;

  if (app_->runner().active() || app_->runner().hasResult()) {
    JsonObject sw = doc["sweep_state"].to<JsonObject>();
    sw["phase"] = toString(app_->runner().phase());
    sw["progress"] = app_->runner().progress();
    sw["step"] = app_->runner().sweep().stepIndex();
    sw["steps"] = app_->runner().sweep().stepCount();
    sw["n"] = app_->runner().sweep().setpointRpm();
  }
  std::string out;
  serializeJson(doc, out);
  return out;
}

std::string WebServerApp::statusJson() {
  // Fuer REST: Telemetrie + Sperrbereiche + Hinweise
  JsonDocument doc;
  deserializeJson(doc, telemetryJson());
  doc["t"] = "status";
  doc["password_is_initial"] = password_is_initial_;
  doc["simulate"] = app_->sensors().simulating();
  doc["clients"] = clients();
  doc["features"] = featuresJson();

  // Startgrund auch im Status: Nach einem Neustart holt sich die
  // Oberflaeche als erstes /api/status - sie soll dort sofort sagen
  // koennen, WARUM sie neu anmelden musste.
  JsonObject boot = doc["boot"].to<JsonObject>();
  boot["id"] = app_->boot().boot_id;
  boot["cause"] = app_->boot().code();
  boot["text"] = app_->boot().text();
  boot["suspicious"] = app_->boot().suspicious();
  boot["restarts"] = app_->boot().restarts_since_power_on;
  boot["supply_suspect"] = app_->boot().looksLikeSupplyProblem();

  JsonArray b = doc["blocked"].to<JsonArray>();
  for (const BlockedRange& r : app_->config().blocked.all()) {
    JsonObject o = b.add<JsonObject>();
    o["lo"] = r.lo_rpm;
    o["hi"] = r.hi_rpm;
    o["auto"] = r.automatic;
    o["label"] = r.label;
  }
  std::string out;
  serializeJson(doc, out);
  return out;
}

/// Welche Messgroessen und Funktionen es gerade gibt. Die Oberflaeche
/// blendet danach aus, was in dieser Ausbaustufe nicht existiert -
/// besser als Felder mit 0,00 zu zeigen, die keine Messung sind.
JsonDocument WebServerApp::featuresJson() {
  const Features& f = app_->config().features;
  const SensorDiagnostics& d = app_->sensors().diagnostics();
  JsonDocument doc;
  doc["stage"] = d.build_stage;
  doc["speed"] = f.speed;
  doc["power"] = f.power;
  doc["vibration"] = f.vibration;
  doc["temperature"] = f.temperature;
  doc["speed_control"] = f.speedControl();
  doc["resonance"] = f.resonance();
  doc["blade_order"] = f.vibration && d.blade_order_measurable;
  doc["simulate"] = d.simulating;
  return doc;
}

std::string WebServerApp::blockedJson() {
  JsonDocument doc;
  doc["n_min"] = app_->config().limits.n_min_run_rpm;
  doc["n_max"] = app_->config().limits.n_max_normal_rpm;
  doc["n_max_test"] = app_->config().limits.n_max_test_rpm;
  doc["snap_margin"] = BlockedRanges::kSnapMargin;
  JsonArray b = doc["ranges"].to<JsonArray>();
  for (const BlockedRange& r : app_->config().blocked.all()) {
    JsonObject o = b.add<JsonObject>();
    o["lo"] = r.lo_rpm;
    o["hi"] = r.hi_rpm;
    o["auto"] = r.automatic;
    o["label"] = r.label;
  }
  std::string out;
  serializeJson(doc, out);
  return out;
}

std::string WebServerApp::infoJson() {
  JsonDocument doc;
  const SensorDiagnostics& d = app_->sensors().diagnostics();
  const RuntimeStats& r = app_->stats();

  // --- Projekt und Lizenz -------------------------------------------
  // Steht in /api/info, damit die Oberflaeche Titel, Version und
  // BETA-Kennzeichen nicht selbst kennen muss - sonst muesste man sie
  // bei jeder Version an zwei Stellen nachziehen.
  JsonObject prj = doc["project"].to<JsonObject>();
  prj["name"] = project::name();
  prj["name_en"] = project::nameEn();
  prj["version"] = project::version();
  prj["beta"] = project::isBeta();
  prj["beta_tag"] = project::betaTag();
  prj["beta_notice_de"] = project::betaNoticeDe();
  prj["beta_notice_en"] = project::betaNoticeEn();
  prj["license"] = project::license();
  prj["url"] = project::url();

  // Auch hier, nicht nur in /api/status und in der Antwort auf die
  // Anmeldung: Die Oberflaeche holt /api/info bei jedem Neuladen, und
  // nur so steht der Hinweisstreifen "Standardpasswort aktiv" auch
  // nach einem Neuladen wieder da. Gesperrt wird dadurch nichts.
  doc["password_is_initial"] = password_is_initial_;

  // Die freigegebene Gasgrenze, damit die Oberflaeche sie benennen
  // kann statt sie nachzurechnen.
  JsonObject appr = doc["approved"].to<JsonObject>();
  appr["throttle_pct"] = Limits::kApprovedThrottlePct;
  appr["rpm"] = Limits::kApprovedRpm;

  doc["firmware"] = std::string(__DATE__) + " " + __TIME__;
  doc["chip"] = ESP.getChipModel();
  doc["cores"] = ESP.getChipCores();
  doc["flash_kb"] = ESP.getFlashChipSize() / 1024;
  doc["psram_kb"] = ESP.getPsramSize() / 1024;
  doc["sketch_kb"] = ESP.getSketchSize() / 1024;
  doc["sketch_free_kb"] = ESP.getFreeSketchSpace() / 1024;
  doc["fs_used_kb"] = app_->storage().usedBytes() / 1024;
  doc["fs_total_kb"] = app_->storage().totalBytes() / 1024;

  JsonObject net = doc["net"].to<JsonObject>();
  net["mode"] = (wifi_->mode() == NetMode::Station) ? "sta" : "ap";
  net["ssid"] = wifi_->ssid();
  net["ip"] = wifi_->ip();
  net["rssi"] = wifi_->rssi();
  net["hostname"] = app_->config().net.hostname;
  net["clients"] = clients();
  net["text"] = wifi_->describe();

  doc["stage"] = d.build_stage;
  doc["build_env"] = Features::buildEnv();
  doc["features"] = featuresJson();
  doc["throttle_limit_pct"] = app_->config().throttleLimitPct(false);
  doc["throttle_limit_test_pct"] = app_->config().throttleLimitPct(true);

  // --- Start und Laufzeit -------------------------------------------
  // Hierher schaut, wer wissen will, warum die Sitzung weg war.
  // Welche Werte die Anzeige kennt - mit Beschriftung, damit die
  // Oberflaeche die Liste nicht selbst fuehren muss. Zwei Listen
  // wuerden auseinanderlaufen, und die falsche stuende dann zur
  // Auswahl.
  JsonArray dk = doc["display_keys"].to<JsonArray>();
  for (const std::string& k : DisplayModel::allKeys()) {
    JsonObject e = dk.add<JsonObject>();
    e["key"] = k;
    e["label"] = DisplayModel::labelFor(k);
  }

  JsonObject boot = doc["boot"].to<JsonObject>();
  boot["id"] = app_->boot().boot_id;
  boot["cause"] = app_->boot().code();
  boot["text"] = app_->boot().text();
  boot["suspicious"] = app_->boot().suspicious();
  boot["restarts"] = app_->boot().restarts_since_power_on;
  boot["supply_suspect"] = app_->boot().looksLikeSupplyProblem();
  boot["uptime_s"] = r.uptime_s;

  JsonObject sen = doc["sensors"].to<JsonObject>();
  // `*_built` sagt, ob der Treiber ueberhaupt einkompiliert ist. Fehlt
  // er, ist "nicht erkannt" keine Stoerung, sondern die Ausbaustufe.
  sen["hall_built"] = d.hall_built;
  sen["ina_built"] = d.ina_built;
  sen["adxl_built"] = d.adxl_built;
  sen["ds18b20_built"] = d.ds18b20_built;
  sen["i2c_hz"] = d.i2c_hz;
  sen["ina226"] = d.ina_present;
  sen["ina_cal"] = d.ina_calibration;
  sen["adxl345"] = d.adxl_present;
  sen["adxl_addr"] = d.adxl_address;
  sen["adxl_odr_hz"] = d.adxl_odr_hz;
  sen["adxl_aliasfree_rpm"] = d.adxl_max_aliasfree_rpm;
  sen["blade_order_measurable"] = d.blade_order_measurable;
  sen["ds18b20"] = d.ds18b20_present;
  sen["ds18b20_rom"] = d.ds18b20_rom;
  sen["hall_pulses"] = d.hall_pulses;
  sen["hall_glitches"] = d.hall_glitches;
  sen["hall_age_ms"] = d.hall_age_ms;
  sen["vib_windows"] = d.vib_windows;
  sen["vib_overruns"] = d.vib_overruns;
  sen["simulate"] = d.simulating;

  JsonObject run = doc["runtime"].to<JsonObject>();
  run["uptime_s"] = r.uptime_s;
  run["control_ticks"] = r.control_ticks;
  run["control_overruns"] = r.control_overruns;
  run["max_tick_us"] = r.max_tick_us;
  run["free_heap"] = r.free_heap;
  run["min_free_heap"] = r.min_free_heap;
  run["csv_rows"] = app_->csv().size();
  run["csv_capacity"] = app_->csv().capacity();

  std::string out;
  serializeJson(doc, out);
  return out;
}

// =====================================================================
// Routen
// =====================================================================

void WebServerApp::registerRoutes() {
  AsyncWebServer& srv = *server_;

  // --- WebSocket ------------------------------------------------------
  ws_->onEvent([this](AsyncWebSocket* server, AsyncWebSocketClient* client,
                      AwsEventType type, void* arg, uint8_t* data, size_t len) {
    const uint32_t now = millis();
    if (type == WS_EVT_CONNECT) {
      // Angemeldet wird mit der ERSTEN Nachricht ({"t":"auth",...}).
      // Das Token steht damit nicht in der Adresszeile und landet
      // nicht in Verlauf oder Serverprotokoll.
      client->text("{\"t\":\"hello\",\"auth_required\":true}");
      return;
    }
    if (type == WS_EVT_DISCONNECT || type == WS_EVT_ERROR) {
      forgetClient(client->id());
      return;
    }
    if (type != WS_EVT_DATA || data == nullptr) return;

    JsonDocument doc;
    if (deserializeJson(doc, data, len)) return;
    const std::string kind = doc["t"] | "";

    if (kind == "auth") {
      const std::string token = doc["token"] | "";
      if (sessions_.valid(token, now)) {
        rememberClient(client->id());
        client->text("{\"t\":\"auth\",\"ok\":true}");
        client->text(statusJson().c_str());
      } else {
        client->text("{\"t\":\"auth\",\"ok\":false}");
        client->close(1008, "unauthorized");
      }
      return;
    }
    // Ohne Anmeldung wird nichts ausgefuehrt - auch kein Lebenszeichen.
    if (!clientAuthorized(client->id())) {
      client->text("{\"t\":\"auth\",\"ok\":false}");
      return;
    }

    if (kind == "hb") {
      // Lebenszeichen - das Herzstueck der Totmann-Funktion
      app_->controller().heartbeat(now);
      return;
    }
    if (!app_->lock(20)) return;
    CommandResult res = CommandResult::accept();
    if (kind == "sp" || kind == "th") {
      bool num = false;
      const float v = numField(doc.as<JsonObjectConst>(), "v", num);
      if (!num) {
        res = CommandResult::reject("v fehlt oder ist keine Zahl");
      } else if (kind == "sp") {
        res = app_->controller().setSpeedSetpoint(v, now);
      } else {
        res = app_->controller().setThrottleSetpoint(v, now);
      }
    } else if (kind == "stop") {
      res = app_->controller().stop(now);
    } else if (kind == "estop") {
      res = app_->controller().emergencyStop(now);
    }
    app_->controller().heartbeat(now);
    app_->unlock();
    if (!res.ok) {
      JsonDocument ack;
      ack["t"] = "ack";
      ack["ok"] = false;
      ack["error"] = res.reason;
      std::string out;
      serializeJson(ack, out);
      client->text(out.c_str());
    }
  });
  srv.addHandler(ws_);

  // --- Anmeldung (ohne Token erreichbar) ------------------------------
  srv.on(
      "/api/login", HTTP_POST,
      [this](AsyncWebServerRequest* r) {
        BodyBuffer* b = bodyOf(r);
        handleLogin(r, b->data);
      },
      nullptr,
      [](AsyncWebServerRequest* r, uint8_t* data, size_t len, size_t index,
         size_t total) {
        BodyBuffer* b = bodyOf(r);
        if (index == 0) b->data.clear();
        b->data.append(reinterpret_cast<const char*>(data), len);
      });

  srv.on("/api/logout", HTTP_POST, [this](AsyncWebServerRequest* r) {
    if (r->hasParam("t")) sessions_.remove(r->getParam("t")->value().c_str());
    sendJson(r, 200, jsonOk());
  });

  // --- Lesen ----------------------------------------------------------
  auto guarded = [this](std::function<std::string()> producer) {
    return [this, producer](AsyncWebServerRequest* r) {
      if (!authorized(r)) {
        sendUnauthorized(r);
        return;
      }
      sendJson(r, 200, producer());
    };
  };

  // --- /api/alive: ohne Anmeldung ------------------------------------
  // Der einzige Endpunkt ohne Token, und zwar aus einem Grund: Wenn die
  // Sitzung weg ist, soll die Oberflaeche sagen koennen, WARUM. Lief
  // die Steuerung durch, war es die Verbindung; ist die Boot-Kennung
  // eine andere, ist der ESP32 neu gestartet - dann sind die Sitzungen
  // im RAM mit ihm verschwunden, und "Sitzung abgelaufen" waere eine
  // falsche Faehrte.
  //
  // Was hier herausgeht, ist bewusst knapp: Boot-Kennung, Laufzeit,
  // Startgrund, Neustartzaehler. Keine Messwerte, keine Einstellungen,
  // keine Netzdaten. Wer das Geraet im Netz sieht, weiss ohnehin, dass
  // es laeuft.
  srv.on("/api/alive", HTTP_GET, [this](AsyncWebServerRequest* r) {
    JsonDocument doc;
    doc["boot_id"] = app_->boot().boot_id;
    doc["uptime_s"] = millis() / 1000u;
    doc["cause"] = app_->boot().code();
    doc["cause_text"] = app_->boot().text();
    doc["restarts"] = app_->boot().restarts_since_power_on;
    std::string out;
    serializeJson(doc, out);
    sendJson(r, 200, out);
  });

  srv.on("/api/status", HTTP_GET, guarded([this] { return statusJson(); }));
  srv.on("/api/info", HTTP_GET, guarded([this] { return infoJson(); }));
  srv.on("/api/blocked", HTTP_GET, guarded([this] { return blockedJson(); }));
  srv.on("/api/config", HTTP_GET,
         guarded([this] { return app_->config().toJson(false); }));
  srv.on("/api/limits", HTTP_GET, guarded([this] {
           JsonDocument doc;
           deserializeJson(doc, app_->config().toJson(false));
           std::string out;
           serializeJson(doc["limits"], out);
           return out;
         }));

  srv.on("/api/events", HTTP_GET, [this](AsyncWebServerRequest* r) {
    if (!authorized(r)) {
      sendUnauthorized(r);
      return;
    }
    uint32_t since = 0;
    if (r->hasParam("since")) since = r->getParam("since")->value().toInt();
    sendJson(r, 200, app_->log().toJson(since, 150));
  });

  srv.on("/api/events.log", HTTP_GET, [this](AsyncWebServerRequest* r) {
    if (!authorized(r)) {
      sendUnauthorized(r);
      return;
    }
    const std::string text = app_->storage().readEvents();
    AsyncWebServerResponse* res =
        r->beginResponse(200, "text/plain; charset=utf-8", text.c_str());
    res->addHeader("Content-Disposition",
                   "attachment; filename=\"windkanal-ereignisse.log\"");
    r->send(res);
  });

  srv.on("/api/spectrum", HTTP_GET, [this](AsyncWebServerRequest* r) {
    if (!authorized(r)) {
      sendUnauthorized(r);
      return;
    }
    std::vector<float> spec;
    float bin = 0.0f;
    JsonDocument doc;
    if (!app_->sensors().spectrum(&spec, &bin)) {
      doc["ok"] = false;
      doc["error"] = "noch kein Analysefenster";
    } else {
      doc["ok"] = true;
      doc["bin_hz"] = bin;
      doc["fs_hz"] = app_->config().sensors.adxl_odr_hz;
      // Nur bis 1200 Hz ausliefern - darueber ist fuer die Anzeige
      // nichts Interessantes, und es spart Daten auf dem Handy.
      const std::size_t last =
          std::min(spec.size(), static_cast<std::size_t>(1200.0f / bin));
      JsonArray a = doc["amp"].to<JsonArray>();
      for (std::size_t k = 0; k < last; ++k) a.add(spec[k]);
    }
    std::string out;
    serializeJson(doc, out);
    sendJson(r, 200, out);
  });

  srv.on("/api/resonance", HTTP_GET, [this](AsyncWebServerRequest* r) {
    if (!authorized(r)) {
      sendUnauthorized(r);
      return;
    }
    if (app_->runner().hasResult() || app_->runner().active()) {
      sendJson(r, 200,
               resonanceToJson(app_->runner().analysis(), app_->runner().phase(),
                               app_->runner().progress()));
    } else {
      const std::string stored = app_->storage().loadResonance();
      sendJson(r, 200, stored.empty() ? "{\"phase\":\"idle\",\"steps\":[]}" : stored);
    }
  });

  srv.on("/api/data.csv", HTTP_GET, [this](AsyncWebServerRequest* r) {
    if (!authorized(r)) {
      sendUnauthorized(r);
      return;
    }
    sendCsv(r);
  });

  srv.on("/api/heartbeat", HTTP_POST, [this](AsyncWebServerRequest* r) {
    if (!authorized(r)) {
      sendUnauthorized(r);
      return;
    }
    app_->controller().heartbeat(millis());
    sendJson(r, 200, jsonOk());
  });

  // --- Schreiben ------------------------------------------------------
  auto withBody = [this](const char* path,
                         void (WebServerApp::*handler)(AsyncWebServerRequest*,
                                                       const std::string&)) {
    server_->on(
        path, HTTP_POST,
        [this, handler](AsyncWebServerRequest* r) {
          if (!authorized(r)) {
            sendUnauthorized(r);
            return;
          }
          BodyBuffer* b = bodyOf(r);
          (this->*handler)(r, b->data);
        },
        nullptr,
        [](AsyncWebServerRequest* r, uint8_t* data, size_t len, size_t index,
           size_t total) {
          BodyBuffer* b = bodyOf(r);
          if (index == 0) b->data.clear();
          b->data.append(reinterpret_cast<const char*>(data), len);
        });
  };

  withBody("/api/command", &WebServerApp::handleCommand);
  withBody("/api/config", &WebServerApp::handleConfigPost);
  withBody("/api/blocked", &WebServerApp::handleBlockedPost);
  withBody("/api/resonance", &WebServerApp::handleResonancePost);
  withBody("/api/password", &WebServerApp::handlePasswordPost);

  // --- OTA ueber den Browser ------------------------------------------
  auto otaUpload = [this](bool filesystem) {
    return [this, filesystem](AsyncWebServerRequest* r, const String& filename,
                              size_t index, uint8_t* data, size_t len,
                              bool final) {
      if (!authorized(r)) return;
      if (index == 0) {
        // Sicherheitsregel: Update nur im gesperrten Zustand.
        const FanState st = app_->controller().status().state;
        if (st != FanState::Locked && st != FanState::Fault) {
          app_->log().warn("ota.reject",
                           "Update abgelehnt - Motor nicht gesperrt", millis());
          return;
        }
        app_->esc().idle();
        ota_running_ = true;
        app_->log().warn("ota.start",
                         std::string("Update begonnen: ") + filename.c_str() +
                             (filesystem ? " (Oberflaeche)" : " (Firmware)"),
                         millis());
        Update.begin(UPDATE_SIZE_UNKNOWN,
                     filesystem ? U_SPIFFS : U_FLASH);
      }
      if (!ota_running_) return;
      Update.write(data, len);
      if (final) {
        if (Update.end(true)) {
          app_->log().info("ota.end", "Update geschrieben, Neustart", millis());
        } else {
          app_->log().error("ota.fail",
                            std::string("Update fehlgeschlagen: ") +
                                Update.errorString(),
                            millis());
          ota_running_ = false;
        }
      }
    };
  };

  srv.on(
      "/api/ota", HTTP_POST,
      [this](AsyncWebServerRequest* r) {
        if (!authorized(r)) {
          sendUnauthorized(r);
          return;
        }
        const bool ok = !Update.hasError();
        sendJson(r, ok ? 200 : 500,
                 ok ? "{\"ok\":true,\"restart\":true}"
                    : jsonError(Update.errorString()));
        if (ok) {
          r->client()->onDisconnect([](void*, AsyncClient*) { ESP.restart(); });
        }
      },
      otaUpload(false));

  srv.on(
      "/api/ota/fs", HTTP_POST,
      [this](AsyncWebServerRequest* r) {
        if (!authorized(r)) {
          sendUnauthorized(r);
          return;
        }
        const bool ok = !Update.hasError();
        sendJson(r, ok ? 200 : 500,
                 ok ? "{\"ok\":true,\"restart\":true}"
                    : jsonError(Update.errorString()));
        if (ok) {
          r->client()->onDisconnect([](void*, AsyncClient*) { ESP.restart(); });
        }
      },
      otaUpload(true));

  // Selbsttest der Anzeige. Kein Fahrbefehl - er aendert nichts ausser
  // dem Bild und der Helligkeit, und die stellt er am Ende zurueck.
  // Trotzdem laeuft er nur bei gesperrtem Motor; waehrenddessen zeigt
  // die Anzeige Farbflaechen statt Messwerte und nimmt keine
  // Bestaetigung an (App::requestDisplaySelfTest prueft das).
  //
  // Die Antwort sagt NICHT "ok" auf Verdacht: Wer den Knopf bei
  // laufendem Motor drueckt, soll den Grund lesen und nicht glauben,
  // der Test sei gelaufen.
  srv.on("/api/display/selftest", HTTP_POST,
         [this](AsyncWebServerRequest* r) {
           if (!authorized(r)) {
             sendUnauthorized(r);
             return;
           }
           if (!app_->requestDisplaySelfTest()) {
             sendJson(r, 409,
                      jsonError("Der Selbsttest geht nur bei gesperrtem "
                                "Motor und ohne laufende Freigabe - und "
                                "nur, wenn eine Anzeige antwortet."));
             return;
           }
           sendJson(r, 200, "{\"ok\":true,\"seconds\":19}");
         });

  srv.on("/api/restart", HTTP_POST, [this](AsyncWebServerRequest* r) {
    if (!authorized(r)) {
      sendUnauthorized(r);
      return;
    }
    app_->log().warn("sys.restart", "Neustart ueber die Oberflaeche", millis());
    app_->esc().idle();
    sendJson(r, 200, jsonOk());
    r->client()->onDisconnect([](void*, AsyncClient*) { ESP.restart(); });
  });

  // --- Statische Dateien ---------------------------------------------
  srv.serveStatic("/", LittleFS, "/www/")
      .setDefaultFile("index.html")
      .setCacheControl("no-cache");  // 16.12.: max-age=86400 mischte nach uploadfs alte und neue Dateien

  srv.onNotFound([this](AsyncWebServerRequest* r) {
    // Browser fragen von sich aus nach Symbolen (favicon.ico, Apple
    // touch icons). Bisher bekamen sie dafuer jedes Mal die ganze
    // index.html (25 kB) - mehrfach je Seitenaufruf. Kurz abweisen.
    const String u = r->url();
    if (u.startsWith("/favicon") || u.startsWith("/apple-touch-icon")) {
      r->send(204);
      return;
    }
    if (r->url().startsWith("/api/")) {
      sendJson(r, 404, jsonError("unbekannter Endpunkt"));
      return;
    }
    // Einseiten-Oberflaeche: alles andere auf index.html
    if (LittleFS.exists("/www/index.html")) {
      r->send(LittleFS, "/www/index.html", "text/html");
    } else {
      // Der Umgebungsname kommt aus der Bauvorgabe, nicht aus einer
      // Zeichenkette hier - sonst zeigt der Hinweis nach der naechsten
      // Umbenennung auf eine Umgebung, die es nicht gibt.
      const std::string hint =
          std::string("Die Weboberflaeche ist nicht im Flash. Einmal\n"
                      "  pio run -e ") +
          Features::buildEnv() +
          " -t uploadfs\n"
          "ausfuehren. Die API unter /api/... und die serielle\n"
          "Diagnosekonsole arbeiten unabhaengig davon.\n";
      r->send(200, "text/plain; charset=utf-8", hint.c_str());
    }
  });

  DefaultHeaders::Instance().addHeader("X-Content-Type-Options", "nosniff");
}

// =====================================================================
// Handler
// =====================================================================

void WebServerApp::handleLogin(AsyncWebServerRequest* request,
                               const std::string& body) {
  const uint32_t now = millis();
  if (lockout_until_ms_ != 0 && now < lockout_until_ms_) {
    sendJson(request, 429,
             jsonError("zu viele Fehlversuche - " +
                       std::to_string((lockout_until_ms_ - now) / 1000) +
                       " s warten"));
    return;
  }

  JsonDocument doc;
  if (deserializeJson(doc, body)) {
    sendJson(request, 400, jsonError("ungueltige Anfrage"));
    return;
  }
  const std::string password = strField(doc.as<JsonObjectConst>(), "password");
  const NetConfig& net = app_->config().net;
  const std::string given = passwordHash(net.ui_pass_salt, password);

  if (!constantTimeEquals(given, net.ui_pass_hash)) {
    ++login_fails_;
    app_->log().warn("web.login_fail",
                     "Fehlgeschlagene Anmeldung (" + std::to_string(login_fails_) +
                         ")",
                     now);
    if (login_fails_ >= kMaxLoginFails) {
      lockout_until_ms_ = now + kLockoutMs;
      login_fails_ = 0;
    }
    sendJson(request, 401, jsonError("falsches Passwort"));
    return;
  }

  login_fails_ = 0;
  const std::string token = sessions_.create(now);
  JsonDocument out;
  out["ok"] = true;
  out["token"] = token;
  out["lifetime_s"] = SessionStore::kLifetimeMs / 1000;
  out["password_is_initial"] = password_is_initial_;
  std::string text;
  serializeJson(out, text);
  app_->log().info("web.login", "Anmeldung erfolgreich", now);
  sendJson(request, 200, text);
}

std::string WebServerApp::newSalt() const { return randomToken(); }

std::string WebServerApp::hashPassword(const std::string& salt,
                                       const std::string& password) const {
  return passwordHash(salt, password);
}

void WebServerApp::forgetSessionsAfterPasswordReset() {
  sessions_.clear();
  password_is_initial_ = usesDefaultPassword();
}

void WebServerApp::handlePasswordPost(AsyncWebServerRequest* request,
                                      const std::string& body) {
  JsonDocument doc;
  if (deserializeJson(doc, body)) {
    sendJson(request, 400, jsonError("ungueltige Anfrage"));
    return;
  }
  const std::string old_pass = strField(doc.as<JsonObjectConst>(), "old");
  const std::string new_pass = strField(doc.as<JsonObjectConst>(), "new");
  NetConfig& net = app_->config().net;

  if (!constantTimeEquals(passwordHash(net.ui_pass_salt, old_pass),
                          net.ui_pass_hash)) {
    sendJson(request, 403, jsonError("altes Passwort stimmt nicht"));
    return;
  }
  const credentials::PasswordCheck check =
      credentials::checkNewPassword(new_pass);
  if (!check.ok) {
    sendJson(request, 400, jsonError(check.reason_de));
    return;
  }
  // Das bisherige Passwort darf nicht als "neues" durchgehen - sonst
  // meldet die Oberflaeche "geaendert", und nichts hat sich geaendert.
  if (constantTimeEquals(passwordHash(net.ui_pass_salt, new_pass),
                         net.ui_pass_hash)) {
    sendJson(request, 400,
             jsonError("Das neue Passwort ist das alte."));
    return;
  }
  net.ui_pass_salt = randomToken();
  net.ui_pass_hash = passwordHash(net.ui_pass_salt, new_pass);
  net.ui_pass_initial = false;
  // Nicht fest auf false: Wer den Standardwert wieder einstellt, soll
  // den Hinweisstreifen auch wieder sehen.
  password_is_initial_ = usesDefaultPassword();
  app_->storage().saveConfig(app_->config(), app_->log());
  // Alle Sitzungen beenden - neu anmelden.
  sessions_.clear();
  app_->log().warn("web.password", "Zugangspasswort geaendert", millis());
  sendJson(request, 200, jsonOk());
}

void WebServerApp::handleCommand(AsyncWebServerRequest* request,
                                 const std::string& body) {
  JsonDocument doc;
  if (deserializeJson(doc, body)) {
    sendJson(request, 400, jsonError("ungueltige Anfrage"));
    return;
  }
  JsonObjectConst o = doc.as<JsonObjectConst>();
  const std::string cmd = strField(o, "cmd");
  const uint32_t now = millis();

  // Hier stand eine Sperre: Solange das gewuerfelte Erstpasswort galt,
  // wurde jeder Befehl ausser Stopp mit 403 abgelehnt. Sie ist fort,
  // zusammen mit dem gewuerfelten Erstpasswort und dem Zwangsdialog.
  //
  // Was sie bewirkte: Wer das Erstpasswort nicht mehr kannte, bekam
  // eine Oberflaeche, in der nichts ging, und einen Dialog, der nicht
  // weiterfuehrte. Was sie verhindern sollte - ein frisches Geraet mit
  // bekanntem Passwort faehrt los - verhindert sie nicht wirklich:
  // Fahren kann ohnehin nur, wer in Funkreichweite steht, und wer dort
  // steht, kann den Not-Aus-Zwischenstecker ziehen.
  //
  // An den uebrigen Sicherheitsregeln aendert das nichts: Nach jedem
  // Neustart ist der Motor gesperrt, die Freigabe muss an der Anzeige
  // bestaetigt werden, und Stopp hat immer Vorrang.

  if (!app_->lock(100)) {
    sendJson(request, 503, jsonError("Steuerung belegt"));
    return;
  }
  CommandResult res = CommandResult::reject("unbekannter Befehl: " + cmd);

  if (cmd == "enable") {
    // Mit Anzeige wird nicht mehr in der Oberflaeche freigegeben,
    // sondern angefordert. Die Ablehnung nennt den Grund, statt den
    // Befehl stillschweigend anders zu verstehen - wer "enable"
    // schickt, soll merken, dass sich etwas geaendert hat.
    if (App::releaseGateActive()) {
      res = CommandResult::reject(
          "Freigabe wird jetzt am Geraet bestaetigt - "
          "Befehl request_release verwenden");
    } else {
      res = app_->controller().enable(now);
    }
  } else if (cmd == "request_release") {
    ReleaseGate& gate = app_->release();
    // Wer anfordert, erscheint namentlich auf der Anzeige. Ohne Namen
    // steht dort "unbekannt" - das ist ehrlicher als ein erfundener.
    const std::string who = strField(o, "who");

    // Berstgefahr: muss mitgeschickt werden, sonst keine Anforderung.
    //
    // Das Feld heisst nicht "ok" oder "ack", sondern nennt die Gefahr
    // beim Namen. Wer es in ein Messrechnerprogramm schreibt, hat es
    // gelesen - und das ist der ganze Zweck.
    const bool hazard_ack = o["hazard_ack"].is<bool>()
                                ? o["hazard_ack"].as<bool>()
                                : false;

    if (gate.request(who.empty() ? clientName(request) : who, now,
                     hazard_ack)) {
      res = CommandResult::accept();
    } else if (!hazard_ack) {
      res = CommandResult::reject(
          "Berstgefahr nicht bestaetigt. Der Rotor besteht aus "
          "3D-gedruckten Teilen und kann zerbersten. Nur mit "
          "montiertem Containmentblech, vollstaendig verschlossenem "
          "Gehaeuse und Schutzgittern an Einlass und Auslass "
          "einschalten. Nicht in der Rotorebene aufhalten. "
          "Zum Bestaetigen \"hazard_ack\": true mitschicken.");
    } else if (!gate.guardsOk()) {
      res = CommandResult::reject(
          "Schutzeinrichtungen nicht montiert - keine Freigabe "
          "moeglich");
    } else if (!gate.displayPresent(now)) {
      res = CommandResult::reject(
          "Anzeige am Steuerkasten meldet sich nicht - keine Freigabe "
          "moeglich");
    } else if (gate.releaseGranted()) {
      res = CommandResult::reject("Freigabe besteht bereits");
    } else {
      res = CommandResult::reject("Eine Anforderung laeuft bereits");
    }
  } else if (cmd == "confirm_release" || cmd == "reject_release") {
    // Nur fuer den ausdruecklichen Pruefbetrieb ohne Anzeige. Sonst
    // waere die ganze Trennung hinfaellig: Wer in der Oberflaeche
    // anfordert UND dort bestaetigt, bezeugt nichts.
    if (!app_->config().release.allow_without_display) {
      res = CommandResult::reject(
          "Bestaetigung nur am Geraet - "
          "\"Freigabe ohne Anzeige\" ist ausgeschaltet");
    } else {
      const bool ok = (cmd == "confirm_release")
                          ? app_->release().confirm(now)
                          : app_->release().reject(now);
      res = ok ? CommandResult::accept()
               : CommandResult::reject("gerade ist nichts zu bestaetigen");
    }
  } else if (cmd == "disable") {
    res = app_->controller().disable(now);
    // Die Freigabe zurueckziehen heisst: Freigabe weg. Ohne das stuende
    // der Regler verriegelt da, waehrend das Freigabewerk ihn im
    // naechsten Takt wieder armiert.
    app_->release().webStop(now);
  } else if (cmd == "start") {
    res = app_->controller().start(now);
  } else if (cmd == "stop") {
    res = app_->controller().stop(now);
    // Stopp hat Vorrang und wirkt aus jedem Zustand, auch waehrend
    // eine Nachfrage auf der Anzeige blinkt.
    app_->release().webStop(now);
  } else if (cmd == "estop") {
    res = app_->controller().emergencyStop(now);
    app_->release().webStop(now);
  } else if (cmd == "clear_fault") {
    res = app_->controller().clearFault(now);
  } else if (cmd == "setpoint") {
    bool num = false;
    const float v = numField(o, "value", num);
    res = num ? app_->controller().setSpeedSetpoint(v, now)
              : CommandResult::reject("value fehlt oder ist keine Zahl");
  } else if (cmd == "throttle") {
    bool num = false;
    const float v = numField(o, "value", num);
    res = num ? app_->controller().setThrottleSetpoint(v, now)
              : CommandResult::reject("value fehlt oder ist keine Zahl");
  } else if (cmd == "mode") {
    const std::string v = strField(o, "value");
    if (v == "speed") {
      res = app_->controller().setMode(ControlMode::Speed, now);
    } else if (v == "throttle") {
      res = app_->controller().setMode(ControlMode::Throttle, now);
    } else {
      res = CommandResult::reject("Betriebsart muss speed oder throttle sein");
    }
  } else if (cmd == "test_mode") {
    res = app_->controller().setTestMode(o["value"] | false, strField(o, "confirm"),
                                        now);
  } else if (cmd == "simulate") {
    const FanState st = app_->controller().status().state;
    if (st == FanState::Running || st == FanState::Stopping) {
      res = CommandResult::reject("Simulation nur im Stillstand umschalten");
    } else {
      app_->setSimulate(o["value"] | false);
      app_->storage().saveConfig(app_->config(), app_->log());
      res = CommandResult::accept();
    }
  }
  app_->controller().heartbeat(now);
  app_->unlock();
  sendResult(request, res);
}

void WebServerApp::handleConfigPost(AsyncWebServerRequest* request,
                                    const std::string& body) {
  const FanState st = app_->controller().status().state;
  if (st == FanState::Running || st == FanState::Stopping) {
    sendJson(request, 409,
             jsonError("Grenzwerte nur im Stillstand aendern"));
    return;
  }
  if (!app_->lock(200)) {
    sendJson(request, 503, jsonError("Steuerung belegt"));
    return;
  }
  std::vector<std::string> notes;
  const bool ok = app_->config().fromJson(body, &notes);
  if (ok) app_->applyAndSaveConfig();
  app_->unlock();

  JsonDocument out;
  out["ok"] = ok;
  if (!ok) out["error"] = notes.empty() ? "ungueltiges JSON" : notes.front();
  JsonArray n = out["notes"].to<JsonArray>();
  for (const std::string& s : notes) n.add(s);
  std::string text;
  serializeJson(out, text);
  sendJson(request, ok ? 200 : 400, text);
}

void WebServerApp::handleBlockedPost(AsyncWebServerRequest* request,
                                     const std::string& body) {
  JsonDocument doc;
  if (deserializeJson(doc, body)) {
    sendJson(request, 400, jsonError("ungueltige Anfrage"));
    return;
  }
  JsonObjectConst o = doc.as<JsonObjectConst>();
  const std::string action = strField(o, "action");
  const float lo = o["lo"] | 0.0f;
  const float hi = o["hi"] | 0.0f;
  const std::string label = strField(o, "label");
  const int index = o["index"] | -1;

  if (!app_->lock(200)) {
    sendJson(request, 503, jsonError("Steuerung belegt"));
    return;
  }
  BlockedRanges& b = app_->config().blocked;
  std::string error;
  bool ok = false;

  if (action == "add") {
    ok = b.add(lo, hi, false, label.empty() ? "manuell" : label);
    if (!ok) error = "Band unsinnig oder Liste voll (max " +
                     std::to_string(BlockedRanges::kMaxRanges) + ")";
  } else if (action == "update") {
    ok = (index >= 0) &&
         b.replaceAt(static_cast<std::size_t>(index), lo, hi, false,
                     label.empty() ? "manuell" : label);
    if (!ok) error = "Band unsinnig oder Nummer unbekannt";
  } else if (action == "delete") {
    ok = (index >= 0) && b.removeAt(static_cast<std::size_t>(index));
    if (!ok) error = "Nummer unbekannt";
  } else if (action == "clear_auto") {
    b.clearAutomatic();
    ok = true;
  } else if (action == "clear_all") {
    b.clearAll();
    ok = true;
  } else {
    error = "action muss add, update, delete, clear_auto oder clear_all sein";
  }

  if (ok) {
    b.sanitize();
    app_->applyAndSaveConfig();
    app_->log().info("blocked.change",
                     "Sperrbereiche geaendert (" + action + "), jetzt " +
                         std::to_string(b.size()),
                     millis());
  }
  app_->unlock();

  if (ok) {
    sendJson(request, 200, blockedJson());
  } else {
    sendJson(request, 400, jsonError(error));
  }
}

void WebServerApp::handleResonancePost(AsyncWebServerRequest* request,
                                       const std::string& body) {
  JsonDocument doc;
  if (deserializeJson(doc, body)) {
    sendJson(request, 400, jsonError("ungueltige Anfrage"));
    return;
  }
  JsonObjectConst o = doc.as<JsonObjectConst>();
  const std::string action = strField(o, "action");
  const uint32_t now = millis();

  if (!app_->lock(200)) {
    sendJson(request, 503, jsonError("Steuerung belegt"));
    return;
  }
  CommandResult res = CommandResult::reject("action muss start, abort oder apply sein");
  if (action == "start") {
    res = app_->runner().start(now, o["n_from"] | 0.0f, o["n_to"] | 0.0f);
  } else if (action == "abort") {
    app_->runner().abort("Abbruch ueber die Oberflaeche", now);
    res = CommandResult::accept();
  } else if (action == "apply") {
    res = app_->runner().applyResult(o["replace"] | true, now);
    if (res.ok) app_->applyAndSaveConfig();
  }
  app_->controller().heartbeat(now);
  app_->unlock();
  sendResult(request, res);
}

void WebServerApp::sendCsv(AsyncWebServerRequest* request) {
  // Momentaufnahme des Ringpuffers unter der Sperre ziehen, damit die
  // Datei in sich stimmig ist, auch wenn weiter gemessen wird.
  auto rows = std::make_shared<std::vector<TelemetryRow>>();
  if (app_->lock(200)) {
    const TelemetryRing& ring = app_->csv();
    rows->reserve(ring.size());
    for (std::size_t i = 0; i < ring.size(); ++i) rows->push_back(ring.at(i));
    app_->unlock();
  }

  auto pos = std::make_shared<std::size_t>(0);
  auto header_sent = std::make_shared<bool>(false);
  auto pending = std::make_shared<std::string>();

  AsyncWebServerResponse* res = request->beginChunkedResponse(
      "text/csv; charset=utf-8",
      [rows, pos, header_sent, pending](uint8_t* buffer, size_t maxLen,
                                        size_t index) -> size_t {
        // Zeilenweise nachfuellen, bis der Puffer voll ist.
        while (pending->size() < maxLen) {
          if (!*header_sent) {
            *pending += TelemetryRing::csvHeader();
            *header_sent = true;
            continue;
          }
          if (*pos >= rows->size()) break;
          *pending += TelemetryRing::csvRow((*rows)[(*pos)++]);
        }
        const size_t n = std::min(pending->size(), maxLen);
        if (n > 0) {
          memcpy(buffer, pending->data(), n);
          pending->erase(0, n);
        }
        return n;   // 0 beendet die Antwort
      });
  res->addHeader("Content-Disposition",
                 "attachment; filename=\"windkanal-messdaten.csv\"");
  res->addHeader("Cache-Control", "no-store");
  request->send(res);
}

// =====================================================================
// Push an die Clients
// =====================================================================

void WebServerApp::pushTelemetry() {
  if (ws_ == nullptr || ws_->count() == 0) return;
  const uint32_t hz = app_->config().net.telemetry_hz;
  const uint32_t period = (hz > 0) ? 1000u / hz : 100u;
  const uint32_t now = millis();
  if (now - last_telemetry_ms_ < period) return;
  last_telemetry_ms_ = now;
  sendToReadyClients(telemetryJson());
}

void WebServerApp::pushEvents() {
  if (ws_ == nullptr || ws_->count() == 0) return;
  const uint32_t last = app_->log().lastSeq();
  if (last == last_event_seq_) return;
  const std::string json = app_->log().toJson(last_event_seq_, 20);
  last_event_seq_ = last;
  JsonDocument doc;
  doc["t"] = "ev";
  JsonDocument items;
  deserializeJson(items, json);
  doc["items"] = items;
  std::string out;
  serializeJson(doc, out);
  sendToReadyClients(out);
}

// Fehler 16.12.2026: textAll() reiht jede Nachricht fuer jeden Client ein
// (bis 32 je Client, je ca. 2 kB). Ein Client, der nicht abholt - z. B. die
// alte Seite nach einem Neuladen -, band so bis zu 64 kB, der Speicher lief
// voll und die Steuerung stuerzte ab. Jetzt bekommt nur, wer seine letzte
// Nachricht schon abgeholt hat; wer haengt, verpasst Bilder, nicht mehr.
void WebServerApp::sendToReadyClients(const std::string& msg) {
  if (ws_ == nullptr) return;
  for (AsyncWebSocketClient& c : ws_->getClients()) {
    if (c.status() != WS_CONNECTED) continue;
    if (c.queueLen() >= 2) continue;
    c.text(msg.c_str(), msg.size());
  }
}

}  // namespace wk
