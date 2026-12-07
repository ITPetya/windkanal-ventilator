// =====================================================================
// Sicherheitsueberwachung
//
// Prueft bei jedem Regeltakt alle Grenzwerte und liefert den
// hoechstpriorisierten Fehler zurueck. Die Klasse entscheidet NICHT,
// was zu tun ist - das macht FanController -, sie stellt nur fest, ob
// und was verletzt ist. Dadurch laesst sich jede Abschaltbedingung
// einzeln auf dem PC testen.
//
// Schwere Fehler (FaultSeverity::Hard) fuehren sofort zum
// Leerlaufsignal, weil weiterdrehen die Lage verschlimmert:
//   Not-Aus, Ueberdrehzahl, Vibrationsgrenzwert, Vibrationssprung,
//   Ueberstrom, fehlendes Drehzahlsignal.
// Leichte Fehler (Soft) werden ueber die Rampe heruntergefahren, weil
// ein abruptes Abschalten keinen Vorteil bringt:
//   Uebertemperatur, Spannungsfehler, Totmann, Sensorausfall.
// =====================================================================
#pragma once

#include <cstdint>
#include <deque>

#include "Config.h"
#include "Types.h"

namespace wk {

class SafetySupervisor {
 public:
  void configure(const Limits& limits) { limits_ = limits; }
  const Limits& limits() const { return limits_; }

  /// Setzt alle Verlaufsspeicher zurueck (nach dem Quittieren und vor
  /// jedem Start).
  void reset(uint32_t t_ms);

  /// Lebenszeichen der Bedienoberflaeche oder eines API-Clients.
  void heartbeat(uint32_t t_ms) { last_heartbeat_ms_ = t_ms; have_heartbeat_ = true; }
  bool heartbeatLost(uint32_t t_ms) const;
  uint32_t heartbeatAgeMs(uint32_t t_ms) const;

  /// Hauptpruefung.
  /// `motor_energized`  true, wenn der Regler mehr als Leerlauf bekommt
  ///                    (nur dann ist ein fehlendes Hall-Signal ein Fehler)
  /// `require_heartbeat` true, wenn ein Lauf aktiv ist
  /// `n_limit_rpm`      aktuell gueltige Betriebsgrenze (Normal/Pruefmodus)
  Fault evaluate(const SensorSnapshot& s, uint32_t t_ms, bool motor_energized,
                 bool require_heartbeat, float n_limit_rpm);

  uint32_t warnings() const { return warnings_; }

  /// Grundlinie des Vibrationsfensters (kleinster Wert im Sprungfenster),
  /// nur fuer die Anzeige.
  float vibrationBaseline() const;

 private:
  struct VibSample {
    uint32_t t_ms;
    float rms_g;
  };

  void pushVibration(float rms_g, uint32_t t_ms);

  Limits limits_{};
  uint32_t warnings_ = kWarnNone;

  std::deque<VibSample> vib_history_;

  uint32_t last_heartbeat_ms_ = 0;
  bool have_heartbeat_ = false;

  // Zeitpunkte, ab denen eine Bedingung ununterbrochen gilt
  // (0 = gilt gerade nicht).
  uint32_t hall_missing_since_ms_ = 0;
  uint32_t power_missing_since_ms_ = 0;
  uint32_t vib_missing_since_ms_ = 0;
  uint32_t temp_missing_since_ms_ = 0;
  bool reset_done_ = false;
};

}  // namespace wk
