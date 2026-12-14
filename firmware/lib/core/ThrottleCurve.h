// SPDX-License-Identifier: MIT
// Measured throttle/speed curve and the ESC dead band.
// =====================================================================
// Gas-Drehzahl-Kennlinie und Totband des Reglers
//
// Gemessen am BULLET 4108-320 ohne Laufrad (14. Dezember 2026):
//
//   Anlauf erst ab      11 % Gas
//   Weiterlauf bis      10 % Gas, darunter Stillstand
//   35,0 %  ->  2400 1/min
//   71,5 %  ->  5421 1/min
//
// Die Werte bei 15 % und 20 % waren vermutlich doppelt gezaehlt
// (Frequenzverdopplung) und sind deshalb NICHT eingetragen. Lieber
// zwei Punkte, denen man trauen kann, als vier, von denen zwei falsch
// sind: Eine Kennlinie mit einem falschen Stuetzpunkt ist schlimmer
// als eine grobe, weil sie glaubwuerdig aussieht.
//
// Aus den beiden sicheren Punkten ergibt sich
//
//   Steigung  (5421 - 2400) / (71,5 - 35,0) = 82,8 (1/min)/%
//
// und damit bei 100 % Gas rund 7800 1/min - weit ueber der
// Nenndrehzahl und ueber der Pruefdrehzahl. Darum ist die Gasgrenze
// kein Schoenheitsfehler, sondern das, was den Ventilator ganz haelt.
//
// Das Totband hat eine Folge, die man leicht uebersieht: Ein Stellwert
// zwischen 0 und dem Mindestgas bewirkt nichts - der Motor steht, der
// Regler brummt. Solche Werte werden deshalb als "aus" behandelt und
// nicht als "ganz langsam".
//
// Warum diese Kennlinie NICHT die Gasgrenze bestimmt: siehe
// Config::throttleLimitPct. Kurz - sie wuerde die Grenze anheben
// (72,5 % statt 71,6 %), und eine Messung ohne Laufrad darf keine
// Grenze nach oben verschieben.
// =====================================================================
#pragma once

#include <cstddef>

namespace wk {

/// Ein Stuetzpunkt der Kennlinie.
struct CurvePoint {
  float pct = 0.0f;   ///< Gasstellung in %
  float rpm = 0.0f;   ///< gemessene Drehzahl ohne Last
};

/// Stuetzstellen-Kennlinie, linear interpoliert.
class ThrottleCurve {
 public:
  static constexpr std::size_t kMaxPoints = 12;

  /// Setzt die Vorgabe: die beiden gesicherten Messpunkte.
  void setDefaults();

  void clear() { count_ = 0; }

  /// Fuegt einen Stuetzpunkt ein (nach Gasstellung sortiert).
  /// false, wenn die Liste voll ist, der Wert unsinnig ist oder es
  /// die Gasstellung schon gibt.
  bool add(float pct, float rpm);

  std::size_t size() const { return count_; }
  const CurvePoint& at(std::size_t i) const { return pts_[i]; }

  /// true, sobald sich sinnvoll interpolieren laesst.
  bool usable() const { return count_ >= 2; }

  /// Drehzahl zu einer Gasstellung, in 1/min.
  ///
  /// Unterhalb von `min_run_pct` ist sie 0 - dort steht der Motor.
  /// Zwischen den Stuetzpunkten wird linear interpoliert, ausserhalb
  /// mit der Steigung des jeweiligen Randabschnitts verlaengert.
  /// Negative Ergebnisse werden auf 0 begrenzt.
  float rpmAt(float pct, float min_run_pct) const;

  /// Umkehrung: Gasstellung fuer eine Wunschdrehzahl.
  /// Nur fuer Anzeige und Abschaetzung gedacht, nicht fuer Grenzen.
  float pctFor(float rpm) const;

 private:
  CurvePoint pts_[kMaxPoints]{};
  std::size_t count_ = 0;
};

// ---------------------------------------------------------------------
// Totband
// ---------------------------------------------------------------------

/// Bildet einen Rampenwert auf den Stellwert ab, der hinausgeht.
///
/// Alles unter dem Mindestgas wird zu 0: Der Motor steht dort ohnehin,
/// und ein Regler, der 4 % ausgibt und nichts bewirkt, verwirrt nur -
/// die Anzeige behauptet Betrieb, die Welle steht.
///
/// Als freie Funktion, damit die Regel auf dem Rechner pruefbar ist.
float applyThrottleDeadBand(float ramp_pct, float min_run_pct);

}  // namespace wk
