// SPDX-License-Identifier: MIT
// Independent safety watchdog: overspeed, overcurrent, heartbeat, sensors.
#include "SafetySupervisor.h"

#include <algorithm>
#include <cmath>

namespace wk {

namespace {

/// Monotone Differenz, robust gegen Ueberlauf von uint32_t (nach
/// 49,7 Tagen Laufzeit).
inline uint32_t elapsed(uint32_t now, uint32_t then) { return now - then; }

/// Haelt einen "gilt seit"-Zeitstempel nach. Rueckgabe: Dauer in ms,
/// 0 wenn die Bedingung nicht gilt.
inline uint32_t track(bool condition, uint32_t& since, uint32_t now) {
  if (!condition) {
    since = 0;
    return 0;
  }
  if (since == 0) {
    since = (now == 0) ? 1 : now;  // 0 ist der Marker "gilt nicht"
    return 0;
  }
  return elapsed(now, since);
}

}  // namespace

void SafetySupervisor::reset(uint32_t t_ms) {
  warnings_ = kWarnNone;
  vib_history_.clear();
  hall_missing_since_ms_ = 0;
  power_missing_since_ms_ = 0;
  vib_missing_since_ms_ = 0;
  temp_missing_since_ms_ = 0;
  last_heartbeat_ms_ = t_ms;
  reset_done_ = true;
}

uint32_t SafetySupervisor::heartbeatAgeMs(uint32_t t_ms) const {
  if (!have_heartbeat_) return limits_.watchdog_ms + 1;
  // Das Lebenszeichen kommt aus der Web-Task und kann JUENGER sein als
  // der Zeitstempel, mit dem die Regelung diesen Durchlauf begonnen hat.
  // Ohne diese Abfrage liefert die vorzeichenlose Differenz dann rund
  // 4,29 Milliarden ms - und der Totmann loest aus, obwohl die
  // Bedienung gerade erst ein Lebenszeichen geschickt hat (am
  // Projektaufbau 25.12.2026: "Wert 4294967296.00, Grenze 2000.00").
  const int32_t d = static_cast<int32_t>(t_ms - last_heartbeat_ms_);
  if (d < 0) return 0;
  return static_cast<uint32_t>(d);
}

bool SafetySupervisor::heartbeatLost(uint32_t t_ms) const {
  return heartbeatAgeMs(t_ms) > limits_.watchdog_ms;
}

void SafetySupervisor::pushVibration(float rms_g, uint32_t t_ms) {
  vib_history_.push_back(VibSample{t_ms, rms_g});
  while (!vib_history_.empty() &&
         elapsed(t_ms, vib_history_.front().t_ms) > limits_.vib_jump_window_ms) {
    vib_history_.pop_front();
  }
  // Harte Obergrenze, damit der Speicher nicht wachsen kann
  while (vib_history_.size() > 512) vib_history_.pop_front();
}

float SafetySupervisor::vibrationBaseline() const {
  if (vib_history_.empty()) return 0.0f;
  float lo = vib_history_.front().rms_g;
  for (const VibSample& v : vib_history_) lo = std::min(lo, v.rms_g);
  return lo;
}

Fault SafetySupervisor::evaluate(const SensorSnapshot& s, uint32_t t_ms,
                                 bool motor_energized, bool require_heartbeat,
                                 float n_limit_rpm) {
  warnings_ = kWarnNone;
  Fault f;

  // --- 1. Ueberdrehzahl ----------------------------------------------
  // Nur mit Drehzahlmessung moeglich. In Stufe 1 tritt an ihre Stelle
  // die Gasbegrenzung (Config::throttleLimitPct) - die kann eine
  // Ueberdrehzahl nicht erkennen, sondern nur verhindern.
  const float n_trip = limits_.tripSpeed(n_limit_rpm);
  if (features_.speed && s.n_valid && s.n_rpm > n_trip) {
    return Fault{FaultCode::OverSpeed, FaultSeverity::Hard, s.n_rpm, n_trip};
  }

  // --- 2. Vibration ---------------------------------------------------
  if (!features_.vibration) {
    // nicht vorgesehen: kein Fehler, keine Warnung
  } else if (s.vib_valid) {
    pushVibration(s.vib_rms_g, t_ms);
    if (s.vib_rms_g > limits_.vib_rms_trip_g) {
      return Fault{FaultCode::VibrationTrip, FaultSeverity::Hard, s.vib_rms_g,
                   limits_.vib_rms_trip_g};
    }
    // Ploetzlicher Anstieg: Abstand zum kleinsten Wert im Fenster. Das
    // Fenster muss dafuer schon gefuellt sein (mindestens die halbe
    // Fensterzeit), sonst meldet jeder Anlauf einen Sprung.
    if (vib_history_.size() >= 4 &&
        elapsed(t_ms, vib_history_.front().t_ms) >= limits_.vib_jump_window_ms / 2) {
      const float base = vibrationBaseline();
      if (s.vib_rms_g - base > limits_.vib_jump_g) {
        return Fault{FaultCode::VibrationJump, FaultSeverity::Hard,
                     s.vib_rms_g - base, limits_.vib_jump_g};
      }
    }
    if (s.vib_rms_g > limits_.vib_rms_warn_g) warnings_ |= kWarnVibration;
  } else {
    warnings_ |= kWarnNoVibSensor;
  }

  // --- 3. Strom -------------------------------------------------------
  if (!features_.power) {
    // nicht vorgesehen
  } else if (s.power_valid) {
    if (s.current_a > limits_.current_trip_a) {
      return Fault{FaultCode::OverCurrent, FaultSeverity::Hard, s.current_a,
                   limits_.current_trip_a};
    }
    if (s.current_a > limits_.current_warn_a) warnings_ |= kWarnCurrent;
  } else {
    warnings_ |= kWarnNoPowerSensor;
  }

  // --- 4. Drehzahlsignal fehlt bei laufendem Motor --------------------
  const uint32_t hall_gone = track(
      features_.speed && motor_energized && !s.n_valid, hall_missing_since_ms_,
      t_ms);
  if (hall_gone > limits_.hall_timeout_ms) {
    return Fault{FaultCode::HallLost, FaultSeverity::Hard,
                 static_cast<float>(hall_gone),
                 static_cast<float>(limits_.hall_timeout_ms)};
  }

  // --- 5. Temperatur (leichter Fehler: Rampe) -------------------------
  if (!features_.temperature) {
    // nicht vorgesehen
  } else if (s.temp_valid) {
    if (s.temp_c > limits_.temp_trip_c) {
      return Fault{FaultCode::OverTemp, FaultSeverity::Soft, s.temp_c,
                   limits_.temp_trip_c};
    }
    if (s.temp_c > limits_.temp_warn_c) warnings_ |= kWarnTemp;
  } else {
    warnings_ |= kWarnNoTempSensor;
  }

  // --- 6. Spannung ----------------------------------------------------
  if (features_.power && s.power_valid && motor_energized) {
    if (s.voltage_v < limits_.voltage_min_v) {
      return Fault{FaultCode::UnderVoltage, FaultSeverity::Soft, s.voltage_v,
                   limits_.voltage_min_v};
    }
    if (s.voltage_v > limits_.voltage_max_v) {
      return Fault{FaultCode::OverVoltage, FaultSeverity::Soft, s.voltage_v,
                   limits_.voltage_max_v};
    }
  }

  // --- 7. Totmann -----------------------------------------------------
  // Gilt in jeder Ausbaustufe. Die Totmann-Funktion haengt an keinem
  // Sensor, sondern am Lebenszeichen der Bedienung.
  if (require_heartbeat && heartbeatLost(t_ms)) {
    return Fault{FaultCode::Watchdog, FaultSeverity::Soft,
                 static_cast<float>(heartbeatAgeMs(t_ms)),
                 static_cast<float>(limits_.watchdog_ms)};
  }

  // --- 8. Messkette ausgefallen (nur bei laufendem Motor) -------------
  // Gezaehlt wird nur, was die Anlage besitzt. Ein nicht vorgesehener
  // Sensor schweigt zu Recht und darf den Betrieb nicht verhindern.
  if (motor_energized) {
    const uint32_t p_gone = track(features_.power && !s.power_valid,
                                  power_missing_since_ms_, t_ms);
    const uint32_t v_gone = track(features_.vibration && !s.vib_valid,
                                  vib_missing_since_ms_, t_ms);
    const uint32_t t_gone = track(features_.temperature && !s.temp_valid,
                                  temp_missing_since_ms_, t_ms);
    const uint32_t worst = std::max({p_gone, v_gone, t_gone});
    if (worst > limits_.sensor_timeout_ms) {
      return Fault{FaultCode::SensorFail, FaultSeverity::Soft,
                   static_cast<float>(worst),
                   static_cast<float>(limits_.sensor_timeout_ms)};
    }
  } else {
    power_missing_since_ms_ = 0;
    vib_missing_since_ms_ = 0;
    temp_missing_since_ms_ = 0;
  }

  return f;
}

}  // namespace wk
