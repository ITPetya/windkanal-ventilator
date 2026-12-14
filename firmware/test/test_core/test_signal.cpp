// SPDX-License-Identifier: MIT
// Host tests for signal.
// Tests fuer die Signalauswertung (RMS, Goertzel, FFT).
#include <cmath>
#include <vector>

#include "SignalAnalysis.h"
#include "test_support.h"

using namespace wk;

namespace {
constexpr double kPi = 3.14159265358979323846;

std::vector<float> sine(std::size_t n, float fs, float f, float amp,
                        float offset = 0.0f, float phase = 0.0f) {
  std::vector<float> x(n);
  for (std::size_t i = 0; i < n; ++i) {
    x[i] = offset + amp * static_cast<float>(
                              std::sin(2.0 * kPi * f * i / fs + phase));
  }
  return x;
}
}  // namespace

void run_signal_tests() {
  std::printf("Signalauswertung\n");

  WK_CASE("Mittelwert und RMS") {
    const std::vector<float> x = sine(1024, 3200.0f, 100.0f, 1.0f, 1.0f);
    CHECK_NEAR(mean(x.data(), x.size()), 1.0f, 0.01);
    // RMS eines Sinus mit Amplitude 1 = 0,7071 (Gleichanteil abgezogen)
    CHECK_NEAR(rmsAc(x.data(), x.size()), 0.70711f, 0.005);
    CHECK_NEAR(peakAc(x.data(), x.size()), 1.0f, 0.01);
  }

  WK_CASE("RMS von leeren Daten ist 0") {
    CHECK_NEAR(rmsAc(nullptr, 0), 0.0f, 1e-9);
    CHECK_NEAR(mean(nullptr, 0), 0.0f, 1e-9);
  }

  WK_CASE("Goertzel findet die Amplitude bei 100 Hz") {
    // 100 Hz = Drehfrequenz bei 6000 1/min
    const std::vector<float> x = sine(1024, 3200.0f, 100.0f, 0.4f, 1.0f);
    const float a = goertzelAmplitude(x.data(), x.size(), 100.0f, 3200.0f);
    CHECK_NEAR(a, 0.4f, 0.01);
  }

  WK_CASE("Goertzel bei 900 Hz (9. Ordnung, 6000 1/min)") {
    const std::vector<float> x = sine(1024, 3200.0f, 900.0f, 0.15f);
    const float a = goertzelAmplitude(x.data(), x.size(), 900.0f, 3200.0f);
    CHECK_NEAR(a, 0.15f, 0.01);
  }

  WK_CASE("Goertzel bei 990 Hz (9. Ordnung, 6600 1/min)") {
    const std::vector<float> x = sine(1024, 3200.0f, 990.0f, 0.2f);
    const float a = goertzelAmplitude(x.data(), x.size(), 990.0f, 3200.0f);
    CHECK_NEAR(a, 0.2f, 0.015);
  }

  WK_CASE("Goertzel trennt zwei Ordnungen") {
    const std::size_t n = 2048;
    const float fs = 3200.0f;
    std::vector<float> x(n, 0.0f);
    for (std::size_t i = 0; i < n; ++i) {
      const double t = static_cast<double>(i) / fs;
      x[i] = 0.30f * static_cast<float>(std::sin(2.0 * kPi * 91.67 * t)) +
             0.10f * static_cast<float>(std::sin(2.0 * kPi * 825.0 * t)) + 0.98f;
    }
    CHECK_NEAR(goertzelAmplitude(x.data(), n, 91.67f, fs), 0.30f, 0.01);
    CHECK_NEAR(goertzelAmplitude(x.data(), n, 825.0f, fs), 0.10f, 0.01);
    // Dazwischen darf nichts sein
    CHECK(goertzelAmplitude(x.data(), n, 400.0f, fs) < 0.01f);
  }

  WK_CASE("Goertzel liefert 0 ausserhalb von (0, fs/2)") {
    const std::vector<float> x = sine(512, 3200.0f, 100.0f, 1.0f);
    CHECK_NEAR(goertzelAmplitude(x.data(), x.size(), 0.0f, 3200.0f), 0.0f, 1e-9);
    CHECK_NEAR(goertzelAmplitude(x.data(), x.size(), 1600.0f, 3200.0f), 0.0f, 1e-9);
    CHECK_NEAR(goertzelAmplitude(x.data(), x.size(), 2000.0f, 3200.0f), 0.0f, 1e-9);
  }

  WK_CASE("Goertzel ist unabhaengig von der Phase") {
    const float a0 = goertzelAmplitude(sine(1024, 3200, 200, 0.5f).data(), 1024,
                                       200.0f, 3200.0f);
    const float a1 = goertzelAmplitude(
        sine(1024, 3200, 200, 0.5f, 0.0f, 1.1f).data(), 1024, 200.0f, 3200.0f);
    CHECK_NEAR(a0, a1, 0.01);
  }

  WK_CASE("orderAmplitudes fuer Drehzahl 5500 1/min") {
    // f_rot = 91,667 Hz, 9. Ordnung = 825 Hz
    const std::size_t n = 2048;
    const float fs = 3200.0f;
    const float f_rot = 5500.0f / 60.0f;
    std::vector<float> x(n, 0.0f);
    for (std::size_t i = 0; i < n; ++i) {
      const double t = static_cast<double>(i) / fs;
      x[i] = 0.25f * static_cast<float>(std::sin(2.0 * kPi * f_rot * t)) +
             0.07f * static_cast<float>(std::sin(2.0 * kPi * 9 * f_rot * t));
    }
    const std::vector<float> a =
        orderAmplitudes(x.data(), n, fs, f_rot, {1.0f, 2.0f, 9.0f});
    CHECK_NEAR(a[0], 0.25f, 0.01);
    CHECK(a[1] < 0.01f);
    CHECK_NEAR(a[2], 0.07f, 0.01);
  }

  WK_CASE("FFT weist Nicht-Zweierpotenzen ab") {
    std::vector<float> re(100, 0.0f), im(100, 0.0f);
    CHECK(!fftRadix2(re.data(), im.data(), 100));
    CHECK(fftRadix2(re.data(), im.data(), 64));
  }

  WK_CASE("FFT: Dirac ergibt flaches Spektrum") {
    const std::size_t n = 64;
    std::vector<float> re(n, 0.0f), im(n, 0.0f);
    re[0] = 1.0f;
    CHECK(fftRadix2(re.data(), im.data(), n));
    for (std::size_t k = 0; k < n; ++k) {
      CHECK_NEAR(std::sqrt(re[k] * re[k] + im[k] * im[k]), 1.0f, 1e-4);
    }
  }

  WK_CASE("Amplitudenspektrum findet die richtige Frequenz") {
    const std::size_t n = 1024;
    const float fs = 3200.0f;
    // genau auf einem Bin: k=32 -> 100 Hz
    const std::vector<float> x = sine(n, fs, 100.0f, 0.5f, 1.0f);
    std::vector<float> spec;
    float bin = 0.0f;
    CHECK(amplitudeSpectrum(x.data(), n, fs, &spec, &bin));
    CHECK(spec.size() == n / 2);
    CHECK_NEAR(bin, 3.125f, 1e-4);
    std::size_t kmax = 0;
    for (std::size_t k = 1; k < spec.size(); ++k) {
      if (spec[k] > spec[kmax]) kmax = k;
    }
    CHECK_NEAR(kmax * bin, 100.0f, bin);
    CHECK_NEAR(spec[kmax], 0.5f, 0.03);
  }

  WK_CASE("analyseWindow: RMS und Ordnungen bei 5500 1/min") {
    const std::size_t n = 1024;
    const float fs = 3200.0f;
    const float f_rot = 5500.0f / 60.0f;
    std::vector<float> ax(n), ay(n), az(n);
    for (std::size_t i = 0; i < n; ++i) {
      const double t = static_cast<double>(i) / fs;
      ax[i] = 0.20f * static_cast<float>(std::sin(2.0 * kPi * f_rot * t));
      ay[i] = 0.00f;
      az[i] = 1.00f + 0.05f * static_cast<float>(
                                 std::sin(2.0 * kPi * 9 * f_rot * t));
    }
    const VibrationResult r =
        analyseWindow(ax.data(), ay.data(), az.data(), n, fs, f_rot, 9);
    CHECK(r.orders_valid);
    CHECK_NEAR(r.order1_g, 0.20f, 0.01);
    CHECK_NEAR(r.order_blade_g, 0.05f, 0.01);
    // Gleichanteil (Erdbeschleunigung in z) darf den RMS nicht treiben
    CHECK_NEAR(r.rms_g, std::sqrt(0.2f * 0.2f + 0.05f * 0.05f) / std::sqrt(2.0f),
               0.01);
  }

  // Jede Ordnung wird einzeln gegen Nyquist geprueft: Eine nicht
  // messbare Schaufelordnung darf die 1. Ordnung nicht mitnehmen.
  WK_CASE("analyseWindow erkennt Aliasing je Ordnung getrennt") {
    const std::size_t n = 1024;
    const float fs = 1600.0f;
    const float f_rot = 100.0f;   // 6000 1/min
    std::vector<float> ax(n), ay(n, 0.0f), az(n, 0.0f);
    for (std::size_t i = 0; i < n; ++i) {
      const double t = static_cast<double>(i) / fs;
      ax[i] = 0.30f * static_cast<float>(std::sin(2.0 * kPi * f_rot * t));
    }
    // 9. Ordnung waere 900 Hz > Nyquist 800 Hz, die 1. nur 100 Hz.
    const VibrationResult r =
        analyseWindow(ax.data(), ay.data(), az.data(), n, fs, f_rot, 9);
    CHECK(r.orders_valid);            // 1. Ordnung ist messbar
    CHECK(!r.blade_order_valid);      // Schaufelordnung nicht
    CHECK_NEAR(r.order1_g, 0.30f, 0.01);
    CHECK_NEAR(r.order_blade_g, 0.0f, 1e-9);

    // Mit 3200 Hz geht beides.
    const VibrationResult r2 =
        analyseWindow(ax.data(), ay.data(), az.data(), n, 3200.0f, f_rot, 9);
    CHECK(r2.orders_valid);
    CHECK(r2.blade_order_valid);

    // Liegt schon die 1. Ordnung ueber Nyquist, gibt es gar nichts.
    const VibrationResult r3 =
        analyseWindow(ax.data(), ay.data(), az.data(), n, 100.0f, f_rot, 9);
    CHECK(!r3.orders_valid);
    CHECK(!r3.blade_order_valid);
  }

  // Der Fall der Stufe 2 wie verdrahtet: 800 Hz ueber I2C.
  WK_CASE("800 Hz ueber I2C: Ordnungen 1 bis 4 messbar, 9. nicht") {
    const std::size_t n = 512;
    const float fs = 800.0f;
    const float f_rot = 5500.0f / 60.0f;   // 91,67 Hz
    std::vector<float> ax(n), ay(n, 0.0f), az(n, 0.0f);
    for (std::size_t i = 0; i < n; ++i) {
      const double t = static_cast<double>(i) / fs;
      ax[i] = 0.12f * static_cast<float>(std::sin(2.0 * kPi * f_rot * t)) +
              0.04f * static_cast<float>(std::sin(2.0 * kPi * 2 * f_rot * t));
    }
    const VibrationResult r =
        analyseWindow(ax.data(), ay.data(), az.data(), n, fs, f_rot, 9);
    CHECK(r.orders_valid);
    CHECK(!r.blade_order_valid);
    CHECK_NEAR(r.order1_g, 0.12f, 0.01);
    CHECK_NEAR(r.order2_g, 0.04f, 0.01);
    CHECK_NEAR(r.order_blade_g, 0.0f, 1e-9);
  }

  WK_CASE("analyseWindow ohne Drehzahl: nur RMS") {
    const std::size_t n = 256;
    std::vector<float> ax(n, 0.0f), ay(n, 0.0f), az(n, 1.0f);
    const VibrationResult r =
        analyseWindow(ax.data(), ay.data(), az.data(), n, 3200.0f, 0.0f, 9);
    CHECK(!r.orders_valid);
    CHECK_NEAR(r.rms_g, 0.0f, 1e-6);
  }

  WK_CASE("Median") {
    CHECK_NEAR(median({3.0f, 1.0f, 2.0f}), 2.0f, 1e-6);
    CHECK_NEAR(median({4.0f, 1.0f, 3.0f, 2.0f}), 2.5f, 1e-6);
    CHECK_NEAR(median({}), 0.0f, 1e-9);
    // robust gegen Ausreisser - das ist der Grund fuer den Median
    CHECK_NEAR(median({0.1f, 0.1f, 0.1f, 0.1f, 9.0f}), 0.1f, 1e-6);
  }
}
