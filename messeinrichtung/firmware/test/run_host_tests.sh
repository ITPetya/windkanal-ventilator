#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
# Tests der hardwareunabhaengigen Logik auf dem Rechner laufen lassen.
#
# Nimmt den ersten Uebersetzer, den es findet: g++, clang++ oder den von
# PlatformIO mitgebrachten Zig. Grund fuer den Zig-Weg: auf dem
# Entwicklungsrechner dieser Nachtsitzung ist kein g++ installiert, und
# ein Systempaket nachzuinstallieren war nicht Teil des Auftrags.
set -euo pipefail
cd "$(dirname "$0")/.."

AUS="${TMPDIR:-/tmp}/messknoten_tests"
QUELLE="test/test_kern/test_kern.cpp"
FLAGS=(-std=gnu++17 -Wall -Wextra -Ilib/kern -o "$AUS" "$QUELLE")

if command -v g++ >/dev/null 2>&1; then
  echo "Uebersetzer: g++"
  g++ "${FLAGS[@]}"
elif command -v clang++ >/dev/null 2>&1; then
  echo "Uebersetzer: clang++"
  clang++ "${FLAGS[@]}"
else
  # Zig als Rueckfall: wird von einem Python mit dem Paket ziglang
  # mitgebracht. Gesucht wird in der aktiven Umgebung, im Projekt und im
  # Hauptklon daneben.
  ZIG=""
  for PY in "${VIRTUAL_ENV:-/nicht-vorhanden}/bin/python" \
            ../../.venv/bin/python \
            ../../../windkanal-ventilator/.venv/bin/python \
            "$HOME/projekte/windkanal-ventilator/.venv/bin/python" \
            python3; do
    if command -v "$PY" >/dev/null 2>&1 && "$PY" -c "import ziglang" >/dev/null 2>&1; then
      ZIG="$PY"
      break
    fi
  done
  if [ -n "$ZIG" ]; then
    echo "Uebersetzer: zig c++ ($ZIG -m ziglang)"
    "$ZIG" -m ziglang c++ "${FLAGS[@]}"
  else
    echo "Kein Uebersetzer gefunden (g++, clang++ oder ziglang)." >&2
    echo "Unter Debian: apt install g++   oder   pip install ziglang" >&2
    exit 2
  fi
fi

"$AUS"
