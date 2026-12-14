// SPDX-License-Identifier: MIT
// Host tests for sha256.
// Testvektoren fuer SHA-256 (FIPS 180-4 / RFC 6234) und Passworthash.
#include <string>

#include "Sha256.h"
#include "test_support.h"

using namespace wk;

void run_sha256_tests() {
  std::printf("SHA-256 und Zugangsschutz\n");

  WK_CASE("leere Eingabe") {
    CHECK_EQ_STR(
        sha256Hex(""),
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
  }

  WK_CASE("\"abc\"") {
    CHECK_EQ_STR(
        sha256Hex("abc"),
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
  }

  WK_CASE("448 Bit (ein Block mit Laengenfeld)") {
    CHECK_EQ_STR(
        sha256Hex("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"),
        "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1");
  }

  WK_CASE("896 Bit (zwei Bloecke)") {
    CHECK_EQ_STR(
        sha256Hex("abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmn"
                  "hijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu"),
        "cf5b16a778af8380036ce59e7b0492370b249b11e8f07a51afac45037afee9d1");
  }

  WK_CASE("1 Million 'a' (Laengenfeld jenseits eines Blocks)") {
    const std::string a(1000000, 'a');
    CHECK_EQ_STR(
        sha256Hex(a),
        "cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0");
  }

  WK_CASE("Blockgrenzen 55/56/63/64/65 Byte") {
    // 55 und 56 Byte sind die kritischen Laengen (Padding passt
    // gerade noch / braucht einen zweiten Block).
    const char* expect55 =
        "9f4390f8d30c2dd92ec9f095b65e2b9ae9b0a925a5258e241c9f1e910f734318";
    const char* expect56 =
        "b35439a4ac6f0948b6d6f9e3c6af0f5f590ce20f1bde7090ef7970686ec6738a";
    CHECK_EQ_STR(sha256Hex(std::string(55, 'a')), expect55);
    CHECK_EQ_STR(sha256Hex(std::string(56, 'a')), expect56);
    CHECK(sha256Hex(std::string(63, 'a')).size() == 64);
    CHECK(sha256Hex(std::string(64, 'a')).size() == 64);
    CHECK(sha256Hex(std::string(65, 'a')).size() == 64);
  }

  WK_CASE("Passworthash haengt am Salz") {
    const std::string h1 = passwordHash("salzA", "windkanal");
    const std::string h2 = passwordHash("salzB", "windkanal");
    CHECK(h1 != h2);
    CHECK_EQ_STR(h1, passwordHash("salzA", "windkanal"));
    CHECK(h1.size() == 64);
  }

  WK_CASE("Vergleich in konstanter Zeit") {
    CHECK(constantTimeEquals("abcdef", "abcdef"));
    CHECK(!constantTimeEquals("abcdef", "abcdeg"));
    CHECK(!constantTimeEquals("abc", "abcdef"));
    CHECK(constantTimeEquals("", ""));
  }
}
