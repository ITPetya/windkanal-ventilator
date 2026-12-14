// SPDX-License-Identifier: MIT
// What the panel shows: status, value lines, pages, prompt.
#include "DisplayModel.h"

#include <cstdio>

namespace wk {

namespace {

/// Zahl mit fester Nachkommastellenzahl. Kein std::to_string: Das gibt
/// sechs Nachkommastellen aus, und auf 480 Pixel passt das nicht.
std::string num(float v, int digits) {
  char buf[32];
  std::snprintf(buf, sizeof(buf), "%.*f", digits, static_cast<double>(v));
  return buf;
}

/// Dauer als h:mm:ss oder mm:ss. Auf der Anzeige wird abgelesen, nicht
/// gerechnet - deshalb Doppelpunkte und keine "3842 s".
std::string dur(uint32_t s) {
  char buf[24];
  if (s >= 3600) {
    std::snprintf(buf, sizeof(buf), "%u:%02u:%02u", s / 3600, (s / 60) % 60,
                  s % 60);
  } else {
    std::snprintf(buf, sizeof(buf), "%u:%02u", s / 60, s % 60);
  }
  return buf;
}

/// Was nicht gemessen wird, ist ein Strich. Siehe Kopf der Datei.
const char* kNone = "–";

struct KeyInfo {
  const char* key;
  const char* label;
};

/// Reihenfolge, in der die Werte ohne eigene Vorgabe erscheinen. Oben
/// steht, was waehrend eines Laufs am haeufigsten gebraucht wird.
const KeyInfo kKeys[] = {
    {"thr", "Gas"},
    {"n", "Drehzahl"},
    {"n_set", "Sollwert"},
    {"thr_limit", "Gasgrenze"},
    {"tunnel", "Messstrecke"},
    {"u", "Spannung"},
    {"i", "Strom"},
    {"p", "Leistung"},
    {"energy", "Energie"},
    {"temp", "Temperatur"},
    {"vib", "Schwingung"},
    {"runtime", "Laufzeit"},
    {"uptime", "Betriebszeit"},
    {"release", "Freigabe"},
    {"wifi", "WLAN"},
    {"clients", "Verbindungen"},
    {"boot", "Letzter Start"},
    {"restarts", "Neustarts"},
};

}  // namespace

std::string ellipsize(const std::string& text, std::size_t max_chars) {
  if (max_chars == 0) return std::string();
  // Zeichen zaehlen, nicht Bytes: Ein in der Mitte zerschnittenes
  // Mehrbytezeichen wird auf der Anzeige zu einem Kaestchen.
  std::size_t chars = 0;
  for (std::size_t i = 0; i < text.size(); ++i) {
    if ((static_cast<unsigned char>(text[i]) & 0xC0) == 0x80) continue;
    ++chars;
  }
  if (chars <= max_chars) return text;

  const std::size_t keep = (max_chars > 3) ? (max_chars - 3) : max_chars;
  std::size_t seen = 0;
  std::size_t cut = text.size();
  for (std::size_t i = 0; i < text.size(); ++i) {
    if ((static_cast<unsigned char>(text[i]) & 0xC0) == 0x80) continue;
    if (seen == keep) { cut = i; break; }
    ++seen;
  }
  return text.substr(0, cut) + "...";
}

const char* toString(StatusColor c) {
  switch (c) {
    case StatusColor::Off: return "off";
    case StatusColor::White: return "white";
    case StatusColor::Blue: return "blue";
    case StatusColor::Green: return "green";
    case StatusColor::Yellow: return "yellow";
    case StatusColor::Red: return "red";
  }
  return "?";
}

std::vector<std::string> DisplayModel::allKeys() {
  std::vector<std::string> out;
  for (const KeyInfo& k : kKeys) out.push_back(k.key);
  return out;
}

const char* DisplayModel::labelFor(const std::string& key) {
  for (const KeyInfo& k : kKeys) {
    if (key == k.key) return k.label;
  }
  return "?";
}

ValueLine DisplayModel::lineFor(const std::string& key,
                                const DisplayInput& in) const {
  ValueLine L;
  L.key = key;
  L.label = labelFor(key);
  L.value = kNone;
  const Features& f = cfg_->features;

  if (key == "thr") {
    // Das Gas gibt es immer: Es ist der Stellwert, keine Messung.
    L.value = num(in.ctrl.throttle_pct, 1);
    L.unit = "%";
  } else if (key == "thr_limit") {
    L.value = num(in.ctrl.throttle_limit_pct, 1);
    L.unit = "%";
  } else if (key == "n") {
    L.measured = f.speed;
    L.unit = "1/min";
    if (f.speed && in.sensors.n_valid) {
      L.value = num(in.sensors.n_rpm, 0);
    } else if (!f.speed) {
      // Stufe 1: Es gibt keine Drehzahlmessung. Der gerechnete Wert
      // waere hier eine Zahl, die aussieht wie eine Messung - und die
      // Anzeige am Kasten ist genau der Ort, an dem jemand sie dafuer
      // haelt. Deshalb ein Strich, und die Schaetzung steht in der
      // Zeile "Gas".
      L.value = kNone;
    }
  } else if (key == "n_set") {
    L.measured = f.speedControl();
    L.unit = "1/min";
    if (f.speedControl()) L.value = num(in.ctrl.n_target_rpm, 0);
  } else if (key == "u") {
    L.measured = f.power;
    L.unit = "V";
    if (f.power && in.sensors.power_valid) L.value = num(in.sensors.voltage_v, 1);
  } else if (key == "i") {
    L.measured = f.power;
    L.unit = "A";
    if (f.power && in.sensors.power_valid) L.value = num(in.sensors.current_a, 2);
  } else if (key == "p") {
    L.measured = f.power;
    L.unit = "W";
    if (f.power && in.sensors.power_valid) L.value = num(in.sensors.power_w, 0);
  } else if (key == "energy") {
    L.measured = f.power;
    L.unit = "Wh";
    if (f.power && in.energy_wh >= 0.0f) L.value = num(in.energy_wh, 1);
  } else if (key == "temp") {
    L.measured = f.temperature;
    L.unit = "\xC2\xB0" "C";
    if (f.temperature && in.sensors.temp_valid) {
      L.value = num(in.sensors.temp_c, 1);
    }
  } else if (key == "vib") {
    L.measured = f.vibration;
    L.unit = "g";
    if (f.vibration && in.sensors.vib_valid) {
      L.value = num(in.sensors.vib_rms_g, 2);
    }
  } else if (key == "tunnel") {
    // Kommt vom Messrechner. Niemand liefert sie von selbst; ohne
    // Angabe ein Strich.
    L.measured = (in.tunnel_mps >= 0.0f);
    L.unit = "m/s";
    if (in.tunnel_mps >= 0.0f) L.value = num(in.tunnel_mps, 2);
  } else if (key == "runtime") {
    L.value = (in.ctrl.state == FanState::Running ||
               in.ctrl.state == FanState::Stopping)
                  ? dur(in.run_seconds)
                  : std::string(kNone);
  } else if (key == "uptime") {
    L.value = dur(in.uptime_s);
  } else if (key == "release") {
    // Restzeit der laufenden Frist: bis zum Verfall der Anforderung,
    // bis zum Verfall der Freigabe im Stillstand oder bis zur
    // naechsten Nachbestaetigung. Steht keine Frist an, ein Strich.
    const bool laeuft = (in.release != ReleaseState::NoJob &&
                         in.release != ReleaseState::Lapsing);
    L.value = laeuft ? dur(in.release_remaining_s) : std::string(kNone);
  } else if (key == "wifi") {
    L.value = in.wifi_connected
                  ? (in.wifi_ip.empty() ? std::string("verbunden") : in.wifi_ip)
                  : std::string("getrennt");
  } else if (key == "clients") {
    L.value = num(static_cast<float>(in.wifi_clients), 0);
  } else if (key == "boot") {
    L.value = in.boot_cause.empty() ? std::string(kNone) : in.boot_cause;
  } else if (key == "restarts") {
    L.value = num(static_cast<float>(in.restarts), 0);
  }

  // Letzte Klammer: Ein nicht gemessener Wert ist immer ein Strich,
  // auch wenn oben etwas anderes hineingeraten ist.
  if (!L.measured) {
    L.value = kNone;
    L.unit.clear();
  }
  return L;
}

void DisplayModel::nextPage(int count) {
  if (page_ + 1 < count) ++page_;
}

void DisplayModel::prevPage() {
  if (page_ > 0) --page_;
}

Screen DisplayModel::build(const DisplayInput& in, uint32_t t_ms) const {
  Screen s;

  // --- Statuszeile ---------------------------------------------------
  // Der Zustand des Antriebs und der der Freigabe ergeben zusammen,
  // was oben steht (Konzept, Abschnitt 1.5).
  if (in.ctrl.state == FanState::Fault) {
    s.status = "STOERUNG";
    // Im Klartext, nicht als Kennung: Wer am Kasten steht, soll nicht
    // erst nachschlagen muessen, was "overspeed" bedeutet.
    s.detail = faultText(in.ctrl.fault.code);
    s.is_fault = true;
    s.color = StatusColor::Red;
  } else if (in.ctrl.state == FanState::Stopping) {
    s.status = "FAEHRT HERUNTER";
    s.color = StatusColor::Yellow;
  } else if (in.release == ReleaseState::Lapsing) {
    s.status = "FAEHRT HERUNTER";
    s.detail = "Freigabe erloschen";
    s.color = StatusColor::Yellow;
  } else {
    s.status = releaseStateText(in.release);
    switch (in.release) {
      case ReleaseState::NoJob:
        s.color = StatusColor::White;
        break;
      case ReleaseState::Requested:
        s.color = StatusColor::Blue;
        break;
      case ReleaseState::GrantedIdle:
      case ReleaseState::GrantedRunning:
        s.color = StatusColor::Green;
        break;
      case ReleaseState::Reconfirm:
        s.color = StatusColor::Yellow;
        break;
      case ReleaseState::Lapsing:
        s.color = StatusColor::Yellow;
        break;
    }
    // Armieren dauert zwei Sekunden und sieht sonst aus wie ein Haenger.
    if (in.ctrl.state == FanState::Arming) {
      s.status = "ARMIERT";
      s.detail = "Regler armiert - noch " +
                 num(static_cast<float>(in.ctrl.arming_remaining_ms) / 1000.0f,
                     0) +
                 " s";
    } else if (in.release == ReleaseState::GrantedIdle) {
      // Die Minute, in der angefahren werden muss. Wer die Freigabe
      // geholt hat, soll am Kasten sehen, wie lange sie noch gilt.
      s.detail = "noch " + dur(in.release_remaining_s);
    } else if (in.release == ReleaseState::GrantedRunning) {
      s.detail = "Bestaetigung in " + dur(in.release_remaining_s);
    }
  }

  if (in.simulating) {
    // Im Simulationsbetrieb geht nichts an den Regler hinaus. Das
    // gehoert ganz nach oben, nicht in eine Fussnote.
    s.detail = s.detail.empty() ? std::string("SIMULATION")
                                : ("SIMULATION - " + s.detail);
  }

  // --- Nachfrage -----------------------------------------------------
  if (in.prompt.active) {
    s.prompt = true;
    s.prompt_reconfirm = in.prompt.is_reconfirm;
    // Titel und Name getrennt: Zusammen ragten sie bei einer
    // IP-Adresse ueber den Rand des Dialogfelds hinaus. Der Name wird
    // ausserdem gekuerzt - lieber "Geraet 192.168...." als ein Wort,
    // das halb im Rahmen verschwindet.
    s.prompt_title = in.prompt.is_reconfirm
                         ? std::string("Freigabe bestaetigen")
                         : std::string("Freigabe anfordern");
    s.prompt_who = ellipsize(in.prompt.who, kPromptMaxChars);
    // Aufgerundet: Bei 0,4 s Rest soll dort "1 s" stehen und nicht
    // "0 s" - eine Null, bei der noch etwas geht, ist verwirrend.
    s.prompt_seconds = (in.prompt.remaining_ms + 999) / 1000;
    s.prompt_detail = "noch " + num(static_cast<float>(s.prompt_seconds), 0) +
                      " s";
    // Berstgefahr, Kurzform. Steht bei JEDER Bestaetigung da, auch bei
    // der Nachbestaetigung im Lauf - gerade dann, denn dann dreht der
    // Rotor schon.
    s.prompt_hazard1 = "BERSTGEFAHR - Rotor gedruckt";
    s.prompt_hazard2 = "Blech, Gehaeuse, Gitter?";
    // 1 Hz: lange genug, um lesbar zu bleiben, auffaellig genug, um
    // nicht uebersehen zu werden.
    s.blink_on = ((t_ms / 500u) % 2u) == 0u;
  }

  // --- Werteliste ----------------------------------------------------
  std::vector<std::string> keys = cfg_->release.values;
  if (keys.empty()) keys = allKeys();

  std::vector<ValueLine> all;
  all.reserve(keys.size());
  for (const std::string& k : keys) {
    ValueLine L = lineFor(k, in);
    if (L.label == std::string("?")) continue;   // unbekannte Kennung
    all.push_back(L);
  }

  const int pages =
      static_cast<int>((all.size() + kLinesPerPage - 1) / kLinesPerPage);
  s.pages = (pages < 1) ? 1 : pages;
  if (page_ >= s.pages) page_ = s.pages - 1;
  s.page = page_;

  const std::size_t from = static_cast<std::size_t>(page_) * kLinesPerPage;
  for (std::size_t i = from;
       i < all.size() && i < from + kLinesPerPage; ++i) {
    s.values.push_back(all[i]);
  }
  return s;
}

}  // namespace wk
