#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# =====================================================================
# Vorschau der Anzeige am Steuerkasten - als PNG, ohne Hardware
#
#   bash test/display_preview.sh [Zielverzeichnis]
#
# Ohne Argument landen die Bilder in build/display/.
#
# Compiler und ArduinoJson werden genauso gesucht wie in
# run_host_tests.sh; die Suche steht dort und wird hier mitbenutzt,
# damit sie nicht zweimal gepflegt werden muss.
# =====================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

OUT="${1:-build/display}"
mkdir -p "$OUT" build

if command -v g++ >/dev/null 2>&1; then
  CXX=(g++)
elif command -v clang++ >/dev/null 2>&1; then
  CXX=(clang++)
elif python3 -c "import ziglang" >/dev/null 2>&1; then
  CXX=(python3 -m ziglang c++)
else
  echo "Kein C++-Compiler gefunden. Installieren: apt install g++" >&2
  exit 1
fi

AJ=""
for cand in \
    .pio/libdeps/*/ArduinoJson/src \
    ../.pio/libdeps/*/ArduinoJson/src \
    "${HOME}/.platformio/lib/ArduinoJson/src" \
    /usr/include ; do
  if [ -f "${cand}/ArduinoJson.h" ]; then AJ="${cand}"; break; fi
done
if [ -z "${AJ}" ]; then
  echo "ArduinoJson nicht gefunden - einmal 'pio pkg install -e esp32_stufe1'." >&2
  exit 1
fi

"${CXX[@]}" -std=gnu++17 -Wall -Wextra -Wno-unused-parameter -O1 \
  -Ilib/core -Itest -I"${AJ}" -DARDUINOJSON_ENABLE_STD_STRING=1 \
  test/display_preview.cpp lib/core/*.cpp -o build/display_preview

./build/display_preview "$OUT"
