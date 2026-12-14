// SPDX-License-Identifier: MIT
// SPI panel and touch driver (ST7796S / ILI9486, XPT2046).
#include "DisplayPanel.h"

#if WK_WITH_DISPLAY

#define LGFX_USE_V1
#include <Arduino.h>
#include <LovyanGFX.hpp>

#include "Config.h"
#include "DisplayLayout.h"
#include "Pins.h"

namespace wk {

namespace {

// ---------------------------------------------------------------------
// Geraetebeschreibung fuer LovyanGFX
//
// Das Modul ist seit Dezember 2026 bekannt: rote Platine
// "4.0 TFT SPI 480X320 V1.1", 14-polige Stiftleiste, Touch-Controller
// XPT2046 (resistiv), Spannungsregler U1 (VCC 5 V), Transistor Q1
// fuer die Hintergrundbeleuchtung. Foto: docs/img/display_rueckseite.jpg.
//
// Zwei Panel-Varianten bleiben unterstuetzt: Der ILI9486 laeuft nur
// bis rund 27 MHz zuverlaessig, der ST7796S bis 40. Wir fahren beide
// mit 27 MHz - ueber 150 mm Flachbandkabel in einen Kastendeckel ist
// das ohnehin die vernuenftigere Zahl, und die Bildrate von 5 Hz
// braucht nicht mehr.
// ---------------------------------------------------------------------
constexpr int kSpiHz = 27000000;

// Der XPT2046 haengt am SELBEN Bus wie das Panel, aber mit eigenem CS
// und eigener Frequenz. 1 MHz, nicht 27: Das Datenblatt erlaubt 2,5 MHz,
// und der Wandler braucht nach dem Anlegen der Adresse eine
// Einschwingzeit. Wer ihn mit der Paneltaktrate faehrt, bekommt Zahlen
// zurueck - nur nicht die richtigen, und das sieht aus wie ein
// unkalibrierter Touch statt wie ein zu schneller Bus.
constexpr int kTouchSpiHz = 1000000;

class Lcd : public lgfx::LGFX_Device {
 public:
  /// `with_touch` ist beim Abtasten der Kennung false: Dort wird das
  /// Objekt nur angelegt, um 0xD3 zu lesen, und gleich wieder
  /// verworfen. Den Touch dabei zu initialisieren waere unnoetig.
  Lcd(PanelKind kind, bool with_touch) {
    {
      auto cfg = bus_.config();
      cfg.spi_host = VSPI_HOST;
      cfg.spi_mode = 0;
      cfg.freq_write = kSpiHz;
      cfg.freq_read = 16000000;
      cfg.spi_3wire = false;
      cfg.use_lock = true;
      // DMA: Der Transfer eines Streifens dauert rund 11 ms. Ohne DMA
      // wartet die Task diese Zeit aktiv ab - auf Kern 0, neben dem
      // Webserver.
      cfg.dma_channel = SPI_DMA_CH_AUTO;
      cfg.pin_sclk = pins::LCD_SCK;
      cfg.pin_mosi = pins::LCD_MOSI;
      cfg.pin_miso = pins::LCD_MISO;
      cfg.pin_dc = pins::LCD_DC;
      bus_.config(cfg);
    }
    if (kind == PanelKind::St7796s) {
      panel_ = &panel_st_;
    } else {
      panel_ = &panel_ili_;
    }
    panel_->setBus(&bus_);
    {
      auto cfg = panel_->config();
      cfg.pin_cs = pins::LCD_CS;
      cfg.pin_rst = pins::LCD_RST;
      cfg.pin_busy = -1;
      cfg.panel_width = 320;
      cfg.panel_height = 480;
      cfg.offset_rotation = 0;
      cfg.readable = true;
      cfg.invert = false;
      cfg.rgb_order = false;
      // Der Touch sitzt auf demselben SPI-Bus. Damit LovyanGFX vor
      // jedem Zugriff die Buseinstellungen wiederherstellt, muss das
      // hier stehen - sonst liest das Panel mit der Taktrate des
      // Touch oder umgekehrt.
      cfg.bus_shared = true;
      panel_->config(cfg);
    }
    setPanel(panel_);
    if (with_touch) {
      auto cfg = touch_.config();
      cfg.spi_host = VSPI_HOST;
      cfg.freq = kTouchSpiHz;
      cfg.pin_sclk = pins::LCD_SCK;
      cfg.pin_mosi = pins::LCD_MOSI;
      cfg.pin_miso = pins::LCD_MISO;
      cfg.pin_cs = pins::TOUCH_CS;
      // Der IRQ-Pin spart das staendige Abfragen ueber den Bus: Der
      // XPT2046 zieht ihn LOW, solange gedrueckt wird. Der Pull-up
      // sitzt extern auf der Adapterplatine (Pins.h) - GPIO39 hat
      // keinen internen.
      cfg.pin_int = pins::TOUCH_IRQ;
      cfg.bus_shared = true;
      cfg.offset_rotation = 0;
      // x_min/x_max/y_min/y_max bleiben auf den Werten des Treibers.
      // Sie sind eine brauchbare Naeherung fuer ein 4,0"-Modul; die
      // genauen Werte kommen aus der Kalibrierung und stehen dann in
      // der Konfiguration (release.touch_cal).
      touch_.config(cfg);
      panel_->setTouch(&touch_);
    }
  }

 private:
  lgfx::Bus_SPI bus_;
  lgfx::Panel_ILI9486 panel_ili_;
  lgfx::Panel_ST7796 panel_st_;
  lgfx::Touch_XPT2046 touch_;
  lgfx::Panel_Device* panel_ = nullptr;
};

Lcd* g_lcd = nullptr;
LGFX_Sprite* g_band = nullptr;

// Geometrie und Farben kommen aus DisplayLayout.h - dieselben Zahlen
// benutzt die Vorschau auf dem Rechner. Laegen sie zweimal da, waere
// die Vorschau nach der ersten Aenderung eine Vorschau auf etwas
// anderes.
using namespace wk::layout;

uint16_t colorOf(StatusColor c) {
  switch (c) {
    case StatusColor::Green: return kGood;
    case StatusColor::Yellow: return kWarn;
    case StatusColor::Red: return kBad;
    case StatusColor::Blue: return kInfo;
    case StatusColor::White: return kFg;
    case StatusColor::Off: return kBg;
  }
  return kFg;
}

}  // namespace

const char* toString(PanelKind k) {
  switch (k) {
    case PanelKind::None: return "none";
    case PanelKind::Ili9486: return "ili9486";
    case PanelKind::St7796s: return "st7796s";
  }
  return "?";
}

bool DisplayPanel::begin(const std::string& wanted, const uint16_t* cal) {
  // Von Hand eingestellt hat Vorrang. Wer den Wert eingetragen hat,
  // hatte einen Grund - vermutlich ein Modul, das sich nicht auslesen
  // laesst.
  PanelKind want = PanelKind::None;
  if (wanted == "ili9486") want = PanelKind::Ili9486;
  if (wanted == "st7796s") want = PanelKind::St7796s;

  if (want != PanelKind::None) {
    kind_ = want;
    kind_read_ = false;
  } else {
    // Erkennung: erst als ILI9486 aufsetzen, Kennung lesen, dann
    // entscheiden. Beide antworten auf 0xD3 (Read ID4) mit
    // unterschiedlichen Werten.
    Lcd probe(PanelKind::Ili9486, false);
    if (!probe.init()) {
      kind_ = PanelKind::None;
      return false;
    }
    // 0xD3 ist "Read ID4". Beide Bausteine antworten darauf, mit
    // verschiedenen Werten: ILI9486 mit 0x9486, ST7796S mit 0x7796.
    // Gelesen werden drei Bytes ab Index 1 - das erste ist ein
    // Fuellbyte, das der Baustein beim Lesen vorweg schickt.
    const uint32_t id = probe.panel()->readCommand(0xD3, 1, 3);
    // 0x000000 und 0xFFFFFF bedeuten: nicht lesbar (MISO nicht belegt
    // oder einseitiger Pegelwandler). Dann bleibt nur die Annahme.
    if ((id & 0xFFFF) == 0x7796) {
      kind_ = PanelKind::St7796s;
      kind_read_ = true;
    } else if ((id & 0xFFFF) == 0x9486) {
      kind_ = PanelKind::Ili9486;
      kind_read_ = true;
    } else {
      // Nicht lesbar. Dann gilt die Annahme - und die hat sich mit
      // dem Foto des Moduls geaendert: Das verbaute
      // "4.0 TFT SPI 480X320 V1.1" traegt mit grosser
      // Wahrscheinlichkeit einen ST7796S. Bis Dezember 2026 stand
      // hier ILI9486, weil das Modul unbekannt war.
      //
      // Wer ein anderes Modul einbaut und ein verschobenes oder
      // falsch herum stehendes Bild bekommt, traegt
      // release.controller von Hand ein; dass geraten wurde, steht
      // im Ereignisprotokoll.
      kind_ = PanelKind::St7796s;
      kind_read_ = false;
    }
  }

  g_lcd = new Lcd(kind_, true);
  if (g_lcd == nullptr || !g_lcd->init()) {
    kind_ = PanelKind::None;
    return false;
  }
  g_lcd->setRotation(1);           // quer, 480 x 320
  g_lcd->fillScreen(kBg);

  // Streifenpuffer EINMAL belegen. Schlaegt es fehl, wird direkt
  // gezeichnet - langsamer, aber der Betrieb haengt nicht daran.
  g_band = new LGFX_Sprite(g_lcd);
  if (g_band != nullptr) {
    g_band->setColorDepth(16);
    have_sprite_ = (g_band->createSprite(kWidth, kBandHeight) != nullptr);
    if (!have_sprite_) {
      delete g_band;
      g_band = nullptr;
    }
  }

  // Hintergrundbeleuchtung: Zeitgeber aus Pins.h, NICHT der des
  // Reglersignals.
  ledcSetup(pins::LEDC_CH_BACKLIGHT, pins::LEDC_FREQ_BACKLIGHT_HZ,
            pins::LEDC_BITS_BACKLIGHT);
  ledcAttachPin(pins::LCD_BL, pins::LEDC_CH_BACKLIGHT);
  ledcWrite(pins::LEDC_CH_BACKLIGHT, 0);

  // Es gibt keine RGB-LED (Pins.h). Die Zustandsfarbe traegt die
  // Statuszeile der Anzeige.

  // CS und IRQ des Touch gehoeren LovyanGFX - es schaltet CS selbst
  // und liest IRQ. Hier wird nichts mehr von Hand gesetzt; ein
  // digitalWrite(TOUCH_CS, HIGH) nach dem Initialisieren des Treibers
  // waere ein zweiter Besitzer derselben Leitung.
  //
  // Kalibrierung, falls eine gespeichert ist. Ohne sie gelten die
  // Eckwerte des Treibers - brauchbar zum Bedienen der grossen
  // Schaltflaechen, aber nicht genau.
  if (cal != nullptr) {
    uint16_t params[8];
    for (int i = 0; i < 8; ++i) params[i] = cal[i];
    g_lcd->setTouchCalibrate(params);
    touch_calibrated_ = true;
  }
  return true;
}

bool DisplayPanel::calibrateTouch(uint16_t out[8]) {
  if (!present() || g_lcd == nullptr) return false;
  g_lcd->fillScreen(kBg);
  g_lcd->setTextColor(kFg, kBg);
  g_lcd->setTextSize(2);
  g_lcd->setTextDatum(lgfx::textdatum::middle_center);
  g_lcd->drawString("Touch kalibrieren", kWidth / 2, kHeight / 2 - 20);
  g_lcd->drawString("Die vier Marken antippen", kWidth / 2, kHeight / 2 + 10);
  g_lcd->setTextDatum(lgfx::textdatum::top_left);
  delay(1500);
  g_lcd->calibrateTouch(out, kFg, kBg, 14);
  touch_calibrated_ = true;
  // Das Bild ist jetzt zerstoert; der naechste draw() muss alles neu
  // zeichnen.
  last_status_.clear();
  last_detail_.clear();
  last_page_ = -1;
  last_prompt_ = false;
  return true;
}

void DisplayPanel::setBacklight(float pct) {
  if (!present()) return;
  if (pct < 0.0f) pct = 0.0f;
  // Obergrenze, nicht 100 %. Der DC/DC-Wandler ist mit 1 A bemessen
  // und wird vorerst nicht getauscht; die Beleuchtung ist der groesste
  // einzelne Verbraucher am 5-V-Zweig. Begruendung und Rechnung:
  // Config.h bei kBacklightMaxPct und docs/Display-Konzept.md 2.5.
  //
  // Geklemmt wird hier UND in Config::validate(). Hier, weil dies die
  // Stelle ist, an der der Strom tatsaechlich fliesst - ein Wert, der
  // auf einem anderen Weg hereinkommt (Testaufbau, spaeterer
  // Aufrufer), kommt an dieser Grenze trotzdem nicht vorbei.
  if (pct > Limits::kBacklightMaxPct) pct = Limits::kBacklightMaxPct;
  const uint32_t max_duty = (1u << pins::LEDC_BITS_BACKLIGHT) - 1u;
  const uint32_t target = static_cast<uint32_t>(max_duty * pct / 100.0f);

  if (backlight_pct_ < 0.0f) {
    // Erstes Mal: hochfahren statt springen. Begruendung in Pins.h -
    // ein Sprung von 0 auf 150 mA im Moment des WLAN-Verbindens ist
    // genau der Lastwechsel, den man nicht will.
    const int steps = 20;
    for (int i = 1; i <= steps; ++i) {
      ledcWrite(pins::LEDC_CH_BACKLIGHT, target * i / steps);
      delay(pins::BACKLIGHT_FADE_MS / steps);
    }
  } else {
    ledcWrite(pins::LEDC_CH_BACKLIGHT, target);
  }
  backlight_pct_ = pct;
}

void DisplayPanel::drawStatus(const Screen& s) {
  if (s.status == last_status_ && s.detail == last_detail_) return;
  last_status_ = s.status;
  last_detail_ = s.detail;

  const uint16_t bg = s.is_fault ? kBad : kBg;
  g_lcd->fillRect(0, 0, kWidth, kStatusH, bg);
  g_lcd->setTextColor(s.is_fault ? kFg : colorOf(s.color), bg);
  g_lcd->setTextSize(3);
  g_lcd->setCursor(8, 4);
  g_lcd->print(s.status.c_str());
  if (!s.detail.empty()) {
    g_lcd->setTextSize(1);
    g_lcd->setTextColor(s.is_fault ? kFg : kMuted, bg);
    g_lcd->setCursor(8, 32);
    g_lcd->print(s.detail.c_str());
  }
  g_lcd->drawFastHLine(0, kStatusH, kWidth, kMuted);
}

void DisplayPanel::drawValues(const Screen& s, bool force) {
  if (s.page != last_page_) {
    force = true;
    last_page_ = s.page;
    for (std::string& v : last_values_) v.clear();
  }
  for (int i = 0; i < kLinesPerPage; ++i) {
    const bool have = i < static_cast<int>(s.values.size());
    const std::string text =
        have ? (s.values[i].label + "\x1F" + s.values[i].value + "\x1F" +
                s.values[i].unit)
             : std::string();
    if (!force && text == last_values_[i]) continue;
    last_values_[i] = text;

    const int y = kValuesTop + i * kLineH;
    g_lcd->fillRect(0, y, kWidth, kLineH, kBg);
    if (!have) continue;
    const ValueLine& v = s.values[i];

    g_lcd->setTextSize(2);
    g_lcd->setTextColor(kMuted, kBg);
    g_lcd->setCursor(8, y + 5);
    g_lcd->print(v.label.c_str());

    // Werte rechtsbuendig: So stehen die Ziffern untereinander, und
    // eine Zahl, die um eine Stelle waechst, verschiebt nicht die
    // ganze Zeile.
    const bool none = !v.measured;
    g_lcd->setTextColor(none ? kMuted : kFg, kBg);
    g_lcd->setTextDatum(lgfx::textdatum::top_right);
    g_lcd->drawString(v.value.c_str(), 380, y + 5);
    g_lcd->setTextDatum(lgfx::textdatum::top_left);
    if (!v.unit.empty()) {
      g_lcd->setTextSize(1);
      g_lcd->setTextColor(kMuted, kBg);
      g_lcd->setCursor(390, y + 12);
      g_lcd->print(v.unit.c_str());
    }
  }

  // Seitenpunkte unten
  if (s.pages > 1) {
    const int y = kHeight - 12;
    g_lcd->fillRect(0, y - 4, kWidth, 12, kBg);
    const int x0 = kWidth / 2 - (s.pages * 14) / 2;
    for (int p = 0; p < s.pages; ++p) {
      g_lcd->fillCircle(x0 + p * 14, y, 4, (p == s.page) ? kFg : kMuted);
    }
  }
}

void DisplayPanel::drawPrompt(const Screen& s) {
  // Blinken heisst: Rahmen und Titel wechseln die Farbe, nicht das
  // ganze Feld. Ein ganzes Feld, das zehnmal je Sekunde erscheint und
  // verschwindet, liest sich nicht.
  const bool changed = (!last_prompt_ || s.blink_on != last_blink_ ||
                        s.prompt_seconds != last_prompt_seconds_);
  if (!changed) return;
  const bool full = !last_prompt_;
  last_prompt_ = true;
  last_blink_ = s.blink_on;
  last_prompt_seconds_ = s.prompt_seconds;

  const uint16_t accent = s.blink_on ? (s.prompt_reconfirm ? kWarn : kInfo)
                                     : kMuted;
  if (full) {
    g_lcd->fillRect(kDlgX, kDlgY, kDlgW, kDlgH, kBg);
    // Schaltflaechen nur einmal zeichnen - sie blinken nicht.
    g_lcd->fillRect(kBtnOkX, kBtnY, kBtnOkW, kBtnH, kGood);
    g_lcd->fillRect(kBtnNoX, kBtnY, kBtnNoW, kBtnH, kBad);
    g_lcd->setTextSize(2);
    g_lcd->setTextColor(kBg, kGood);
    g_lcd->setTextDatum(lgfx::textdatum::middle_center);
    g_lcd->drawString("Bestaetigen", kBtnOkX + kBtnOkW / 2, kBtnY + kBtnH / 2);
    g_lcd->setTextColor(kFg, kBad);
    g_lcd->drawString("Ablehnen", kBtnNoX + kBtnNoW / 2, kBtnY + kBtnH / 2);
    g_lcd->setTextDatum(lgfx::textdatum::top_left);
  }
  for (int i = 0; i < 3; ++i) {
    g_lcd->drawRect(kDlgX + i, kDlgY + i, kDlgW - 2 * i, kDlgH - 2 * i, accent);
  }
  // Textbereich bis kurz vor die Schaltflaechen loeschen. Die Hoehe
  // folgt dem Layout und ist nicht mehr von Hand eingetragen - sonst
  // bleibt beim naechsten Umbau eine halbe Zeile stehen.
  g_lcd->fillRect(kDlgX + 4, kDlgY + 8, kDlgW - 8, kBtnY - kDlgY - 12, kBg);
  g_lcd->setTextSize(2);
  g_lcd->setTextColor(accent, kBg);
  g_lcd->setCursor(kDlgX + kDlgPadX, kDlgY + kDlgTitleY);
  g_lcd->print(s.prompt_title.c_str());
  if (!s.prompt_who.empty()) {
    // Eigene Zeile. In einer Zeile mit dem Titel ragte der Name ueber
    // den Rand des Dialogfelds hinaus.
    g_lcd->setTextColor(kFg, kBg);
    g_lcd->setCursor(kDlgX + kDlgPadX, kDlgY + kDlgWhoY);
    g_lcd->print(s.prompt_who.c_str());
  }
  // Berstgefahr in Warnfarbe, nicht in der Akzentfarbe des Felds -
  // sonst geht sie in der Umrandung unter.
  g_lcd->setTextColor(kBad, kBg);
  g_lcd->setCursor(kDlgX + kDlgPadX, kDlgY + kDlgHazard1Y);
  g_lcd->print(s.prompt_hazard1.c_str());
  g_lcd->setCursor(kDlgX + kDlgPadX, kDlgY + kDlgHazard2Y);
  g_lcd->print(s.prompt_hazard2.c_str());
  g_lcd->setTextSize(3);
  g_lcd->setTextColor(kFg, kBg);
  g_lcd->setCursor(kDlgX + kDlgPadX, kDlgY + kDlgDetailY);
  g_lcd->print(s.prompt_detail.c_str());
}

void DisplayPanel::clearPrompt() {
  if (!last_prompt_) return;
  last_prompt_ = false;
  last_prompt_seconds_ = 0xFFFFFFFF;
  g_lcd->fillRect(kDlgX, kDlgY, kDlgW, kDlgH, kBg);
  // Was darunter lag, muss neu.
  last_page_ = -1;
}

void DisplayPanel::draw(const Screen& s, bool force) {
  if (!present() || g_lcd == nullptr) return;
  if (force) {
    g_lcd->fillScreen(kBg);
    last_status_.clear();
    last_detail_.clear();
    last_page_ = -1;
    last_prompt_ = false;
  }
  drawStatus(s);
  if (s.prompt) {
    drawPrompt(s);
  } else {
    clearPrompt();
    drawValues(s, force);
  }
}

TouchEvent DisplayPanel::poll(const Screen& s, uint32_t t_ms) {
  TouchEvent ev;
  if (!present() || g_lcd == nullptr) return ev;

  int32_t x = 0, y = 0;
  if (!g_lcd->getTouch(&x, &y)) {
    down_ = false;
    return ev;
  }
  if (down_) return ev;      // halten erzeugt kein zweites Ereignis
  down_ = true;
  down_x_ = x;
  down_ms_ = t_ms;

  if (s.prompt) {
    // Waehrend der Nachfrage zaehlt nur, was im Dialogfeld liegt. Ein
    // Druck daneben darf nichts bestaetigen - auch nicht aus Versehen
    // beim Abwischen.
    if (inBox(x, y, kBtnOkX, kBtnY, kBtnOkW, kBtnH)) {
      ev.kind = TouchEvent::Kind::Confirm;
    } else if (inBox(x, y, kBtnNoX, kBtnY, kBtnNoW, kBtnH)) {
      ev.kind = TouchEvent::Kind::Reject;
    }
    return ev;
  }

  // Kein Dialogfeld: Tippen auf den linken oder rechten Rand blaettert.
  // In der Mitte passiert nichts - dort stehen die Werte, und wer sie
  // mit dem Finger nachfaehrt, soll nicht die Seite wechseln.
  if (x < kWidth / 4) {
    ev.kind = TouchEvent::Kind::PagePrev;
  } else if (x > kWidth * 3 / 4) {
    ev.kind = TouchEvent::Kind::PageNext;
  }
  return ev;
}

}  // namespace wk

#endif  // WK_WITH_DISPLAY
