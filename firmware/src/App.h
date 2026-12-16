// SPDX-License-Identifier: MIT
// Ties everything together: control task, sensors, release, panel, logging.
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
#include "Guards.h"
#include "ReleaseGate.h"
#include "DisplayModel.h"
#include "hal/DisplayPanel.h"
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

  /// Startet die Anzeigetask (Core 0, Prioritaet 1, 5 Hz).
  ///
  /// Niedrige Prioritaet und der andere Kern sind kein Zufall: Ein
  /// SPI-Streifen dauert rund 11 ms. Liefe das Zeichnen auf Kern 1
  /// oder mit hoher Prioritaet, hielte es den 20-ms-Regeltakt an.
  /// Geht es eng zu, leidet die Bildrate - nicht die Regelung.
  void startDisplayTask();

  /// Stoesst die Vierpunkt-Kalibrierung des Touch an. Gibt false
  /// zurueck, wenn der Motor nicht gesperrt ist oder keine Anzeige da
  /// ist. Die Kalibrierung selbst laeuft in der Anzeigetask - sie
  /// blockiert rund eine halbe Minute, und zwei Tasks duerfen nicht
  /// gleichzeitig auf das Panel schreiben.
  bool requestTouchCalibration();

  /// Ob eine angestossene Kalibrierung noch aussteht oder laeuft.
  /// Ohne Anzeige immer false (Definition in App.cpp, beide Zweige).
  bool touchCalibrationPending() const;

  /// Stoesst den Selbsttest der Anzeige an (Hintergrundlicht,
  /// Kennung, Farbflaechen, Touch-Rohwerte). Dieselbe Bedingung wie
  /// bei der Kalibrierung: nur bei gesperrtem Motor und ohne laufende
  /// Freigabe. Er dauert rund 19 Sekunden und laeuft in der
  /// Anzeigetask, aber **nicht am Stueck** - zwischen den Phasen gibt
  /// die Task ihr Lebenszeichen weiter, sonst meldete die
  /// Freigabe-Logik die Anzeige als ausgefallen.
  bool requestDisplaySelfTest();

  /// Ob der Selbsttest ansteht oder laeuft.
  bool displaySelfTestPending() const;

  /// Das Ergebnis des letzten Selbsttests. Ohne Anzeige immer
  /// `valid == false`. Als Wert, nicht als Verweis: In der Fassung
  /// ohne Anzeige gibt es kein Panel, auf dessen Feld man verweisen
  /// koennte.
  SelfTestResult displaySelfTestResult() const;

  /// Holt den naechsten Touch-Rohwert des laufenden Selbsttests ab.
  /// Gedruckt wird in der Konsolentask - Begruendung an
  /// DisplayPanel::nextRawSample.
  bool nextTouchRaw(TouchRaw& out);

  /// Ein Anzeigeschritt. Oeffentlich, damit die Task ihn rufen kann.
  void displayStep();

  /// Verbrauchte Energie seit dem Einschalten, in Wh. Negativ, wenn es
  /// keine Leistungsmessung gibt - eine 0 waere dort keine fehlende
  /// Angabe, sondern eine falsche.
  float energyWh() const {
    return cfg_.features.power ? energy_wh_ : -1.0f;
  }

  /// Zustand des Netzes. Kommt von aussen (der Webserver weiss es,
  /// nicht die Anwendung) und wird nur weitergereicht.
  void setNetState(bool connected, int clients, const std::string& ip) {
    net_connected_ = connected;
    net_clients_ = clients;
    net_ip_ = ip;
  }

  /// Geschwindigkeit in der Messstrecke, falls der Messrechner sie
  /// liefert. Negativ = keine Angabe.
  void setTunnelSpeed(float mps) { tunnel_mps_ = mps; }
  float tunnelSpeed() const { return tunnel_mps_; }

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
  const GuardInput& guards() const { return guards_; }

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
  void drainGuardNotes(uint32_t now);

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
  EventLog log_{80};   // 16.12.2026: 200 Ereignisse mit Texten belegten ca. 25 kB; alles steht ohnehin in events.log
  FanController ctrl_;
  ReleaseGate release_{};

  /// Eingang "Schutzeinrichtungen montiert". In der Vorgabe
  /// abgeschaltet und dann ohne Wirkung (Guards.h).
  GuardInput guards_{};

  /// Energiezaehler. Wird im Regelschritt integriert, nicht in der
  /// Anzeige - sonst haenge der Wert an der Bildrate.
  float energy_wh_ = 0.0f;

  bool net_connected_ = false;
  int net_clients_ = 0;
  std::string net_ip_;
  float tunnel_mps_ = -1.0f;
#if WK_WITH_DISPLAY
  /// Von der seriellen Konsole gesetzt, von der Anzeigetask gelesen
  /// und zurueckgesetzt. `volatile` reicht: ein Schreiber, ein Leser,
  /// ein Byte.
  volatile bool calibrate_touch_ = false;
  volatile bool selftest_request_ = false;
  DisplayPanel panel_{};
  DisplayModel display_{cfg_};
  uint32_t run_started_ms_ = 0;   ///< Beginn des laufenden Laufs
#endif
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
