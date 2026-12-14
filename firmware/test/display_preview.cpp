// SPDX-License-Identifier: MIT
// Renders the panel to PNG files on a PC, so layout is testable without hardware.
// =====================================================================
// Vorschau der Anzeige - als PNG, auf dem Rechner
//
// Was sie leistet: Sie zeigt, was auf der Anzeige am Steuerkasten
// stuende, ohne dass eine angeschlossen sein muss. Damit laesst sich
// ohne Hardware beurteilen, ob eine Zeile zu lang ist, ob ein Strich
// an der richtigen Stelle steht und ob das Dialogfeld die Werte
// verdeckt.
//
// Was sie NICHT leistet: Sie ist kein Abbild der Schriften von
// LovyanGFX. Die Zeichen kommen aus einer eingebauten 5x7-Schrift und
// sehen anders aus. Geometrie, Farben und Inhalt stimmen dagegen
// genau - sie kommen aus denselben Dateien wie im Geraet
// (DisplayLayout.h, DisplayModel).
//
// Aufruf:
//   bash test/display_preview.sh [Zielverzeichnis]
// =====================================================================
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#include "Config.h"
#include "DisplayLayout.h"
#include "DisplayModel.h"

using namespace wk;
using namespace wk::layout;

namespace {

// ---------------------------------------------------------------------
// Ein sehr kleines Bild
// ---------------------------------------------------------------------
struct Image {
  int w, h;
  std::vector<uint8_t> px;   // RGB, 3 Byte je Punkt

  Image(int width, int height) : w(width), h(height), px(width * height * 3, 0) {}

  void set(int x, int y, uint16_t c) {
    if (x < 0 || y < 0 || x >= w || y >= h) return;
    uint8_t* p = &px[(static_cast<std::size_t>(y) * w + x) * 3];
    p[0] = red8(c);
    p[1] = green8(c);
    p[2] = blue8(c);
  }

  void rect(int x, int y, int rw, int rh, uint16_t c) {
    for (int j = 0; j < rh; ++j) {
      for (int i = 0; i < rw; ++i) set(x + i, y + j, c);
    }
  }

  void frame(int x, int y, int rw, int rh, uint16_t c) {
    for (int i = 0; i < rw; ++i) { set(x + i, y, c); set(x + i, y + rh - 1, c); }
    for (int j = 0; j < rh; ++j) { set(x, y + j, c); set(x + rw - 1, y + j, c); }
  }

  void hline(int x, int y, int len, uint16_t c) {
    for (int i = 0; i < len; ++i) set(x + i, y, c);
  }
};

// ---------------------------------------------------------------------
// 5x7-Schrift, nur was gebraucht wird
//
// Jedes Zeichen sind fuenf Spalten zu sieben Bit. Reicht fuer eine
// Vorschau; die Schriften von LovyanGFX sind im Geraet andere.
// ---------------------------------------------------------------------
struct Glyph { char c; uint8_t col[5]; };

const Glyph kFont[] = {
  {' ', {0x00,0x00,0x00,0x00,0x00}},
  {'!', {0x00,0x00,0x5F,0x00,0x00}},
  {'(', {0x00,0x1C,0x22,0x41,0x00}},
  {')', {0x00,0x41,0x22,0x1C,0x00}},
  {'-', {0x08,0x08,0x08,0x08,0x08}},
  {'.', {0x00,0x60,0x60,0x00,0x00}},
  {'/', {0x20,0x10,0x08,0x04,0x02}},
  {'0', {0x3E,0x51,0x49,0x45,0x3E}},
  {'1', {0x00,0x42,0x7F,0x40,0x00}},
  {'2', {0x42,0x61,0x51,0x49,0x46}},
  {'3', {0x21,0x41,0x45,0x4B,0x31}},
  {'4', {0x18,0x14,0x12,0x7F,0x10}},
  {'5', {0x27,0x45,0x45,0x45,0x39}},
  {'6', {0x3C,0x4A,0x49,0x49,0x30}},
  {'7', {0x01,0x71,0x09,0x05,0x03}},
  {'8', {0x36,0x49,0x49,0x49,0x36}},
  {'9', {0x06,0x49,0x49,0x29,0x1E}},
  {':', {0x00,0x36,0x36,0x00,0x00}},
  {'A', {0x7E,0x11,0x11,0x11,0x7E}},
  {'B', {0x7F,0x49,0x49,0x49,0x36}},
  {'C', {0x3E,0x41,0x41,0x41,0x22}},
  {'D', {0x7F,0x41,0x41,0x22,0x1C}},
  {'E', {0x7F,0x49,0x49,0x49,0x41}},
  {'F', {0x7F,0x09,0x09,0x09,0x01}},
  {'G', {0x3E,0x41,0x49,0x49,0x7A}},
  {'H', {0x7F,0x08,0x08,0x08,0x7F}},
  {'I', {0x00,0x41,0x7F,0x41,0x00}},
  {'J', {0x20,0x40,0x41,0x3F,0x01}},
  {'K', {0x7F,0x08,0x14,0x22,0x41}},
  {'L', {0x7F,0x40,0x40,0x40,0x40}},
  {'M', {0x7F,0x02,0x0C,0x02,0x7F}},
  {'N', {0x7F,0x04,0x08,0x10,0x7F}},
  {'O', {0x3E,0x41,0x41,0x41,0x3E}},
  {'P', {0x7F,0x09,0x09,0x09,0x06}},
  {'Q', {0x3E,0x41,0x51,0x21,0x5E}},
  {'R', {0x7F,0x09,0x19,0x29,0x46}},
  {'S', {0x46,0x49,0x49,0x49,0x31}},
  {'T', {0x01,0x01,0x7F,0x01,0x01}},
  {'U', {0x3F,0x40,0x40,0x40,0x3F}},
  {'V', {0x1F,0x20,0x40,0x20,0x1F}},
  {'W', {0x7F,0x20,0x18,0x20,0x7F}},
  {'X', {0x63,0x14,0x08,0x14,0x63}},
  {'Y', {0x03,0x04,0x78,0x04,0x03}},
  {'Z', {0x61,0x51,0x49,0x45,0x43}},
  {'a', {0x20,0x54,0x54,0x54,0x78}},
  {'b', {0x7F,0x48,0x44,0x44,0x38}},
  {'c', {0x38,0x44,0x44,0x44,0x20}},
  {'d', {0x38,0x44,0x44,0x48,0x7F}},
  {'e', {0x38,0x54,0x54,0x54,0x18}},
  {'f', {0x08,0x7E,0x09,0x01,0x02}},
  {'g', {0x0C,0x52,0x52,0x52,0x3E}},
  {'h', {0x7F,0x08,0x04,0x04,0x78}},
  {'i', {0x00,0x44,0x7D,0x40,0x00}},
  {'j', {0x20,0x40,0x44,0x3D,0x00}},
  {'k', {0x7F,0x10,0x28,0x44,0x00}},
  {'l', {0x00,0x41,0x7F,0x40,0x00}},
  {'m', {0x7C,0x04,0x18,0x04,0x78}},
  {'n', {0x7C,0x08,0x04,0x04,0x78}},
  {'o', {0x38,0x44,0x44,0x44,0x38}},
  {'p', {0x7C,0x14,0x14,0x14,0x08}},
  {'q', {0x08,0x14,0x14,0x18,0x7C}},
  {'r', {0x7C,0x08,0x04,0x04,0x08}},
  {'s', {0x48,0x54,0x54,0x54,0x20}},
  {'t', {0x04,0x3F,0x44,0x40,0x20}},
  {'u', {0x3C,0x40,0x40,0x20,0x7C}},
  {'v', {0x1C,0x20,0x40,0x20,0x1C}},
  {'w', {0x3C,0x40,0x30,0x40,0x3C}},
  {'x', {0x44,0x28,0x10,0x28,0x44}},
  {'y', {0x0C,0x50,0x50,0x50,0x3C}},
  {'z', {0x44,0x64,0x54,0x4C,0x44}},
  {'%', {0x23,0x13,0x08,0x64,0x62}},
  {'=', {0x14,0x14,0x14,0x14,0x14}},
  {'?', {0x02,0x01,0x51,0x09,0x06}},
  {',', {0x00,0x50,0x30,0x00,0x00}},
  {';', {0x00,0x56,0x36,0x00,0x00}},
  {'+', {0x08,0x08,0x3E,0x08,0x08}},
  {'<', {0x08,0x14,0x22,0x41,0x00}},
  {'>', {0x00,0x41,0x22,0x14,0x08}},
  {'\'', {0x00,0x07,0x00,0x00,0x00}},
  {'"', {0x07,0x00,0x07,0x00,0x00}},
  {'*', {0x14,0x08,0x3E,0x08,0x14}},
  {'[', {0x00,0x7F,0x41,0x41,0x00}},
  {']', {0x00,0x41,0x41,0x7F,0x00}},
  {'_', {0x40,0x40,0x40,0x40,0x40}},
};

const uint8_t* glyphFor(char c) {
  for (const Glyph& g : kFont) {
    if (g.c == c) return g.col;
  }
  return nullptr;
}

/// Zeichnet Text. `size` skaliert die 5x7-Zelle. Gibt die Breite
/// zurueck, damit sich rechtsbuendig setzen laesst.
int textWidth(const std::string& t, int size) {
  // UTF-8: Was nicht in der Schrift ist, wird zu einem Kaestchen von
  // einer Zellenbreite - vor allem der Gedankenstrich und das
  // Gradzeichen. Fuer die Breite zaehlen wir Zeichen, nicht Bytes.
  int n = 0;
  for (std::size_t i = 0; i < t.size(); ++i) {
    if ((static_cast<unsigned char>(t[i]) & 0xC0) == 0x80) continue;
    ++n;
  }
  return n * 6 * size;
}

void drawText(Image& img, int x, int y, const std::string& t, int size,
              uint16_t c) {
  int cx = x;
  for (std::size_t i = 0; i < t.size();) {
    const unsigned char ch = static_cast<unsigned char>(t[i]);
    if (ch < 0x80) {
      const uint8_t* g = glyphFor(static_cast<char>(ch));
      if (g != nullptr) {
        for (int col = 0; col < 5; ++col) {
          for (int row = 0; row < 7; ++row) {
            if ((g[col] >> row) & 1) {
              img.rect(cx + col * size, y + row * size, size, size, c);
            }
          }
        }
      } else {
        // Fehlendes Zeichen als Kaestchen, nicht als Luecke.
        //
        // Vorher wurde hier gar nichts gezeichnet. Das kostete beinahe
        // den Berstgefahr-Hinweis: "Blech, Gehaeuse, Gitter?" erschien
        // in der Vorschau als "Blech  Gehaeuse  Gitter?", weil die
        // Schrift kein Komma hatte - und es sah aus, als sei das so
        // gewollt.
        //
        // Eine Vorschau, die stillschweigend etwas weglaesst, ist
        // schlimmer als keine: Sie sieht nach Pruefung aus. Das
        // Kaestchen ist haesslich und genau deshalb richtig.
        for (int col = 0; col < 5; ++col) {
          for (int row = 0; row < 7; ++row) {
            const bool edge = col == 0 || col == 4 || row == 0 || row == 6;
            if (edge) img.rect(cx + col * size, y + row * size, size, size, c);
          }
        }
      }
      ++i;
    } else {
      // Mehrbytezeichen: als waagerechter Strich zeichnen. Genau das
      // ist der haeufigste Fall - der Gedankenstrich fuer "nicht
      // gemessen".
      img.rect(cx, y + 3 * size, 5 * size, size, c);
      ++i;
      while (i < t.size() &&
             (static_cast<unsigned char>(t[i]) & 0xC0) == 0x80) {
        ++i;
      }
    }
    cx += 6 * size;
  }
}

// ---------------------------------------------------------------------
// PNG ohne Bibliothek
//
// Deflate kann Bloecke auch unkomprimiert ("stored") ablegen. Damit
// laesst sich ein gueltiges PNG ohne zlib schreiben - es wird groesser
// als noetig, aber das ist bei einer Vorschau gleichgueltig.
// ---------------------------------------------------------------------
uint32_t crcTable(uint32_t i) {
  uint32_t c = i;
  for (int k = 0; k < 8; ++k) c = (c & 1) ? (0xEDB88320u ^ (c >> 1)) : (c >> 1);
  return c;
}

uint32_t crc32(const uint8_t* d, std::size_t n, uint32_t seed = 0xFFFFFFFFu) {
  uint32_t c = seed;
  for (std::size_t i = 0; i < n; ++i) {
    c = crcTable((c ^ d[i]) & 0xFF) ^ (c >> 8);
  }
  return c;
}

void put32(std::vector<uint8_t>& v, uint32_t x) {
  v.push_back((x >> 24) & 0xFF);
  v.push_back((x >> 16) & 0xFF);
  v.push_back((x >> 8) & 0xFF);
  v.push_back(x & 0xFF);
}

void chunk(std::vector<uint8_t>& out, const char* type,
           const std::vector<uint8_t>& data) {
  put32(out, static_cast<uint32_t>(data.size()));
  std::vector<uint8_t> body(type, type + 4);
  body.insert(body.end(), data.begin(), data.end());
  out.insert(out.end(), body.begin(), body.end());
  put32(out, crc32(body.data(), body.size()) ^ 0xFFFFFFFFu);
}

bool writePng(const std::string& path, const Image& img) {
  std::vector<uint8_t> raw;
  raw.reserve(static_cast<std::size_t>(img.h) * (img.w * 3 + 1));
  for (int y = 0; y < img.h; ++y) {
    raw.push_back(0);   // Filter "none"
    const uint8_t* row = &img.px[static_cast<std::size_t>(y) * img.w * 3];
    raw.insert(raw.end(), row, row + img.w * 3);
  }

  // zlib-Rahmen mit lauter "stored"-Bloecken
  std::vector<uint8_t> z;
  z.push_back(0x78);
  z.push_back(0x01);
  std::size_t off = 0;
  while (off < raw.size()) {
    const std::size_t n = std::min<std::size_t>(65535, raw.size() - off);
    const bool last = (off + n >= raw.size());
    z.push_back(last ? 1 : 0);
    z.push_back(n & 0xFF);
    z.push_back((n >> 8) & 0xFF);
    z.push_back(~n & 0xFF);
    z.push_back((~n >> 8) & 0xFF);
    z.insert(z.end(), raw.begin() + off, raw.begin() + off + n);
    off += n;
  }
  // Adler-32 ueber die unkomprimierten Daten
  uint32_t a = 1, b = 0;
  for (uint8_t c : raw) {
    a = (a + c) % 65521;
    b = (b + a) % 65521;
  }
  put32(z, (b << 16) | a);

  std::vector<uint8_t> png = {0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A};
  std::vector<uint8_t> ihdr;
  put32(ihdr, static_cast<uint32_t>(img.w));
  put32(ihdr, static_cast<uint32_t>(img.h));
  ihdr.push_back(8);    // 8 Bit je Kanal
  ihdr.push_back(2);    // Farbe, kein Alpha
  ihdr.push_back(0);
  ihdr.push_back(0);
  ihdr.push_back(0);
  chunk(png, "IHDR", ihdr);
  chunk(png, "IDAT", z);
  chunk(png, "IEND", {});

  std::FILE* f = std::fopen(path.c_str(), "wb");
  if (f == nullptr) return false;
  const bool ok = std::fwrite(png.data(), 1, png.size(), f) == png.size();
  std::fclose(f);
  return ok;
}

// ---------------------------------------------------------------------
// Ein Bild aus einem Screen
//
// Geometrie und Farben kommen aus DisplayLayout.h - denselben Zahlen,
// mit denen der Treiber im Geraet zeichnet.
// ---------------------------------------------------------------------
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

Image render(const Screen& s) {
  Image img(kWidth, kHeight);
  img.rect(0, 0, kWidth, kHeight, kBg);

  // Statuszeile
  const uint16_t sbg = s.is_fault ? kBad : kBg;
  img.rect(0, 0, kWidth, kStatusH, sbg);
  drawText(img, kMargin, 4, s.status, 3, s.is_fault ? kFg : colorOf(s.color));
  if (!s.detail.empty()) {
    drawText(img, kMargin, 32, s.detail, 1, s.is_fault ? kFg : kMuted);
  }
  img.hline(0, kStatusH, kWidth, kMuted);

  if (s.prompt) {
    const uint16_t accent =
        s.blink_on ? (s.prompt_reconfirm ? kWarn : kInfo) : kMuted;
    img.rect(kDlgX, kDlgY, kDlgW, kDlgH, kBg);
    for (int i = 0; i < 3; ++i) {
      img.frame(kDlgX + i, kDlgY + i, kDlgW - 2 * i, kDlgH - 2 * i, accent);
    }
    drawText(img, kDlgX + kDlgPadX, kDlgY + kDlgTitleY, s.prompt_title, 2,
             accent);
    if (!s.prompt_who.empty()) {
      drawText(img, kDlgX + kDlgPadX, kDlgY + kDlgWhoY, s.prompt_who, 2, kFg);
    }
    // Berstgefahr in Warnfarbe, nicht in der Akzentfarbe des Felds -
    // sonst geht sie in der Umrandung unter.
    drawText(img, kDlgX + kDlgPadX, kDlgY + kDlgHazard1Y, s.prompt_hazard1, 2,
             kBad);
    drawText(img, kDlgX + kDlgPadX, kDlgY + kDlgHazard2Y, s.prompt_hazard2, 2,
             kBad);
    drawText(img, kDlgX + kDlgPadX, kDlgY + kDlgDetailY, s.prompt_detail, 3,
             kFg);
    img.rect(kBtnOkX, kBtnY, kBtnOkW, kBtnH, kGood);
    img.rect(kBtnNoX, kBtnY, kBtnNoW, kBtnH, kBad);
    drawText(img, kBtnOkX + (kBtnOkW - textWidth("Bestaetigen", 2)) / 2,
             kBtnY + kBtnH / 2 - 7, "Bestaetigen", 2, kBg);
    drawText(img, kBtnNoX + (kBtnNoW - textWidth("Ablehnen", 2)) / 2,
             kBtnY + kBtnH / 2 - 7, "Ablehnen", 2, kFg);
    return img;
  }

  // Werteliste
  for (std::size_t i = 0; i < s.values.size(); ++i) {
    const ValueLine& v = s.values[i];
    const int y = kValuesTop + static_cast<int>(i) * kLineH;
    drawText(img, kMargin, y + 5, v.label, 2, kMuted);
    const int w = textWidth(v.value, 2);
    drawText(img, kValueRight - w, y + 5, v.value, 2,
             v.measured ? kFg : kMuted);
    if (!v.unit.empty()) drawText(img, kUnitLeft, y + 12, v.unit, 1, kMuted);
  }

  // Seitenpunkte
  if (s.pages > 1) {
    const int y = kHeight - 12;
    const int x0 = kWidth / 2 - (s.pages * 14) / 2;
    for (int p = 0; p < s.pages; ++p) {
      img.rect(x0 + p * 14 - 3, y - 3, 7, 7, (p == s.page) ? kFg : kMuted);
    }
  }
  return img;
}

int saved = 0;

void save(const std::string& dir, const std::string& name, const Screen& s) {
  const std::string path = dir + "/" + name + ".png";
  if (writePng(path, render(s))) {
    std::printf("  %s\n", path.c_str());
    ++saved;
  } else {
    std::printf("  FEHLER beim Schreiben: %s\n", path.c_str());
  }
}

}  // namespace

int main(int argc, char** argv) {
  const std::string dir = (argc > 1) ? argv[1] : ".";
  std::printf("Vorschau der Anzeige nach %s:\n", dir.c_str());

  // --- Stufe 1, nichts los ------------------------------------------
  {
    Config cfg;
    cfg.features = Features::none();
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Locked;
    in.release = ReleaseState::NoJob;
    in.uptime_s = 1847;
    in.boot_cause = "Einschalten";
    in.wifi_connected = true;
    in.wifi_ip = "192.168.1.50";
    in.wifi_clients = 1;
    save(dir, "01_kein_auftrag_stufe1", m.build(in, 0));
    m.setPage(1);
    save(dir, "02_kein_auftrag_seite2", m.build(in, 0));
    m.setPage(2);
    save(dir, "03_kein_auftrag_seite3", m.build(in, 0));
  }

  // --- Anforderung ---------------------------------------------------
  {
    Config cfg;
    cfg.features = Features::none();
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Locked;
    in.release = ReleaseState::Requested;
    in.prompt.active = true;
    in.prompt.who = "Geraet 192.168.1.42";
    in.prompt.remaining_ms = 47000;
    save(dir, "04_anforderung", m.build(in, 0));
    save(dir, "05_anforderung_blink_aus", m.build(in, 600));
  }

  // --- Lauf, Stufe 1 --------------------------------------------------
  {
    Config cfg;
    cfg.features = Features::none();
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Running;
    in.ctrl.throttle_pct = 48.5f;
    in.ctrl.throttle_limit_pct = 71.6f;
    in.release = ReleaseState::GrantedRunning;
    in.release_remaining_s = 183;
    in.run_seconds = 437;
    in.uptime_s = 2284;
    in.wifi_connected = true;
    in.wifi_ip = "192.168.1.50";
    in.wifi_clients = 2;
    in.boot_cause = "Einschalten";
    save(dir, "06_laeuft_stufe1", m.build(in, 0));
  }

  // --- Lauf, Stufe 2 mit allen Messwerten ------------------------------
  {
    Config cfg;
    cfg.features = Features::all();
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Running;
    in.ctrl.throttle_pct = 62.0f;
    in.ctrl.throttle_limit_pct = 71.6f;
    in.ctrl.n_target_rpm = 5000.0f;
    in.release = ReleaseState::GrantedRunning;
    in.release_remaining_s = 42;
    in.run_seconds = 1265;
    in.uptime_s = 4820;
    in.sensors.n_valid = true;
    in.sensors.n_rpm = 4987.0f;
    in.sensors.power_valid = true;
    in.sensors.voltage_v = 23.6f;
    in.sensors.current_a = 11.82f;
    in.sensors.power_w = 279.0f;
    in.sensors.temp_valid = true;
    in.sensors.temp_c = 41.5f;
    in.sensors.vib_valid = true;
    in.sensors.vib_rms_g = 0.34f;
    in.energy_wh = 98.1f;
    in.tunnel_mps = 14.72f;
    in.wifi_connected = true;
    in.wifi_ip = "192.168.1.50";
    in.wifi_clients = 2;
    in.boot_cause = "Einschalten";
    save(dir, "07_laeuft_stufe2", m.build(in, 0));
  }

  // --- Nachbestaetigung ------------------------------------------------
  {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Running;
    in.release = ReleaseState::Reconfirm;
    in.prompt.active = true;
    in.prompt.is_reconfirm = true;
    in.prompt.who = "Geraet 192.168.1.42";
    in.prompt.remaining_ms = 17000;
    save(dir, "08_nachbestaetigen", m.build(in, 0));
  }

  // --- Stoerung --------------------------------------------------------
  {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Fault;
    in.ctrl.fault.code = FaultCode::OverSpeed;
    in.release = ReleaseState::NoJob;
    save(dir, "09_stoerung", m.build(in, 0));
  }

  // --- Freigabe erloschen ----------------------------------------------
  {
    Config cfg;
    DisplayModel m(cfg);
    DisplayInput in;
    in.ctrl.state = FanState::Running;
    in.release = ReleaseState::Lapsing;
    in.ctrl.throttle_pct = 31.0f;
    save(dir, "10_freigabe_erloschen", m.build(in, 0));
  }

  // --- Simulationsbetrieb ----------------------------------------------
  {
    Config cfg;
    cfg.features = Features::all();
    DisplayModel m(cfg);
    DisplayInput in;
    in.simulating = true;
    in.ctrl.state = FanState::Running;
    in.ctrl.throttle_pct = 55.0f;
    in.release = ReleaseState::GrantedRunning;
    in.release_remaining_s = 240;
    in.run_seconds = 90;
    in.sensors.n_valid = true;
    in.sensors.n_rpm = 4200.0f;
    save(dir, "11_simulation", m.build(in, 0));
  }

  std::printf("%d Bilder geschrieben.\n", saved);
  return (saved > 0) ? 0 : 1;
}
