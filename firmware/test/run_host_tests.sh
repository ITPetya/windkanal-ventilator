#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# =====================================================================
# Host-Unit-Tests fuer lib/core ohne PlatformIO uebersetzen und laufen
# lassen. Gedacht fuer Rechner ohne installiertes PlatformIO oder wenn
# "pio test -e native" am fehlenden Systemcompiler scheitert.
#
#   bash firmware/test/run_host_tests.sh
#
# Sucht sich einen C++17-Compiler (g++, clang++ oder "python -m ziglang
# c++") und die ArduinoJson-Kopfdateien (aus .pio/libdeps, dem
# PlatformIO-Cache oder dem System).
# =====================================================================
set -euo pipefail

cd "$(dirname "$0")/.."   # -> firmware/
OUT="${TMPDIR:-/tmp}/wk_core_tests"

# --- Compiler ---------------------------------------------------------
if command -v g++ >/dev/null 2>&1; then
  CXX=(g++)
elif command -v clang++ >/dev/null 2>&1; then
  CXX=(clang++)
elif python3 -c "import ziglang" >/dev/null 2>&1; then
  CXX=(python3 -m ziglang c++)
else
  echo "Kein C++-Compiler gefunden. Installieren: apt install g++" >&2
  echo "oder ohne Rootrechte:                     pip install ziglang" >&2
  exit 1
fi
echo "Compiler: ${CXX[*]}"

# --- ArduinoJson ------------------------------------------------------
# Die Namen der Build-Umgebungen stehen in platformio.ini und aendern
# sich mit den Ausbaustufen; deshalb wird die Bibliothek gesucht und
# nicht an einem festen Pfad erwartet. Gesucht wird auch im
# Hauptarbeitsverzeichnis daneben: In einem git-worktree gibt es
# .pio/ in der Regel noch nicht.
AJ=""
for cand in \
    .pio/libdeps/*/ArduinoJson/src \
    ../.pio/libdeps/*/ArduinoJson/src \
    "${HOME}/.platformio/lib/ArduinoJson/src" \
    /usr/include ; do
  if [ -f "${cand}/ArduinoJson.h" ]; then AJ="${cand}"; break; fi
done
if [ -z "${AJ}" ]; then
  AJ="$(find . .. "${HOME}/projekte" "${HOME}/.platformio" \
        -name ArduinoJson.h -path '*/src/*' \
        2>/dev/null | head -1 | xargs -r dirname || true)"
fi
if [ -z "${AJ}" ]; then
  echo "ArduinoJson nicht gefunden. Einmal" >&2
  echo "  pio pkg install -e esp32_stufe1" >&2
  echo "ausfuehren oder die Bibliothek nach lib/ legen." >&2
  exit 1
fi
echo "ArduinoJson: ${AJ}"

"${CXX[@]}" -std=gnu++17 -Wall -Wextra -Wno-unused-parameter -O1 -g \
  -Ilib/core -Itest -I"${AJ}" -DARDUINOJSON_ENABLE_STD_STRING=1 \
  test/test_core/*.cpp lib/core/*.cpp -o "${OUT}"

"${OUT}"
RC=$?

# --- Weboberflaeche -------------------------------------------------
#
# HTML ausgeglichen, Uebersetzungen vollstaendig. Braucht nur python3
# aus der Standardbibliothek; fehlt der, wird uebersprungen statt
# fehlzuschlagen - der C++-Teil ist der wichtigere, und ein Test, der
# auf einem fremden Rechner aus Umgebungsgruenden rot wird, wird bald
# nicht mehr ernst genommen.
if command -v python3 >/dev/null 2>&1; then
  python3 -I test/check_web.py || RC=1
  echo
  # Und die Pintabellen der Dokumentation gegen Pins.h. Warum das eine
  # Pruefung wert ist, steht in docs/Elektroschema.md Abschnitt 7: Eine
  # Tabelle, die stehen bleibt, waehrend die Firmware weiterlaeuft,
  # schlaegt irgendwann Pins vor, die etwas anderes tun.
  python3 -I test/check_docs.py || RC=1
else
  echo "Weboberflaeche und Dokumentation: uebersprungen (kein python3)"
fi

exit "${RC}"
