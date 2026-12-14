// SPDX-License-Identifier: MIT
// Minimal test framework: CHECK macros and counters.
// =====================================================================
// Minimale Testhilfen
//
// Bewusst ohne Unity/GoogleTest: dadurch laufen die Tests mit
//   pio test -e native
// und genauso mit jedem C++17-Compiler direkt:
//   g++ -std=gnu++17 -Ilib/core -Itest test/test_core/*.cpp
//       lib/core/*.cpp -o /tmp/t && /tmp/t
//   (eine Zeile; der Umbruch hier ist nur fuer die Lesbarkeit)
// (ArduinoJson wird fuer die JSON-Tests gebraucht; ohne sie laesst sich
//  mit -DWK_NO_JSON uebersetzen.)
// =====================================================================
#pragma once

#include <cmath>
#include <cstdio>
#include <string>

namespace wktest {

inline int& failures() {
  static int n = 0;
  return n;
}
inline int& checks() {
  static int n = 0;
  return n;
}
inline const char*& currentCase() {
  static const char* name = "";
  return name;
}

inline void beginCase(const char* name) {
  currentCase() = name;
  std::printf("  %-46s", name);
  std::fflush(stdout);
}

inline void endCase(int failures_before) {
  if (failures() == failures_before) {
    std::printf("ok\n");
  } else {
    std::printf("  <-- %d FEHLER\n", failures() - failures_before);
  }
}

inline void fail(const char* file, int line, const std::string& what) {
  ++failures();
  std::printf("\n    FEHLER %s:%d  %s\n", file, line, what.c_str());
}

}  // namespace wktest

#define WK_CASE(name)                                             \
  for (int wk_once = [] {                                         \
         wktest::beginCase(name);                                 \
         return 0;                                                \
       }(),                                                       \
           wk_before = wktest::failures();                        \
       wk_once == 0; wk_once = 1, wktest::endCase(wk_before))

#define CHECK(cond)                                                      \
  do {                                                                   \
    ++wktest::checks();                                                  \
    if (!(cond)) wktest::fail(__FILE__, __LINE__, "CHECK(" #cond ")");   \
  } while (0)

#define CHECK_NEAR(a, b, tol)                                                 \
  do {                                                                        \
    ++wktest::checks();                                                       \
    const double wk_a = (a);                                                  \
    const double wk_b = (b);                                                  \
    if (!(std::fabs(wk_a - wk_b) <= (tol))) {                                 \
      char wk_buf[192];                                                       \
      std::snprintf(wk_buf, sizeof(wk_buf),                                   \
                    "CHECK_NEAR(" #a ", " #b ", " #tol ") -> %.6g vs %.6g",   \
                    wk_a, wk_b);                                              \
      wktest::fail(__FILE__, __LINE__, wk_buf);                               \
    }                                                                         \
  } while (0)

#define CHECK_EQ_STR(a, b)                                                 \
  do {                                                                     \
    ++wktest::checks();                                                    \
    const std::string wk_a = (a);                                          \
    const std::string wk_b = (b);                                          \
    if (wk_a != wk_b) {                                                    \
      wktest::fail(__FILE__, __LINE__,                                     \
                   "CHECK_EQ_STR: \"" + wk_a + "\" != \"" + wk_b + "\"");  \
    }                                                                      \
  } while (0)
