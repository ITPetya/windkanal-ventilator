// SPDX-License-Identifier: MIT
// Release state machine: requested in the browser, confirmed at the box.
// =====================================================================
// ReleaseGate - Freigabe mit Bestaetigung am Geraet
//
// Konzept: docs/Display-Konzept.md, Abschnitt 1.
//
// WOZU DAS GUT IST
// Die Freigabe soll bezeugen, dass jemand am Geraet steht und
// hinsieht - dass der Kanal frei ist, das Gitter sitzt und niemand die
// Haende drin hat. Diese Aussage kann nur treffen, wer dort steht.
// Angefordert wird deshalb in der Weboberflaeche, bestaetigt aber nur
// an der Anzeige am Steuerkasten.
//
// Umgekehrt gilt: Stopp hat immer Vorrang, von ueberall. Anhalten darf
// jeder, jederzeit. Nur das Anfahren braucht zwei Beteiligte.
//
// WARUM EINE EIGENE ZUSTANDSMASCHINE
// FanState beschreibt den Antrieb (steht, laeuft, faehrt herunter).
// Die Freigabe ist etwas anderes: Sie beschreibt, ob gefahren werden
// DARF, und laeuft nach ihren eigenen Fristen ab. Beides in einen
// Zustand zu pressen ergaebe ein Kreuzprodukt aus zwoelf Faellen, von
// denen die Haelfte nicht vorkommt. Getrennt bleibt jede Maschine
// klein genug, um sie vollstaendig zu testen.
//
// Diese Klasse kennt weder Anzeige noch Webserver noch Regler. Sie
// bekommt Ereignisse und gibt Entscheidungen zurueck - und laeuft
// damit vollstaendig auf dem Rechner, ohne ESP32 und ohne Display.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>

namespace wk {

/// Zustand der Freigabe. Siehe Diagramm in docs/Display-Konzept.md.
enum class ReleaseState : uint8_t {
  NoJob = 0,       ///< KEIN AUFTRAG - keine Freigabe, keine angefordert
  Requested,       ///< ANFORDERUNG laeuft, Anzeige fragt nach
  GrantedIdle,     ///< BEREIT - bestaetigt, Ventilator steht
  GrantedRunning,  ///< LAEUFT - bestaetigt, Ventilator laeuft
  Reconfirm,       ///< BESTAETIGEN - Nachfrage mit Countdown, laeuft weiter
  Lapsing,         ///< Freigabe erloschen, Ventilator faehrt herunter
};

const char* toString(ReleaseState s);

/// Klartext fuer die Statuszeile der Anzeige (Konzept, Abschnitt 1.5).
const char* releaseStateText(ReleaseState s);

/// Warum die Freigabe zuletzt endete. Fuer Protokoll und Oberflaeche:
/// "abgelehnt" und "verfallen" sehen fuer den Anfordernden gleich aus,
/// sind aber verschiedene Vorgaenge - einmal hat jemand nein gesagt,
/// einmal hat niemand hingesehen.
enum class ReleaseEnd : uint8_t {
  None = 0,
  Rejected,        ///< am Geraet abgelehnt
  RequestExpired,  ///< Anforderung nicht beantwortet
  IdleExpired,     ///< bestaetigt, aber nicht angefahren
  NotReconfirmed,  ///< Nachbestaetigung im Lauf ausgeblieben
  StoppedByWeb,    ///< Stopp in der Bedienoberflaeche
  Fault,           ///< Stoerung
  DisplayLost,     ///< Anzeige meldet sich nicht mehr
  Restart,         ///< Neustart der Steuerung
  GuardsOpen,      ///< Schutzeinrichtungen nicht montiert
};

const char* releaseEndCode(ReleaseEnd e);
const char* releaseEndText(ReleaseEnd e);

/// Fristen. Die Grenzen stehen hier und nicht in der Oberflaeche,
/// damit sie nicht an zwei Stellen gepflegt werden muessen.
struct ReleaseTimings {
  /// Wie lange eine Anforderung auf Antwort wartet.
  uint32_t request_ms = 60000;
  static constexpr uint32_t kRequestMin = 15000;   // darunter schafft
  static constexpr uint32_t kRequestMax = 120000;  // es niemand

  /// Wie lange eine Freigabe im Stillstand gilt, wenn nicht
  /// angefahren wird.
  uint32_t idle_ms = 60000;
  static constexpr uint32_t kIdleMin = 30000;
  static constexpr uint32_t kIdleMax = 300000;

  /// Abstand der Nachbestaetigungen im Lauf.
  /// Vom Auftraggeber vorgegeben: 1 bis 10 Minuten.
  uint32_t running_ms = 300000;
  static constexpr uint32_t kRunningMin = 60000;
  static constexpr uint32_t kRunningMax = 600000;

  /// Countdown der Nachbestaetigung, bevor heruntergefahren wird.
  uint32_t reconfirm_ms = 30000;
  static constexpr uint32_t kReconfirmMin = 10000;
  static constexpr uint32_t kReconfirmMax = 60000;

  /// Ab wann die Anzeige als ausgefallen gilt. Dieselbe Frist wie beim
  /// Totmann der Bedienoberflaeche, und aus demselben Grund: Ein
  /// eingefrorenes Bild sieht aus wie ein gueltiges.
  uint32_t display_timeout_ms = 2000;

  /// Begrenzt alle Werte auf ihre Grenzen. Gibt true zurueck, wenn
  /// etwas geaendert wurde.
  bool clamp();
};

/// Was die Anzeige gerade zeigen soll.
struct ReleasePrompt {
  bool active = false;       ///< Nachfrage anzeigen (blinkend)
  bool is_reconfirm = false; ///< Nachbestaetigung statt Erstanforderung
  uint32_t remaining_ms = 0; ///< Restzeit, fuer den Countdown
  std::string who;           ///< Wer angefordert hat
};

/// Die Zustandsmaschine.
///
/// Zeit kommt von aussen (Millisekunden seit dem Start), genau wie bei
/// FanController. Damit laesst sich jede Frist im Test in einem
/// Sekundenbruchteil durchfahren, statt eine Minute zu warten.
class ReleaseGate {
 public:
  ReleaseGate() = default;

  /// Nach jedem Neustart: KEIN AUFTRAG. Der Wiederanlaufschutz gilt
  /// auch fuer die Freigabe - und zwar als erstes, nicht als
  /// Sonderfall.
  void begin(uint32_t t_ms);

  // --- Ereignisse von aussen ----------------------------------------

  /// Anforderung aus der Weboberflaeche. `who` ist der Name, der auf
  /// der Anzeige erscheint. Gibt false zurueck, wenn gerade keine
  /// Anforderung moeglich ist (es laeuft schon eine, oder es besteht
  /// bereits eine Freigabe).
  /// `hazard_ack` ist die Bestaetigung der Berstgefahr.
  ///
  /// Warum das hier verlangt wird und nicht nur in der Oberflaeche:
  /// Ein Dialogfeld im Browser ist ein Hinweis fuer den, der ihn sieht.
  /// Die Anforderung kann aber auch aus einem Messrechnerprogramm
  /// kommen, und das sieht keine Dialogfelder. Wenn der Hinweis
  /// etwas bedeuten soll, muss er Teil der Anforderung sein - ein Feld,
  /// das ein Programm bewusst setzen muss.
  ///
  /// Das ersetzt kein Schutzblech. Es stellt nur sicher, dass niemand
  /// behaupten kann, er habe von der Berstgefahr nichts gewusst.
  bool request(const std::string& who, uint32_t t_ms,
               bool hazard_ack = true);

  /// Bestaetigung an der Anzeige. Gilt fuer die Erstanforderung wie
  /// fuer die Nachbestaetigung. false, wenn gerade nichts zu
  /// bestaetigen ist - ein Druck ins Leere darf keine Freigabe
  /// erzeugen.
  bool confirm(uint32_t t_ms);

  /// Ablehnung an der Anzeige.
  bool reject(uint32_t t_ms);

  /// Stopp in der Bedienoberflaeche. Hat immer Vorrang und wirkt aus
  /// jedem Zustand.
  void webStop(uint32_t t_ms);

  /// Der Ventilator ist angefahren (FanState wurde Running).
  void noteStarted(uint32_t t_ms);

  /// Der Ventilator steht wieder (Rampe zu Ende oder nie gelaufen).
  void noteStopped(uint32_t t_ms);

  /// Stoerung. Beendet die Freigabe wie ein Stopp.
  void noteFault(uint32_t t_ms);

  /// Lebenszeichen der Anzeige. Ohne dieses gilt sie als ausgefallen.
  void displayAlive(uint32_t t_ms);

  /// Betrieb ohne Anzeige ausdruecklich erlaubt (Konfiguration,
  /// Vorgabe aus). Dann wird das Lebenszeichen nicht verlangt und die
  /// Bestaetigung darf auch aus der Oberflaeche kommen.
  void setAllowWithoutDisplay(bool allow) { allow_without_display_ = allow; }

  /// Zustand der Schutzeinrichtungen von aussen hereinreichen.
  ///
  /// true heisst: montiert, oder der Eingang ist abgeschaltet. Siehe
  /// Guards.h - die Entprellung und die Entscheidung "abgeschaltet
  /// heisst frei" stehen dort, nicht hier.
  void setGuardsOk(bool ok) { guards_ok_ = ok; }
  bool guardsOk() const { return guards_ok_; }
  bool allowWithoutDisplay() const { return allow_without_display_; }

  /// Fristen setzen (aus der Konfiguration, bereits begrenzt).
  void setTimings(const ReleaseTimings& t) { timings_ = t; }
  const ReleaseTimings& timings() const { return timings_; }

  // --- Zeitschritt ---------------------------------------------------

  /// Laesst die Fristen ablaufen. Muss regelmaessig aufgerufen werden.
  void update(uint32_t t_ms);

  // --- Abfrage --------------------------------------------------------

  ReleaseState state() const { return state_; }

  /// Darf der Antrieb Gas bekommen? Das ist die einzige Frage, die der
  /// Regler stellt.
  bool releaseGranted() const {
    return state_ == ReleaseState::GrantedIdle ||
           state_ == ReleaseState::GrantedRunning ||
           state_ == ReleaseState::Reconfirm;
  }

  /// Soll der Antrieb herunterfahren? Nur in Lapsing - und dort mit
  /// der normalen Rampe, nicht als Notbremsung.
  bool wantsRampDown() const { return state_ == ReleaseState::Lapsing; }

  /// Nachfrage fuer die Anzeige.
  ReleasePrompt prompt(uint32_t t_ms) const;

  /// Restzeit der laufenden Frist, 0 wenn keine laeuft.
  uint32_t remainingMs(uint32_t t_ms) const;

  /// Gilt die Anzeige als vorhanden?
  bool displayPresent(uint32_t t_ms) const;

  ReleaseEnd lastEnd() const { return last_end_; }
  const std::string& requestedBy() const { return who_; }

  /// Ereignis fuer das Protokoll, falls seit dem letzten Abruf eines
  /// entstanden ist. Leer, wenn nichts anliegt.
  ///
  /// Warum abgeholt und nicht selbst geschrieben: Diese Klasse kennt
  /// den Ereignisspeicher nicht - sonst liesse sie sich nicht ohne ihn
  /// testen.
  struct Note {
    bool valid = false;
    bool warn = false;      ///< als Warnung protokollieren
    std::string code;       ///< z. B. "release.granted"
    std::string text;       ///< Klartext
  };
  Note takeNote();

 private:
  void enter(ReleaseState next, uint32_t t_ms);
  void end(ReleaseEnd why, uint32_t t_ms);
  void note(bool warn, const std::string& code, const std::string& text);

  ReleaseState state_ = ReleaseState::NoJob;
  ReleaseEnd last_end_ = ReleaseEnd::None;
  ReleaseTimings timings_{};

  uint32_t since_ms_ = 0;          ///< wann der Zustand begann
  uint32_t last_confirm_ms_ = 0;   ///< letzte Bestaetigung im Lauf
  uint32_t display_seen_ms_ = 0;   ///< letztes Lebenszeichen
  bool display_ever_seen_ = false;
  bool allow_without_display_ = false;

  /// Schutzeinrichtungen in Ordnung. Vorgabe true, weil der Eingang in
  /// der Vorgabe abgeschaltet ist - wer ihn einschaltet, reicht den
  /// wirklichen Zustand herein.
  bool guards_ok_ = true;
  std::string who_;

  Note note_{};
};

}  // namespace wk
