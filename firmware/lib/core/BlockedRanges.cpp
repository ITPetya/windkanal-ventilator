// SPDX-License-Identifier: MIT
// Blocked speed ranges (resonances) the fan must traverse, never dwell in.
#include "BlockedRanges.h"

#include <algorithm>
#include <cmath>

namespace wk {

namespace {
bool sane(float lo, float hi) {
  if (!std::isfinite(lo) || !std::isfinite(hi)) return false;
  if (lo < 0.0f) return false;
  if (hi <= lo) return false;
  return true;
}
}  // namespace

bool BlockedRanges::add(float lo_rpm, float hi_rpm, bool automatic,
                        const std::string& label) {
  if (!sane(lo_rpm, hi_rpm)) return false;
  if (ranges_.size() >= kMaxRanges) return false;
  ranges_.push_back(BlockedRange{lo_rpm, hi_rpm, automatic, label});
  sanitize();
  return true;
}

bool BlockedRanges::replaceAt(std::size_t index, float lo_rpm, float hi_rpm,
                              bool automatic, const std::string& label) {
  if (index >= ranges_.size()) return false;
  if (!sane(lo_rpm, hi_rpm)) return false;
  ranges_[index] = BlockedRange{lo_rpm, hi_rpm, automatic, label};
  sanitize();
  return true;
}

bool BlockedRanges::removeAt(std::size_t index) {
  if (index >= ranges_.size()) return false;
  ranges_.erase(ranges_.begin() + static_cast<long>(index));
  return true;
}

void BlockedRanges::clearAutomatic() {
  ranges_.erase(std::remove_if(ranges_.begin(), ranges_.end(),
                               [](const BlockedRange& r) { return r.automatic; }),
                ranges_.end());
}

void BlockedRanges::sanitize() {
  // 1. unsinnige Eintraege verwerfen
  ranges_.erase(std::remove_if(ranges_.begin(), ranges_.end(),
                               [](const BlockedRange& r) {
                                 return !sane(r.lo_rpm, r.hi_rpm);
                               }),
                ranges_.end());

  // 2. sortieren
  std::sort(ranges_.begin(), ranges_.end(),
            [](const BlockedRange& a, const BlockedRange& b) {
              if (a.lo_rpm != b.lo_rpm) return a.lo_rpm < b.lo_rpm;
              return a.hi_rpm < b.hi_rpm;
            });

  // 3. verschmelzen. Baender, zwischen denen weniger als 2*kSnapMargin
  //    Platz bleibt, werden ebenfalls verschmolzen - dazwischen koennte
  //    kein Sollwert mit Sicherheitsabstand liegen.
  const float kGlueGap = 2.0f * kSnapMargin;
  std::vector<BlockedRange> out;
  for (const BlockedRange& r : ranges_) {
    if (!out.empty() && r.lo_rpm <= out.back().hi_rpm + kGlueGap) {
      BlockedRange& prev = out.back();
      prev.hi_rpm = std::max(prev.hi_rpm, r.hi_rpm);
      prev.automatic = prev.automatic && r.automatic;  // manuell dominiert
      if (!r.label.empty()) {
        prev.label = prev.label.empty() ? r.label : prev.label + " + " + r.label;
      }
    } else {
      out.push_back(r);
    }
  }
  if (out.size() > kMaxRanges) out.resize(kMaxRanges);
  ranges_.swap(out);
}

bool BlockedRanges::isBlocked(float n_rpm) const { return find(n_rpm) != nullptr; }

const BlockedRange* BlockedRanges::find(float n_rpm) const {
  for (const BlockedRange& r : ranges_) {
    if (r.contains(n_rpm)) return &r;
  }
  return nullptr;
}

SnapResult BlockedRanges::nearestAllowed(float n_rpm, float n_min,
                                         float n_max) const {
  SnapResult res;
  if (!std::isfinite(n_rpm) || n_max < n_min) return res;

  const float wanted = std::min(std::max(n_rpm, n_min), n_max);
  if (!isBlocked(wanted)) {
    res.ok = true;
    res.adjusted = (wanted != n_rpm);
    res.n_rpm = wanted;
    return res;
  }
  res.adjusted = true;

  // Nach unten suchen: unter die untere Kante des Bandes, in dem wir
  // stecken; danach weiter, falls dort das naechste Band beginnt. Durch
  // sanitize() liegen die Baender mehr als 2*kSnapMargin auseinander,
  // also genuegt ein Schritt pro Band.
  float down = wanted;
  bool down_ok = false;
  for (std::size_t guard = 0; guard <= ranges_.size(); ++guard) {
    const BlockedRange* band = find(down);
    if (band == nullptr) {
      down_ok = (down >= n_min);
      break;
    }
    down = band->lo_rpm - kSnapMargin;
    if (down < n_min) break;
  }

  float up = wanted;
  bool up_ok = false;
  for (std::size_t guard = 0; guard <= ranges_.size(); ++guard) {
    const BlockedRange* band = find(up);
    if (band == nullptr) {
      up_ok = (up <= n_max);
      break;
    }
    up = band->hi_rpm + kSnapMargin;
    if (up > n_max) break;
  }

  if (down_ok && up_ok) {
    const float d_down = wanted - down;
    const float d_up = up - wanted;
    res.n_rpm = (d_up < d_down) ? up : down;  // Gleichstand -> kleinere Drehzahl
    res.ok = true;
  } else if (down_ok) {
    res.n_rpm = down;
    res.ok = true;
  } else if (up_ok) {
    res.n_rpm = up;
    res.ok = true;
  }
  return res;
}

void BlockedRanges::merge(const BlockedRanges& other) {
  for (const BlockedRange& r : other.all()) {
    if (ranges_.size() >= kMaxRanges) break;
    ranges_.push_back(r);
  }
  sanitize();
}

}  // namespace wk
