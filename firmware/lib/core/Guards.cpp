// SPDX-License-Identifier: MIT
// Optional guard interlock input (containment, inlet and outlet guards).
#include "Guards.h"

namespace wk {

void GuardInput::begin(const GuardConfig& cfg, uint32_t now_ms) {
  cfg_ = cfg;
  raw_closed_ = false;
  have_reading_ = false;
  pending_ = false;
  since_ms_ = now_ms;
  // Beim Start gilt: nicht montiert, bis das Gegenteil anliegt. Ein
  // Geraet, das nach dem Einschalten erst einmal "alles in Ordnung"
  // annimmt, hat die Pruefung nicht gemacht, sondern uebersprungen.
  stable_mounted_ = false;
  note_ = Note{};
}

void GuardInput::setConfig(const GuardConfig& cfg) {
  const bool was_enabled = cfg_.enabled;
  cfg_ = cfg;
  if (cfg_.enabled && !was_enabled) {
    // Gerade eingeschaltet: nicht den alten stabilen Zustand erben.
    stable_mounted_ = false;
    have_reading_ = false;
    pending_ = false;
  }
}

void GuardInput::setRaw(bool closed, uint32_t now_ms) {
  raw_closed_ = closed;
  have_reading_ = true;
  const bool reads_mounted =
      cfg_.closed_means_mounted ? closed : !closed;

  if (reads_mounted == stable_mounted_) {
    pending_ = false;
    return;
  }
  if (!pending_) {
    pending_ = true;
    since_ms_ = now_ms;
    return;
  }
  // In die unsichere Richtung (wieder montiert) laenger warten als in
  // die sichere.
  const uint32_t need =
      reads_mounted ? cfg_.close_confirm_ms : cfg_.open_confirm_ms;
  if (static_cast<uint32_t>(now_ms - since_ms_) < need) return;

  stable_mounted_ = reads_mounted;
  pending_ = false;
  if (!cfg_.enabled) return;
  if (stable_mounted_) {
    setNote(false, "guards.mounted",
            "Schutzeinrichtungen gemeldet: montiert",
            "Guards report: fitted");
  } else {
    setNote(true, "guards.open",
            "Schutzeinrichtungen offen - keine Freigabe, laufender "
            "Betrieb faehrt herunter",
            "Guards open - no release, a running fan ramps down");
  }
}

void GuardInput::noteStale(uint32_t now_ms) {
  (void)now_ms;
  if (!have_reading_) return;
  have_reading_ = false;
  pending_ = false;
  if (stable_mounted_) {
    stable_mounted_ = false;
    if (cfg_.enabled) {
      setNote(true, "guards.no_reading",
              "Vom Schutzeinrichtungs-Eingang kommt nichts mehr - gilt "
              "wie offen",
              "No reading from the guard input - treated as open");
    }
  }
}

bool GuardInput::mounted() const {
  if (!cfg_.enabled) return true;
  if (!have_reading_) return false;
  return stable_mounted_;
}

void GuardInput::setNote(bool warn, const char* code, const char* de,
                         const char* en) {
  note_.valid = true;
  note_.warn = warn;
  note_.code = code;
  note_.text_de = de;
  note_.text_en = en;
}

GuardInput::Note GuardInput::takeNote() {
  const Note out = note_;
  note_ = Note{};
  return out;
}

}  // namespace wk
