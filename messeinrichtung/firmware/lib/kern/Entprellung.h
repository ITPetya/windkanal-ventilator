// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Entprellung eines Eingangs. Die Zeit wird hereingegeben, nicht
// gemessen: so ist die Klasse ohne Hardware pruefbar.
//
// Verhalten: Ein Wechsel wird erst uebernommen, wenn er `dauer_ms` lang
// stabil anliegt. Zusaetzlich merkt sich die Klasse, ob der Eingang seit
// dem letzten Loeschen *irgendwann* angesprochen hat (`hat_angesprochen`).
// Das ist fuer die Beruehrungserkennung wichtig: ein Kontakt von 20 ms
// mitten in einer 30-s-Mittelung darf nicht verloren gehen, auch wenn er
// beim Auslesen des Datensatzes schon wieder offen ist (Konzept 4.4).
#pragma once

#include <cstdint>

namespace kern {

class Entprellung {
 public:
  explicit Entprellung(uint32_t dauer_ms = 10, bool anfang = false)
      : dauer_(dauer_ms), zustand_(anfang), roh_(anfang) {}

  void dazu(bool roh, uint32_t jetzt_ms) {
    if (roh != roh_) { roh_ = roh; seit_ = jetzt_ms; }
    if (roh_ != zustand_ && (jetzt_ms - seit_) >= dauer_) {
      zustand_ = roh_;
      if (zustand_) angesprochen_ = true;
    }
  }

  bool zustand() const { return zustand_; }
  bool hat_angesprochen() const { return angesprochen_; }
  void loeschen() { angesprochen_ = zustand_; }

 private:
  uint32_t dauer_;
  bool zustand_;
  bool roh_;
  bool angesprochen_ = false;
  uint32_t seit_ = 0;
};

}  // namespace kern
