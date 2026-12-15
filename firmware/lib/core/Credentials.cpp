// SPDX-License-Identifier: MIT
// Default passwords, plus a random one for OTA.
#include "Credentials.h"

#include <algorithm>
#include <cctype>
#include <cstring>

namespace credentials {
namespace {

/// Groesster Wert, ab dem verworfen wird, damit die Verteilung
/// gleichmaessig bleibt.
constexpr uint32_t kLimit =
    (0xFFFFFFFFu / kAlphabetSize) * kAlphabetSize;

char pickChar(RandomFn rnd) {
  for (int tries = 0; tries < 64; ++tries) {
    const uint32_t r = rnd();
    if (r < kLimit) return kAlphabet[r % kAlphabetSize];
  }
  // Nach 64 Versuchen nichts Brauchbares: Die Zufallsquelle ist kaputt
  // (ein Zaehler, ein immer gleicher Wert). Lieber ein Zeichen
  // zurueckgeben als haengen - dass etwas nicht stimmt, faellt an der
  // Wiederholung im Passwort auf, und der Aufrufer prueft ohnehin mit
  // looksGenerated.
  return kAlphabet[rnd() % kAlphabetSize];
}

}  // namespace

std::string randomPassword(RandomFn rnd, unsigned chars) {
  if (rnd == nullptr || chars == 0) return std::string();
  std::string out;
  out.reserve(chars + chars / kGroupSize);
  for (unsigned i = 0; i < chars; ++i) {
    if (i > 0 && i % kGroupSize == 0) out.push_back(kGroupSeparator);
    out.push_back(pickChar(rnd));
  }
  return out;
}

bool looksGenerated(const std::string& password) {
  if (password.empty()) return false;
  unsigned chars = 0;
  for (std::size_t i = 0; i < password.size(); ++i) {
    const char c = password[i];
    if (c == kGroupSeparator) {
      // Trenner nur an der richtigen Stelle und nie am Rand.
      if (chars == 0 || chars % kGroupSize != 0) return false;
      if (i + 1 >= password.size()) return false;
      continue;
    }
    if (std::strchr(kAlphabet, c) == nullptr) return false;
    ++chars;
  }
  return chars > 0 && chars % kGroupSize == 0;
}

PasswordCheck checkNewPassword(const std::string& password) {
  PasswordCheck r;
  if (password.size() < kMinUserPasswordLength) {
    r.ok = false;
    r.reason_de = "Das Passwort braucht mindestens 8 Zeichen.";
    r.reason_en = "The password needs at least 8 characters.";
    return r;
  }
  // Nur Leerraum zaehlt nicht als Passwort. Das ist keine Sperrliste,
  // sondern der Fall "aus Versehen auf die Leertaste gekommen" - und
  // ein Passwort, das man niemandem vorlesen kann, ohne zu zaehlen.
  if (password.find_first_not_of(" \t") == std::string::npos) {
    r.ok = false;
    r.reason_de = "Das Passwort besteht nur aus Leerzeichen.";
    r.reason_en = "The password is only whitespace.";
    return r;
  }
  // Hier stand eine Sperrliste ("windkanal", "passwort", "12345678" und
  // weitere). Sie ist absichtlich fort: Sie verbot unter anderem den
  // eigenen Standardwert, und damit genau das Passwort, das jemand
  // nach einem misslungenen Versuch wieder einstellen wollte.
  return r;
}

Initial makeInitial(RandomFn rnd, bool need_ui, bool need_ap,
                    bool need_ota) {
  Initial out;
  // Oberflaeche und Zugangspunkt: der Standardwert aus dem Quelltext.
  // Er steht in der Anleitung und auf der Flasher-Seite, und die
  // Oberflaeche weist darauf hin, solange er gilt.
  if (need_ui) out.ui = kDefaultUiPassword;
  if (need_ap) out.ap = kDefaultApPassword;
  // OTA wird nicht eingetippt, sondern aus der Konfiguration gelesen.
  // Hier bleibt es beim gewuerfelten Wert.
  if (need_ota) out.ota = randomPassword(rnd);
  return out;
}

}  // namespace credentials
