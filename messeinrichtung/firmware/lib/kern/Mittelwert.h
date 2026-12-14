// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Laufender Mittelwert und Streuung nach Welford, ohne Feld und ohne
// zweiten Durchlauf. Grund: Der Knoten mittelt bis zu 80 Werte/s ueber
// 30 s (2400 Werte) je Kanal; ein Feld dafuer waere unnoetig, und die
// naive Summe der Quadrate verliert bei 24-bit-Werten Stellen.
#pragma once

#include <cmath>
#include <cstdint>

namespace kern {

class Mittelwert {
 public:
  void zuruecksetzen() { n_ = 0; mittel_ = 0.0; m2_ = 0.0; min_ = 0.0; max_ = 0.0; }

  void dazu(double x) {
    if (n_ == 0) { min_ = x; max_ = x; }
    else { if (x < min_) min_ = x; if (x > max_) max_ = x; }
    ++n_;
    const double d = x - mittel_;
    mittel_ += d / static_cast<double>(n_);
    m2_ += d * (x - mittel_);
  }

  uint32_t anzahl() const { return n_; }
  double mittel() const { return n_ ? mittel_ : 0.0; }
  // Streuung der Einzelwerte (empirische Standardabweichung).
  double streuung() const {
    return n_ > 1 ? std::sqrt(m2_ / static_cast<double>(n_ - 1)) : 0.0;
  }
  // Streuung des Mittelwerts: das ist die Unsicherheit der Mittelung.
  double streuung_mittel() const {
    return n_ > 1 ? streuung() / std::sqrt(static_cast<double>(n_)) : 0.0;
  }
  double kleinster() const { return min_; }
  double groesster() const { return max_; }
  // Spanne in Vielfachen der Streuung: ein Ausreisser faellt damit auf.
  double spanne_in_sigma() const {
    const double s = streuung();
    return s > 0.0 ? (max_ - min_) / s : 0.0;
  }

 private:
  uint32_t n_ = 0;
  double mittel_ = 0.0, m2_ = 0.0, min_ = 0.0, max_ = 0.0;
};

}  // namespace kern
