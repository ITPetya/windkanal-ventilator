// =====================================================================
// Gemeinsamer Zustand der Anwendung
//
// Ein einziges Objekt haelt Konfiguration, Protokoll, Regelung,
// Messkette und Ablage. Die Regelung laeuft in einer eigenen Task auf
// Core 1, Netzwerk und Weboberflaeche auf Core 0. Alles, was beide
// Seiten anfassen, geht ueber mutex() - Befehle aus dem Web werden
// damit zwischen zwei Regeltakten ausgefuehrt, nie mitten in einem.
// =====================================================================
#pragma once

#include <freertos/FreeRTOS.h>
#include <freertos/semphr.h>

#include <cstdint>

#include "BootInfo.h"
#include "ReleaseGate.h"
#include "Config.h"
#include "EventLog.h"
#include "FanController.h"
#include "ResonanceRunner.h"
#include "TelemetryRing.h"
#include "hal/EscOutput.h"
#include "hal/SensorHub.h"
#include "net/Storage.h"

namespace wk {

/// Laufzeitzaehler fuer die Diagnoseanzeige.
struct RuntimeStats {
  uint32_t control_ticks = 0;
  uint32_t control_overruns = 0;   ///< Takt laenger als 20 ms
  uint32_t max_tick_us = 0;
  uint32_t loop_us = 0;
  uint32_t free_heap = 0;
  uint32_t min_free_heap = 0;
  uint32_t uptime_s = 0;
};

class App {
 public:
  static constexpr uint32_t kControlPeriodMs = 20;   // 50 Hz
  static constexpr float kControlDt = 0.02f;

  App();

  /// Reihenfolge ist wichtig: zuerst der ESC (Leerlaufsignal), dann
  /// Dateisystem und Konfiguration, dann Sensoren, dann die Regelung.
  void begin();

  /// Startet die Regeltask (Core 1, Prioritaet 5).
  void startControlTask();

  /// Ein Regelschritt - wird von der Task aufgerufen.
  void controlStep();

  /// Nimmt die Sperre fuer einen Bedienbefehl. Rueckgabe false =
  /// Zeitueberschreitung (dann Befehl ablehnen, nicht blind ausfuehren).
  bool lock(uint32_t timeout_ms = 50);
  void unlock();

  Config& config() { return cfg_; }
  EventLog& log() { return log_; }
  FanController& controller() { return ctrl_; }
  ResonanceRunner& runner() { return runner_; }
  SensorHub& sensors() { return sensors_; }

  /// Simulationsbetrieb ein- oder ausschalten. Fasst das Umschalten
  /// der Messkette und der Ausbaustufe zusammen - deshalb nie
  /// sensors().setSimulate() direkt aufrufen.
  void setSimulate(bool on);
  Storage& storage() { return storage_; }
  TelemetryRing& csv() { return csv_; }
  EscOutput& esc() { return esc_; }
  const RuntimeStats& stats() const { return stats_; }

  /// Startgrund, Boot-Kennung und Neustartzaehler. Einmal beim Start
  /// ermittelt, danach unveraenderlich.
  const BootInfo& boot() const { return boot_; }

  /// Die Freigabe mit Bestaetigung an der Anzeige.
  ///
  /// Sie besteht auch in einem Programm ohne Anzeigenunterstuetzung -
  /// dann aber ungenutzt, damit der Rest des Programms nicht an zwei
  /// Stellen unterschiedlich uebersetzt wird. Ob sie wirkt, sagt
  /// `releaseGateActive()`.
  ReleaseGate& release() { return release_; }
  const ReleaseGate& release() const { return release_; }

  /// Ob die Freigabe ueber die Anzeige laeuft. In einem Programm ohne
  /// WK_WITH_DISPLAY bleibt die Freigabe wie bisher: in der
  /// Oberflaeche erteilt, nach jedem Neustart gesperrt.
  /// Begruendung: Features.h und docs/Display-Konzept.md, Abschnitt 1.4.
  static constexpr bool releaseGateActive() {
    return WK_WITH_DISPLAY != 0;
  }

  /// Uebertraegt den Zustand der Freigabe auf den Regler. Wird in
  /// jedem Regelschritt aufgerufen; oeffentlich, damit die Tests der
  /// Anwendung sie einzeln aufrufen koennen.
  void applyRelease(uint32_t now);

  /// Konfiguration speichern und an alle Module weitergeben.
  bool applyAndSaveConfig();

  /// Wird nach dem Ende eines Resonanzlaufs aufgerufen (speichert das
  /// Ergebnis als JSON).
  void persistResonanceIfNew();

 private:
  /// Startgrund aus esp_reset_reason(), Boot-Kennung und Zaehler aus
  /// dem NVS. Laeuft vor dem Dateisystem.
  void readBootInfo();
  /// Schreibt den Startgrund ins Protokoll (erst wenn es eine Senke
  /// hat, damit der Eintrag den naechsten Neustart ueberlebt).
  void logBootInfo();
  /// Holt eine Meldung der Freigabe ab und schreibt sie ins Protokoll.
  void drainReleaseNotes(uint32_t now);

  Config cfg_;
  EventLog log_{200};
  FanController ctrl_;
  ReleaseGate release_{};
  ResonanceRunner runner_;
  SensorHub sensors_;
  Storage storage_;
  TelemetryRing csv_;
  EscOutput esc_;
  RuntimeStats stats_{};
  BootInfo boot_{};

  SemaphoreHandle_t mutex_ = nullptr;
  /// Stellwert des vorigen Regeltakts, fuer das Streckenmodell.
  float last_throttle_pct_ = 0.0f;

  uint32_t last_csv_ms_ = 0;
  bool resonance_saved_ = true;
};

/// Einzige Instanz (in main.cpp angelegt).
extern App* app;

}  // namespace wk
