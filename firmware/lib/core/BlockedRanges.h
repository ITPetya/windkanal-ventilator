// SPDX-License-Identifier: MIT
// Blocked speed ranges (resonances) the fan must traverse, never dwell in.
// =====================================================================
// Sperrbereiche (Drehzahlbaender, in denen nicht verweilt werden darf)
//
// Quellen: automatisch aus dem Resonanzlauf oder manuell eingetragen.
// Die Liste wird immer bereinigt gehalten: aufsteigend sortiert und
// ohne Ueberlappungen (ueberlappende Baender werden verschmolzen).
// =====================================================================
#pragma once

#include <cstddef>
#include <string>
#include <vector>

namespace wk {

struct BlockedRange {
  float lo_rpm = 0.0f;
  float hi_rpm = 0.0f;
  bool automatic = false;   ///< true = aus dem Resonanzlauf
  std::string label;

  bool contains(float n) const { return n >= lo_rpm && n <= hi_rpm; }
  float width() const { return hi_rpm - lo_rpm; }
};

/// Ergebnis der Sollwertkorrektur.
struct SnapResult {
  bool ok = false;        ///< false = im erlaubten Bereich gibt es keine Drehzahl
  bool adjusted = false;  ///< true = der Wunschwert lag in einem Sperrbereich
  float n_rpm = 0.0f;
};

class BlockedRanges {
 public:
  static constexpr std::size_t kMaxRanges = 12;
  /// Mindestabstand, mit dem ein korrigierter Sollwert ausserhalb eines
  /// Sperrbereichs zu liegen kommt (1/min). Direkt an der Bandkante
  /// waere man noch in der Resonanz.
  static constexpr float kSnapMargin = 25.0f;

  /// Fuegt ein Band hinzu. Gibt false zurueck, wenn die Liste voll ist
  /// oder das Band unsinnig (lo >= hi, negative Werte) ist.
  bool add(float lo_rpm, float hi_rpm, bool automatic, const std::string& label);

  /// Ersetzt das Band an Position `index`.
  bool replaceAt(std::size_t index, float lo_rpm, float hi_rpm, bool automatic,
                 const std::string& label);

  bool removeAt(std::size_t index);

  /// Entfernt alle automatisch gefundenen Baender (vor einem neuen
  /// Resonanzlauf); manuelle Eintraege bleiben erhalten.
  void clearAutomatic();
  void clearAll() { ranges_.clear(); }

  /// Sortiert, begrenzt und verschmilzt ueberlappende oder sich
  /// beruehrende Baender. Wird nach jeder Aenderung selbst aufgerufen.
  void sanitize();

  bool isBlocked(float n_rpm) const;
  const BlockedRange* find(float n_rpm) const;

  /// Naechste zulaessige Drehzahl zu `n_rpm` innerhalb [n_min, n_max].
  /// Bei gleichem Abstand nach oben und unten wird die kleinere
  /// Drehzahl gewaehlt (konservativ).
  SnapResult nearestAllowed(float n_rpm, float n_min, float n_max) const;

  std::size_t size() const { return ranges_.size(); }
  bool empty() const { return ranges_.empty(); }
  const BlockedRange& at(std::size_t i) const { return ranges_[i]; }
  const std::vector<BlockedRange>& all() const { return ranges_; }

  /// Uebernimmt eine fremde Liste (z. B. das Ergebnis eines
  /// Resonanzlaufs) und verschmilzt sie mit den vorhandenen Baendern.
  void merge(const BlockedRanges& other);

 private:
  std::vector<BlockedRange> ranges_;
};

}  // namespace wk
