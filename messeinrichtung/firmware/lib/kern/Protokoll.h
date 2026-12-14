// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
// Protokoll zwischen Messknoten und Messrechner.
//
// Eine Zeile ist eine Nachricht, JSON, abgeschlossen mit \n, ueber die
// USB-Schnittstelle (921600 Baud). Kein WLAN (Begruendung im
// docs/Entscheidungen.md, E18), kein Binaerformat (man muss es im Terminal
// mitlesen koennen, das spart bei der Fehlersuche mehr Zeit als es an
// Bandbreite kostet: ein Datensatz ist etwa 300 Zeichen, bei 10 Hz also
// 3 kByte/s von 92 kByte/s).
//
// Befehle vom Messrechner (Feld "c"):
//   {"c":"hallo"}                      -> Kennung, Version, Koennen
//   {"c":"lies"}                       -> ein Datensatz
//   {"c":"strom","an":true,"hz":10}    -> Datensaetze von selbst senden
//   {"c":"alpha","grad":4.0}           -> Winkel anfahren
//   {"c":"traverse","mm":-12.0}        -> Traverse anfahren
//   {"c":"referenz"}                   -> beide Achsen referenzieren
//   {"c":"null","s":5.0}               -> Nullpunkt der Zellen mitteln
//   {"c":"stopp"}                      -> jede Fahrt abbrechen
//   {"c":"frei","an":false}            -> Treiber stromlos / bestromt
//   {"c":"kennlinie","zelle":1,"n_je_zaehler":1.2e-5}
//
// Antworten (Feld "t"): "hallo", "m" (Messung), "ok", "fehler".
// Jede Antwort tragt die Nummer "i" des Befehls, damit eine Antwort
// nicht einem falschen Befehl zugeordnet wird.
//
// Bewusste Festlegung: der Knoten rechnet nichts in Beiwerte um und
// speichert nichts. Er liefert Rohwerte und Zustand. Alles, was man
// nachtraeglich anders auswerten koennen muss, bleibt damit offen
// (Konzept 10.4).
#pragma once

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace kern {

// --- Lesen ----------------------------------------------------------------
// Minimaler Leser fuer flaches JSON. Er sucht "name" und liest den Wert
// dahinter. Kein vollstaendiger JSON-Leser: verschachtelte Objekte,
// Felder und Sonderzeichen in Zeichenketten kommen im Protokoll nicht
// vor, und ein unvollstaendiger Leser, der das sagt, ist besser als ein
// scheinbar vollstaendiger.
class Nachricht {
 public:
  explicit Nachricht(const char* zeile) : z_(zeile ? zeile : "") {}

  bool hat(const char* name) const { return finde(name) != nullptr; }

  bool text(const char* name, char* ziel, size_t n) const {
    const char* p = finde(name);
    if (!p || *p != '"') return false;
    ++p;
    size_t i = 0;
    while (*p && *p != '"' && i + 1 < n) ziel[i++] = *p++;
    ziel[i] = '\0';
    return *p == '"';
  }

  bool zahl(const char* name, double& wert) const {
    const char* p = finde(name);
    if (!p) return false;
    char* ende = nullptr;
    const double w = std::strtod(p, &ende);
    if (ende == p) return false;
    wert = w;
    return true;
  }

  double zahl_oder(const char* name, double vorgabe) const {
    double w = vorgabe;
    return zahl(name, w) ? w : vorgabe;
  }

  bool wahrheit(const char* name, bool vorgabe) const {
    const char* p = finde(name);
    if (!p) return vorgabe;
    if (std::strncmp(p, "true", 4) == 0) return true;
    if (std::strncmp(p, "false", 5) == 0) return false;
    double w = 0.0;
    return zahl(name, w) ? (w != 0.0) : vorgabe;
  }

  // Der Befehl selbst, also der Wert von "c".
  bool befehl(char* ziel, size_t n) const { return text("c", ziel, n); }
  bool ist(const char* name) const {
    char b[24];
    return befehl(b, sizeof b) && std::strcmp(b, name) == 0;
  }

 private:
  const char* finde(const char* name) const {
    const size_t l = std::strlen(name);
    for (const char* p = z_; (p = std::strchr(p, '"')) != nullptr; ++p) {
      if (std::strncmp(p + 1, name, l) == 0 && p[1 + l] == '"') {
        const char* q = p + 2 + l;
        while (*q == ' ' || *q == ':') ++q;
        return q;
      }
    }
    return nullptr;
  }
  const char* z_;
};

// --- Schreiben ------------------------------------------------------------
// Baut eine Zeile in einen festen Puffer. Kein std::string: der Knoten
// soll im Messtakt nichts belegen und nichts freigeben, damit die
// Laufzeit gleich bleibt.
class Zeile {
 public:
  Zeile(char* puffer, size_t groesse) : p_(puffer), n_(groesse) { p_[0] = '\0'; }

  Zeile& auf(const char* t, long i = -1) {
    i_ = 0;
    anhaengen("{\"t\":\"");
    anhaengen(t);
    anhaengen("\"");
    if (i >= 0) feld("i", static_cast<double>(i), 0);
    return *this;
  }

  Zeile& feld(const char* name, double wert, int stellen = 4) {
    anhaengen(",\"");
    anhaengen(name);
    anhaengen("\":");
    char b[40];
    if (std::isnan(wert) || std::isinf(wert)) std::snprintf(b, sizeof b, "null");
    else std::snprintf(b, sizeof b, "%.*f", stellen, wert);
    anhaengen(b);
    return *this;
  }

  Zeile& feld_ganz(const char* name, long long wert) {
    anhaengen(",\"");
    anhaengen(name);
    anhaengen("\":");
    char b[28];
    std::snprintf(b, sizeof b, "%lld", wert);
    anhaengen(b);
    return *this;
  }

  Zeile& feld_text(const char* name, const char* wert) {
    anhaengen(",\"");
    anhaengen(name);
    anhaengen("\":\"");
    anhaengen(wert);
    anhaengen("\"");
    return *this;
  }

  Zeile& feld_wahr(const char* name, bool wert) {
    anhaengen(",\"");
    anhaengen(name);
    anhaengen("\":");
    anhaengen(wert ? "true" : "false");
    return *this;
  }

  // Drei Zahlen als Feld, fuer die Zellen und die Druecke.
  Zeile& feld_drei(const char* name, double a, double b, double c,
                   int stellen = 4) {
    anhaengen(",\"");
    anhaengen(name);
    anhaengen("\":[");
    char t[128];
    std::snprintf(t, sizeof t, "%.*f,%.*f,%.*f", stellen, a, stellen, b,
                  stellen, c);
    anhaengen(t);
    anhaengen("]");
    return *this;
  }

  const char* zu() {
    anhaengen("}");
    return p_;
  }
  size_t laenge() const { return i_; }
  bool abgeschnitten() const { return abgeschnitten_; }

 private:
  void anhaengen(const char* s) {
    while (*s) {
      if (i_ + 2 >= n_) { abgeschnitten_ = true; p_[i_] = '\0'; return; }
      p_[i_++] = *s++;
    }
    p_[i_] = '\0';
  }
  char* p_;
  size_t n_;
  size_t i_ = 0;
  bool abgeschnitten_ = false;
};

}  // namespace kern
