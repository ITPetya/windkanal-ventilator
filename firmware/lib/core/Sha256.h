// SPDX-License-Identifier: MIT
// SHA-256, used for password hashing only.
// =====================================================================
// SHA-256 (FIPS 180-4), kompakte Eigenimplementierung
//
// Gebraucht fuer den Passworthash der Weboberflaeche:
//   hash = SHA-256(salt + Passwort), hex
// Bewusst ohne mbedTLS, damit derselbe Code im Host-Unit-Test laeuft
// (Testvektoren in test/test_core/test_sha256.cpp) und die
// Kernbibliothek frei von ESP-Abhaengigkeiten bleibt.
//
// Hinweis zur Einordnung: Das ist ein einfacher gesalzener Hash, keine
// Schluesselableitung wie PBKDF2/scrypt. Fuer ein Geraet in einem
// abgegrenzten lokalen Netz mit einem selbst gesetzten Passwort ist das
// angemessen; der Hash liegt im Flash des ESP32 und wird nie ueber die
// API ausgeliefert.
// Die Verbindung selbst ist unverschluesseltes HTTP - siehe
// docs/Steuerung-API.md, Abschnitt "Was dieser Schutz nicht leistet".
// =====================================================================
#pragma once

#include <cstddef>
#include <cstdint>
#include <string>

namespace wk {

/// Hex-Darstellung (64 Zeichen, Kleinbuchstaben) des SHA-256 von `data`.
std::string sha256Hex(const uint8_t* data, std::size_t len);
std::string sha256Hex(const std::string& text);

/// Passworthash wie oben beschrieben.
std::string passwordHash(const std::string& salt, const std::string& password);

/// Vergleich in konstanter Zeit (gegen Zeitmessangriffe auf das Token).
bool constantTimeEquals(const std::string& a, const std::string& b);

}  // namespace wk
