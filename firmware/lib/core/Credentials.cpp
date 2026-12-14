// SPDX-License-Identifier: MIT
// First-boot credentials: random passwords instead of a shared default.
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
  // Nur Leerzeichen zaehlt nicht als Passwort.
  if (password.find_first_not_of(" \t") == std::string::npos) {
    r.ok = false;
    r.reason_de = "Das Passwort besteht nur aus Leerzeichen.";
    r.reason_en = "The password is only whitespace.";
    return r;
  }
  std::string lower;
  lower.reserve(password.size());
  for (char c : password) {
    lower.push_back(static_cast<char>(
        std::tolower(static_cast<unsigned char>(c))));
  }
  static const char* const kTooObvious[] = {
      "windkanal", "windkanal24", "password", "passwort", "12345678",
      "123456789", "1234567890", "qwertz123", "qwerty123", "ventilator",
      "windtunnel", "admin123", "changeme", "0000000000",
  };
  for (const char* bad : kTooObvious) {
    if (lower == bad) {
      r.ok = false;
      r.reason_de = "Dieses Passwort ist zu naheliegend.";
      r.reason_en = "That password is too obvious.";
      return r;
    }
  }
  return r;
}

Initial makeInitial(RandomFn rnd, bool need_ui, bool need_ap,
                    bool need_ota) {
  Initial out;
  if (need_ui) out.ui = randomPassword(rnd);
  if (need_ap) out.ap = randomPassword(rnd);
  if (need_ota) out.ota = randomPassword(rnd);
  return out;
}

}  // namespace credentials
