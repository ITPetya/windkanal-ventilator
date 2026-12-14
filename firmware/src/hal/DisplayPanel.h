// SPDX-License-Identifier: MIT
// SPI panel and touch driver (ST7796S / ILI9486, XPT2046).
// =====================================================================
// DisplayPanel - die Anzeige im Kastendeckel
//
// 4,0", 480 x 320, SPI, resistiver Touch (XPT2046).
// Konzept: docs/Display-Konzept.md.
//
// WAS HIER DRIN IST UND WAS NICHT
// Hier steht nur das Zeichnen und das Lesen des Touch. WAS gezeichnet
// wird, rechnet DisplayModel aus - und zwar auf dem Rechner pruefbar.
// Diese Datei laesst sich nicht testen; also soll moeglichst wenig
// darin stehen, worin man sich irren kann.
//
// KEIN VOLLBILDPUFFER
// 480 x 320 x 2 Byte = 307 kB. Das DevKitC V4 hat kein PSRAM und
// insgesamt 320 kB RAM. Gezeichnet wird deshalb in Streifen von 40
// Zeilen (38,4 kB), acht davon ergeben ein Bild. Der Puffer wird
// EINMAL beim Start belegt; schlaegt das fehl, zeichnet die Anzeige
// langsamer direkt auf das Panel, statt den Betrieb zu gefaehrden.
//
// WELCHES MODUL
// Seit Dezember 2026 bekannt: "4.0 TFT SPI 480X320 V1.1", rote
// Platine, 14-polige Stiftleiste, Touch XPT2046 (resistiv),
// Panelcontroller sehr wahrscheinlich ST7796S. Foto:
// docs/img/display_rueckseite.jpg, Anschluss: docs/Elektroschema.md
// Abschnitt 9.
//
// Der ILI9486 bleibt trotzdem unterstuetzt: Beim Start wird die
// Kennung gelesen. Viele guenstige Module lassen sich aber nicht
// auslesen (MISO nicht belegt oder einseitiger Pegelwandler) - dann
// gilt `release.controller` aus der Konfiguration, und die Annahme
// ist ST7796S.
// =====================================================================
#pragma once

#include <cstdint>
#include <string>

#include "DisplayLayout.h"
#include "DisplayModel.h"

namespace wk {

/// Welcher Anzeigebaustein erkannt oder eingestellt wurde.
enum class PanelKind : uint8_t {
  None = 0,   ///< nichts gefunden
  Ili9486,
  St7796s,
};

const char* toString(PanelKind k);

/// Was der Touch gemeldet hat.
///
/// Geblaettert wird durch Tippen auf den linken oder rechten Rand,
/// nicht durch Wischen. Ein echtes Wischen braucht die Bewegung
/// zwischen zwei Abfragen; bei 5 Hz und einem resistiven Touch ist
/// das zu grob, und ein nicht erkanntes Wischen fuehlt sich kaputt
/// an. Die Randflaechen sind ein Viertel der Breite - gross genug,
/// um sie ohne Hinsehen zu treffen.
struct TouchEvent {
  enum class Kind : uint8_t { None = 0, Confirm, Reject, PageNext, PagePrev };
  Kind kind = Kind::None;
};

class DisplayPanel {
 public:
  // Geometrie aus DisplayLayout.h - geteilt mit der Vorschau.
  static constexpr int kWidth = layout::kWidth;
  static constexpr int kHeight = layout::kHeight;
  static constexpr int kBandHeight = layout::kBandHeight;

  /// Startet Panel und Touch. `wanted` aus der Konfiguration
  /// ("auto", "ili9486", "st7796s"). `cal` sind acht Rohwerte aus
  /// einer frueheren Kalibrierung oder nullptr - dann gelten die
  /// Eckwerte des Treibers. Gibt false zurueck, wenn sich nichts
  /// gemeldet hat.
  bool begin(const std::string& wanted, const uint16_t* cal = nullptr);

  /// Fuehrt die Vierpunkt-Kalibrierung des Touch durch und legt die
  /// acht Rohwerte in `out` ab. **Blockiert**, bis alle vier Marken
  /// angetippt sind - deshalb darf das nur bei gesperrtem Motor
  /// aufgerufen werden; wer waehrend einer Fahrt kalibriert, nimmt
  /// der Anzeige das Lebenszeichen (App::displayStep).
  bool calibrateTouch(uint16_t out[8]);

  /// Ob eine gespeicherte oder frisch ermittelte Kalibrierung gilt.
  /// Gehoert ins Protokoll: Ein Touch, der daneben trifft, ist sonst
  /// nicht von einem defekten zu unterscheiden.
  bool touchCalibrated() const { return touch_calibrated_; }

  /// Ob das Panel antwortet. Ohne Panel keine Freigabe.
  bool present() const { return kind_ != PanelKind::None; }
  PanelKind kind() const { return kind_; }
  /// Ob die Kennung wirklich gelesen wurde oder ob der eingestellte
  /// Wert genommen werden musste. Gehoert ins Protokoll: Der
  /// Unterschied erklaert spaeter ein falsch herum stehendes Bild.
  bool kindWasRead() const { return kind_read_; }

  /// Zeichnet ein Bild. Nur geaenderte Zeilen, es sei denn `force`.
  void draw(const Screen& s, bool force = false);

  /// Fragt den Touch ab. Gibt hoechstens ein Ereignis je Aufruf.
  TouchEvent poll(const Screen& s, uint32_t t_ms);

  /// Helligkeit in Prozent. Faehrt beim ersten Mal ueber
  /// BACKLIGHT_FADE_MS hoch statt zu springen. Der Wert wird auf
  /// Limits::kBacklightMaxPct geklemmt - Begruendung dort.
  void setBacklight(float pct);

  /// Die zuletzt gestellte Helligkeit, nach dem Klemmen.
  float backlight() const { return backlight_pct_; }

 private:
  void drawStatus(const Screen& s);
  void drawValues(const Screen& s, bool force);
  void drawPrompt(const Screen& s);
  void clearPrompt();

  bool touch_calibrated_ = false;

  PanelKind kind_ = PanelKind::None;
  bool kind_read_ = false;
  bool have_sprite_ = false;

  // Was zuletzt gezeichnet wurde - damit nur Geaendertes neu muss.
  // Im Ruhezustand aendern sich zwei bis drei Zeilen je Bild, nicht
  // dreissig; das ist der Unterschied zwischen einem und acht
  // SPI-Streifen.
  std::string last_status_;
  std::string last_detail_;
  std::string last_values_[kLinesPerPage];
  int last_page_ = -1;
  bool last_prompt_ = false;
  bool last_blink_ = false;
  uint32_t last_prompt_seconds_ = 0xFFFFFFFF;
  float backlight_pct_ = -1.0f;

  // Touch: gedrueckt halten erzeugt kein zweites Ereignis. Sonst
  // bestaetigte ein Finger, der liegen bleibt, fuenfmal je Sekunde.
  bool down_ = false;
  int32_t down_x_ = 0;
  uint32_t down_ms_ = 0;
};

}  // namespace wk
