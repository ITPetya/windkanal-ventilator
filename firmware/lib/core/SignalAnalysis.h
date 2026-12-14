// SPDX-License-Identifier: MIT
// FFT and order analysis of the vibration signal.
// =====================================================================
// Signalauswertung der Vibrationsmessung
//
// Zwei Verfahren, bewusst beide:
//
//  * ORDNUNGSANALYSE mit dem Goertzel-Algorithmus. Die interessanten
//    Frequenzen sind bekannt, weil die Drehzahl aus dem Hall-Signal
//    exakt bekannt ist: 1. Ordnung = Drehfrequenz (Unwucht),
//    9. Ordnung = Schaufelpassierfrequenz (Z_Rotor = 9), dazu 2. und
//    18. Ordnung. Goertzel wertet genau eine Frequenz aus - ohne
//    Bin-Raster, also ohne den Leckeffekt einer FFT, deren Bins bei
//    1024 Punkten und 3200 Hz 3,125 Hz breit sind und die Drehfrequenz
//    fast nie genau treffen. Kosten: O(N) je Ordnung statt O(N log N).
//
//  * FFT (Radix-2) nur fuer die Spektrumsanzeige in der Oberflaeche.
//    Fuer die Entscheidung "Sperrbereich ja/nein" wird sie nicht
//    gebraucht.
//
// Alle Funktionen sind frei von Hardwarebezug und werden auf dem PC
// getestet (test/test_core/test_signal.cpp).
// =====================================================================
#pragma once

#include <cstddef>
#include <vector>

namespace wk {

/// Arithmetischer Mittelwert (Gleichanteil, bei der Vibration die
/// Erdbeschleunigung).
float mean(const float* x, std::size_t n);

/// Effektivwert nach Abzug des Gleichanteils.
float rmsAc(const float* x, std::size_t n);

/// Groesster Betrag nach Abzug des Gleichanteils.
float peakAc(const float* x, std::size_t n);

/// Hann-Fenster der Laenge n in w schreiben.
void hannWindow(float* w, std::size_t n);

/// Amplitude (Spitzenwert einer Sinusschwingung) bei der Frequenz
/// `f_hz`, geschaetzt mit dem Goertzel-Algorithmus und Hann-Fenster.
/// Der Gleichanteil wird vorher abgezogen. Liegt `f_hz` ausserhalb von
/// (0, fs/2), ist das Ergebnis 0.
float goertzelAmplitude(const float* x, std::size_t n, float f_hz, float fs_hz);

/// Amplituden mehrerer Ordnungen der Drehfrequenz in einem Durchgang.
/// `orders` sind Vielfache der Drehfrequenz (z. B. {1, 2, 9, 18}).
std::vector<float> orderAmplitudes(const float* x, std::size_t n, float fs_hz,
                                   float f_rot_hz, const std::vector<float>& orders);

/// FFT in-place, Radix-2. `n` muss eine Zweierpotenz sein; sonst wird
/// false zurueckgegeben und nichts geaendert.
bool fftRadix2(float* re, float* im, std::size_t n);

/// Einseitiges Amplitudenspektrum (Spitzenwerte) mit Hann-Fenster.
/// Liefert n/2 Werte; `bin_hz` wird mit der Bin-Breite belegt.
bool amplitudeSpectrum(const float* x, std::size_t n, float fs_hz,
                       std::vector<float>* out, float* bin_hz);

/// Ergebnis einer Fensterauswertung der Vibration.
struct VibrationResult {
  float rms_g = 0.0f;       ///< Vektorbetrag, Gleichanteil entfernt
  float peak_g = 0.0f;
  float rms_x_g = 0.0f;
  float rms_y_g = 0.0f;
  float rms_z_g = 0.0f;
  float order1_g = 0.0f;    ///< Drehfrequenz (Unwucht)
  float order2_g = 0.0f;
  float order_blade_g = 0.0f;  ///< Schaufelpassierfrequenz (Z_Rotor)
  float order_blade2_g = 0.0f; ///< deren zweite Harmonische
  /// true, wenn mindestens die 1. Ordnung aliasfrei messbar war.
  bool orders_valid = false;
  /// true, wenn auch die Schaufelordnung unter Nyquist lag. Ueber I2C
  /// (800 Hz) ist das bei Betriebsdrehzahl nie der Fall - dann bleibt
  /// `order_blade_g` bei 0 und darf nicht als Messwert gelten.
  bool blade_order_valid = false;
};

/// Wertet ein Fenster der drei Achsen aus. `n` Samples je Achse.
/// `f_rot_hz` aus der Drehzahlmessung; ist sie 0 oder wuerde die
/// hoechste Ordnung oberhalb der Nyquist-Grenze liegen, bleiben die
/// Ordnungsamplituden 0 und `orders_valid` false.
VibrationResult analyseWindow(const float* ax, const float* ay, const float* az,
                              std::size_t n, float fs_hz, float f_rot_hz,
                              int blade_count);

/// Sammelt Abtastwerte zu einem Analysefenster.
///
/// Der Beschleunigungssensor liefert in Blöcken von 25 Werten (FIFO-
/// Watermark); die Analyse braucht ein Fenster von 1024 Werten
/// (= 320 ms bei 3200 Hz). Diese Klasse puffert die Blöcke, bis das
/// Fenster voll ist, und wertet es dann aus. Hardwarefrei, damit die
/// Fensterlogik im Host-Test geprueft werden kann.
class VibrationAccumulator {
 public:
  void configure(std::size_t window, float fs_hz, int blade_count);

  /// Einen Block anhaengen. Rueckgabe: true, wenn dadurch ein Fenster
  /// voll geworden und ausgewertet wurde.
  bool push(const float* ax, const float* ay, const float* az,
            std::size_t n, float f_rot_hz);

  /// Letztes vollstaendig ausgewertetes Fenster.
  const VibrationResult& result() const { return result_; }
  bool hasResult() const { return has_result_; }
  std::size_t filled() const { return filled_; }
  std::size_t window() const { return window_; }
  void reset();

  /// Spektrum des letzten vollen Fensters (radiale Achse x), fuer die
  /// Anzeige. Gibt false zurueck, wenn noch kein Fenster vorliegt.
  bool spectrum(std::vector<float>* out, float* bin_hz) const;

 private:
  std::size_t window_ = 1024;
  float fs_hz_ = 3200.0f;
  int blade_count_ = 9;
  std::vector<float> bx_, by_, bz_;
  std::vector<float> last_x_;   ///< Kopie des letzten vollen Fensters
  std::size_t filled_ = 0;
  bool has_result_ = false;
  VibrationResult result_{};
};

/// Median einer Kopie der Werte (fuer die Grundlinie des Resonanzlaufs).
float median(std::vector<float> values);

}  // namespace wk
