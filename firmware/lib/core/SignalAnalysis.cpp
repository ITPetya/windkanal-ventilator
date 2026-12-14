// SPDX-License-Identifier: MIT
// FFT and order analysis of the vibration signal.
#include "SignalAnalysis.h"

#include <algorithm>
#include <cmath>

namespace wk {

namespace {
constexpr float kPi = 3.14159265358979323846f;

/// Kohaerenter Gewinn des Hann-Fensters.
constexpr float kHannCoherentGain = 0.5f;
}  // namespace

float mean(const float* x, std::size_t n) {
  if (x == nullptr || n == 0) return 0.0f;
  double sum = 0.0;
  for (std::size_t i = 0; i < n; ++i) sum += x[i];
  return static_cast<float>(sum / static_cast<double>(n));
}

float rmsAc(const float* x, std::size_t n) {
  if (x == nullptr || n == 0) return 0.0f;
  const double m = mean(x, n);
  double sum = 0.0;
  for (std::size_t i = 0; i < n; ++i) {
    const double d = x[i] - m;
    sum += d * d;
  }
  return static_cast<float>(std::sqrt(sum / static_cast<double>(n)));
}

float peakAc(const float* x, std::size_t n) {
  if (x == nullptr || n == 0) return 0.0f;
  const float m = mean(x, n);
  float p = 0.0f;
  for (std::size_t i = 0; i < n; ++i) p = std::max(p, std::fabs(x[i] - m));
  return p;
}

void hannWindow(float* w, std::size_t n) {
  if (w == nullptr || n == 0) return;
  if (n == 1) {
    w[0] = 1.0f;
    return;
  }
  for (std::size_t i = 0; i < n; ++i) {
    w[i] = 0.5f - 0.5f * std::cos(2.0f * kPi * static_cast<float>(i) /
                                  static_cast<float>(n - 1));
  }
}

float goertzelAmplitude(const float* x, std::size_t n, float f_hz, float fs_hz) {
  if (x == nullptr || n < 4 || !(fs_hz > 0.0f)) return 0.0f;
  if (!(f_hz > 0.0f) || f_hz >= 0.5f * fs_hz) return 0.0f;

  const float m = mean(x, n);
  const double w = 2.0 * kPi * static_cast<double>(f_hz) / static_cast<double>(fs_hz);
  const double coeff = 2.0 * std::cos(w);

  double s_prev = 0.0;
  double s_prev2 = 0.0;
  const double nf = static_cast<double>(n - 1);
  for (std::size_t i = 0; i < n; ++i) {
    // Hann-Fenster direkt mitgerechnet, kein Zwischenpuffer
    const double win =
        0.5 - 0.5 * std::cos(2.0 * kPi * static_cast<double>(i) / nf);
    const double sample = (static_cast<double>(x[i]) - m) * win;
    const double s = sample + coeff * s_prev - s_prev2;
    s_prev2 = s_prev;
    s_prev = s;
  }
  const double power = s_prev2 * s_prev2 + s_prev * s_prev - coeff * s_prev * s_prev2;
  if (power <= 0.0) return 0.0f;
  // |X_k| = sqrt(power); Amplitude eines Sinus = 2*|X_k| / (N * CG)
  const double amp = 2.0 * std::sqrt(power) /
                     (static_cast<double>(n) * kHannCoherentGain);
  return static_cast<float>(amp);
}

std::vector<float> orderAmplitudes(const float* x, std::size_t n, float fs_hz,
                                   float f_rot_hz,
                                   const std::vector<float>& orders) {
  std::vector<float> out(orders.size(), 0.0f);
  if (!(f_rot_hz > 0.0f)) return out;
  for (std::size_t i = 0; i < orders.size(); ++i) {
    out[i] = goertzelAmplitude(x, n, orders[i] * f_rot_hz, fs_hz);
  }
  return out;
}

bool fftRadix2(float* re, float* im, std::size_t n) {
  if (re == nullptr || im == nullptr || n < 2) return false;
  if ((n & (n - 1)) != 0) return false;  // keine Zweierpotenz

  // Bit-Umkehr-Permutation
  for (std::size_t i = 1, j = 0; i < n; ++i) {
    std::size_t bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      std::swap(re[i], re[j]);
      std::swap(im[i], im[j]);
    }
  }

  for (std::size_t len = 2; len <= n; len <<= 1) {
    const double ang = -2.0 * kPi / static_cast<double>(len);
    const double wr = std::cos(ang);
    const double wi = std::sin(ang);
    for (std::size_t i = 0; i < n; i += len) {
      double cur_r = 1.0;
      double cur_i = 0.0;
      for (std::size_t k = 0; k < len / 2; ++k) {
        const double ur = re[i + k];
        const double ui = im[i + k];
        const double vr = re[i + k + len / 2] * cur_r - im[i + k + len / 2] * cur_i;
        const double vi = re[i + k + len / 2] * cur_i + im[i + k + len / 2] * cur_r;
        re[i + k] = static_cast<float>(ur + vr);
        im[i + k] = static_cast<float>(ui + vi);
        re[i + k + len / 2] = static_cast<float>(ur - vr);
        im[i + k + len / 2] = static_cast<float>(ui - vi);
        const double nr = cur_r * wr - cur_i * wi;
        cur_i = cur_r * wi + cur_i * wr;
        cur_r = nr;
      }
    }
  }
  return true;
}

bool amplitudeSpectrum(const float* x, std::size_t n, float fs_hz,
                       std::vector<float>* out, float* bin_hz) {
  if (x == nullptr || out == nullptr || n < 4 || !(fs_hz > 0.0f)) return false;
  if ((n & (n - 1)) != 0) return false;

  const float m = mean(x, n);
  std::vector<float> re(n), im(n, 0.0f), win(n);
  hannWindow(win.data(), n);
  for (std::size_t i = 0; i < n; ++i) re[i] = (x[i] - m) * win[i];

  if (!fftRadix2(re.data(), im.data(), n)) return false;

  out->assign(n / 2, 0.0f);
  const float scale = 2.0f / (static_cast<float>(n) * kHannCoherentGain);
  for (std::size_t k = 0; k < n / 2; ++k) {
    (*out)[k] = scale * std::sqrt(re[k] * re[k] + im[k] * im[k]);
  }
  (*out)[0] *= 0.5f;  // Gleichanteil nicht verdoppeln
  if (bin_hz != nullptr) *bin_hz = fs_hz / static_cast<float>(n);
  return true;
}

VibrationResult analyseWindow(const float* ax, const float* ay, const float* az,
                              std::size_t n, float fs_hz, float f_rot_hz,
                              int blade_count) {
  VibrationResult r;
  if (n == 0) return r;

  r.rms_x_g = rmsAc(ax, n);
  r.rms_y_g = rmsAc(ay, n);
  r.rms_z_g = rmsAc(az, n);
  // Effektivwert des Vektorbetrags: quadratische Summe der Achsen-RMS
  r.rms_g = std::sqrt(r.rms_x_g * r.rms_x_g + r.rms_y_g * r.rms_y_g +
                      r.rms_z_g * r.rms_z_g);
  r.peak_g = std::max({peakAc(ax, n), peakAc(ay, n), peakAc(az, n)});

  if (blade_count < 2) blade_count = 2;
  const float f_blade2 = 2.0f * blade_count * f_rot_hz;
  if (!(f_rot_hz > 0.0f) || !(fs_hz > 0.0f)) return r;

  const float nyquist = 0.5f * fs_hz;
  // Jede Ordnung wird EINZELN gegen Nyquist geprueft. Frueher brach
  // diese Funktion ab, sobald die Schaufelordnung darueber lag - das
  // warf die 1. und 2. Ordnung mit weg, obwohl sie einwandfrei
  // messbar sind. Mit dem ADXL345 ueber I2C (800 Hz, Nyquist 400 Hz)
  // ist genau das der Normalfall: 1. Ordnung 92 Hz messbar,
  // Schaufelordnung 825 Hz nicht.
  //
  // Eine nicht messbare Ordnung bleibt 0 und wird durch ihr
  // Gueltigkeitsmerkmal als "nicht gemessen" gekennzeichnet. Einen
  // gefalteten Wert zurueckzugeben waere schlimmer als keinen: Er saehe
  // aus wie eine Messung.
  if (f_rot_hz >= nyquist) return r;   // nicht einmal die 1. Ordnung

  // Fuer die Ordnungen alle drei Achsen quadratisch addieren
  // (x radial, y radial, z axial - s. Montagehinweis).
  auto combo = [&](float order) {
    const float fx = goertzelAmplitude(ax, n, order * f_rot_hz, fs_hz);
    const float fy = goertzelAmplitude(ay, n, order * f_rot_hz, fs_hz);
    const float fz = goertzelAmplitude(az, n, order * f_rot_hz, fs_hz);
    return std::sqrt(fx * fx + fy * fy + fz * fz);
  };
  r.order1_g = combo(1.0f);
  r.orders_valid = true;

  if (2.0f * f_rot_hz < nyquist) r.order2_g = combo(2.0f);
  if (static_cast<float>(blade_count) * f_rot_hz < nyquist) {
    r.order_blade_g = combo(static_cast<float>(blade_count));
    r.blade_order_valid = true;
    if (f_blade2 < nyquist) r.order_blade2_g = combo(2.0f * blade_count);
  }
  return r;
}

void VibrationAccumulator::configure(std::size_t window, float fs_hz,
                                     int blade_count) {
  // Fenster auf eine Zweierpotenz bringen, damit die FFT fuer die
  // Spektrumsanzeige direkt darauf arbeiten kann.
  std::size_t w = 256;
  while (w < window && w < 8192) w <<= 1;
  window_ = w;
  fs_hz_ = (fs_hz > 0.0f) ? fs_hz : 3200.0f;
  blade_count_ = (blade_count >= 2) ? blade_count : 2;
  bx_.assign(window_, 0.0f);
  by_.assign(window_, 0.0f);
  bz_.assign(window_, 0.0f);
  reset();
}

void VibrationAccumulator::reset() {
  filled_ = 0;
  has_result_ = false;
  result_ = VibrationResult{};
}

bool VibrationAccumulator::push(const float* ax, const float* ay,
                                const float* az, std::size_t n,
                                float f_rot_hz) {
  if (bx_.size() != window_) configure(window_, fs_hz_, blade_count_);
  bool completed = false;
  for (std::size_t i = 0; i < n; ++i) {
    bx_[filled_] = (ax != nullptr) ? ax[i] : 0.0f;
    by_[filled_] = (ay != nullptr) ? ay[i] : 0.0f;
    bz_[filled_] = (az != nullptr) ? az[i] : 0.0f;
    ++filled_;
    if (filled_ >= window_) {
      result_ = analyseWindow(bx_.data(), by_.data(), bz_.data(), window_,
                              fs_hz_, f_rot_hz, blade_count_);
      has_result_ = true;
      last_x_ = bx_;
      filled_ = 0;
      completed = true;
    }
  }
  return completed;
}

bool VibrationAccumulator::spectrum(std::vector<float>* out,
                                    float* bin_hz) const {
  if (!has_result_ || last_x_.size() != window_) return false;
  return amplitudeSpectrum(last_x_.data(), window_, fs_hz_, out, bin_hz);
}

float median(std::vector<float> values) {
  if (values.empty()) return 0.0f;
  const std::size_t mid = values.size() / 2;
  std::nth_element(values.begin(), values.begin() + static_cast<long>(mid),
                   values.end());
  const float upper = values[mid];
  if (values.size() % 2 == 1) return upper;
  std::nth_element(values.begin(), values.begin() + static_cast<long>(mid - 1),
                   values.end());
  return 0.5f * (upper + values[mid - 1]);
}

}  // namespace wk
