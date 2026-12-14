// SPDX-License-Identifier: MIT
// PID controller for closed-loop speed control (stage 2).
// =====================================================================
// PID-Drehzahlregler mit Vorsteuerung und Anti-Windup
//
// Auslegung und Startwerte: docs/Auslegungsbericht.md, Abschnitt 13
//   Kp = 0,007 %/(1/min)     Ki = 0,026 %/(1/min*s)     Kd = 0
// Besonderheiten:
//   * Vorsteuerung u_ff = 100 % * n_soll / (KV * U_Versorgung)
//   * D-Anteil auf den ISTWERT (nicht auf die Regelabweichung), damit
//     ein Sollwertsprung keinen Stossanteil erzeugt; zusaetzlich mit
//     PT1 gefiltert, weil das Hall-Signal bei 1 Impuls/Umdrehung
//     grobkoernig ist.
//   * Anti-Windup durch bedingte Integration: Der I-Anteil waechst
//     nicht weiter in die Richtung, in der der Ausgang schon in der
//     Begrenzung steht. Zusaetzlich wird der I-Anteil so begrenzt,
//     dass er allein den Stellbereich nicht ueberschreiten kann.
// =====================================================================
#pragma once

namespace wk {

struct PidConfig {
  float kp = 0.007f;        ///< %-Gas je 1/min Abweichung
  float ki = 0.026f;        ///< %-Gas je 1/min und Sekunde
  float kd = 0.0f;          ///< %-Gas je (1/min)/s
  float d_filter_tau_s = 0.08f;  ///< Zeitkonstante des D-Filters
  bool feed_forward = true;
  float motor_kv = 320.0f;  ///< 1/min je Volt (Typenschild)
  float supply_v = 24.0f;   ///< Netzteilspannung fuer die Vorsteuerung
  float ff_scale = 1.0f;    ///< Korrekturfaktor der Vorsteuerung (Lastschlupf)
};

struct PidTerms {
  float ff = 0.0f;
  float p = 0.0f;
  float i = 0.0f;
  float d = 0.0f;
  float out = 0.0f;         ///< begrenzter Stellwert in %
  float out_unclamped = 0.0f;
  bool saturated = false;
};

class Pid {
 public:
  void configure(const PidConfig& cfg) { cfg_ = cfg; }
  const PidConfig& config() const { return cfg_; }

  /// Setzt Integrator und D-Zustand zurueck. `integrator_preset` erlaubt
  /// einen stossfreien Uebergang (Bumpless Transfer), z. B. beim
  /// Umschalten von Gasvorgabe auf Drehzahlregelung.
  void reset(float integrator_preset = 0.0f);

  /// Vorsteueranteil fuer eine Solldrehzahl in Prozent Gas.
  float feedForward(float n_set_rpm) const;

  /// Ein Regelschritt. Alle Drehzahlen in 1/min, `dt` in Sekunden,
  /// Rueckgabe in Prozent Gas, begrenzt auf [out_min, out_max].
  PidTerms update(float n_set_rpm, float n_act_rpm, float dt,
                  float out_min, float out_max);

  float integrator() const { return integ_; }
  const PidTerms& last() const { return last_; }

 private:
  PidConfig cfg_{};
  float integ_ = 0.0f;
  float prev_meas_ = 0.0f;
  bool have_prev_ = false;
  float d_state_ = 0.0f;
  PidTerms last_{};
};

}  // namespace wk
