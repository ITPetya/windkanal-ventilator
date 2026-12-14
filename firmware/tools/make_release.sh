#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
#
# Baut die Dateien fuer den Web-Flasher nach firmware/release/.
#
# Gedacht fuer Nachbauer ohne PlatformIO: Sie oeffnen die Seite in
# Chrome oder Edge, stecken das Geraet an und druecken auf eine
# Schaltflaeche. Kein Python, keine Werkzeugkette, keine Treiberjagd.
#
# Erzeugt je Umgebung:
#   release/<umgebung>/bootloader.bin
#   release/<umgebung>/partitions.bin
#   release/<umgebung>/boot_app0.bin
#   release/<umgebung>/firmware.bin
#   release/<umgebung>/littlefs.bin
#   release/<umgebung>/manifest.json
# und dazu release/index.html mit den Schaltflaechen.
#
# Aufruf aus dem Ordner firmware/:
#   bash tools/make_release.sh
#   bash tools/make_release.sh esp32_stufe1     (nur eine Umgebung)

set -euo pipefail

cd "$(dirname "$0")/.."

ENVS=("$@")
if [ ${#ENVS[@]} -eq 0 ]; then
  ENVS=(esp32_stufe1 esp32_stufe2 esp32_display)
fi

# --- Version aus ProjectInfo.h, nicht von Hand ------------------------
#
# Eine Versionsnummer, die im Flasher anders steht als in der Firmware,
# ist schlimmer als gar keine: Man glaubt zu wissen, was auf dem Geraet
# laeuft.
VERSION="$(sed -n 's/^#define WK_VERSION "\(.*\)"$/\1/p' lib/core/ProjectInfo.h)"
NAME="$(sed -n 's/^#define WK_PROJECT_NAME "\(.*\)"$/\1/p' lib/core/ProjectInfo.h)"
[ -n "${VERSION}" ] || { echo "Version nicht gefunden" >&2; exit 1; }
[ -n "${NAME}" ] || { echo "Projektname nicht gefunden" >&2; exit 1; }
echo "${NAME} ${VERSION}"

PIO="${PIO:-pio}"
command -v "${PIO}" >/dev/null 2>&1 || {
  echo "pio nicht gefunden. PIO=<pfad-zu-pio> setzen." >&2; exit 1; }

# --- Offsets ----------------------------------------------------------
#
# Diese Zahlen muessen zu partitions_4mb.csv passen. Stimmt der Offset
# des Dateisystems nicht, schreibt der Flasher die Oberflaeche in den
# zweiten App-Slot - das Geraet laeuft dann scheinbar, bis jemand ein
# OTA-Update macht.
OFF_BOOTLOADER=4096        # 0x1000
OFF_PARTITIONS=32768       # 0x8000
OFF_BOOT_APP0=57344        # 0xe000
OFF_FIRMWARE=65536         # 0x10000
#
# Mit awk nach SPALTE, nicht mit einem Muster. Der erste Versuch war
#   sed -n 's/^spiffs,.*0x\([0-9A-Fa-f]*\),.*$/\1/p'
# und der war gierig: Er nahm die letzte Zahl der Zeile, also die
# GROESSE (0x60000) statt des Offsets (0x390000). 0x60000 liegt mitten
# im ersten App-Slot - der Flasher haette das Dateisystem ueber die
# laufende Firmware geschrieben. Das Geraet waere nach dem Aufspielen
# tot gewesen, und der Fehler haette genau so ausgesehen wie ein
# kaputtes Kabel.
#
# Deshalb steht unten ausserdem eine Pruefung: Der Offset muss
# oberhalb des zweiten App-Slots liegen. Ein Skript, das ein Geraet
# unbrauchbar machen kann, darf sich nicht auf einen regulaeren
# Ausdruck verlassen.
read_part() {   # $1 = Name, $2 = Spalte (4 = Offset, 5 = Groesse)
  awk -F'[[:space:]]*,[[:space:]]*' -v n="$1" -v c="$2" \
      '$1 == n { gsub(/[[:space:]]/, "", $c); print $c }' partitions_4mb.csv \
  | head -1
}

OFF_LITTLEFS_HEX="$(read_part spiffs 4)"
SIZE_LITTLEFS_HEX="$(read_part spiffs 5)"
OFF_APP1_HEX="$(read_part app1 4)"
SIZE_APP1_HEX="$(read_part app1 5)"
[ -n "${OFF_LITTLEFS_HEX}" ] || { echo "spiffs nicht in partitions_4mb.csv" >&2; exit 1; }

OFF_LITTLEFS=$((OFF_LITTLEFS_HEX))
SIZE_LITTLEFS=$((SIZE_LITTLEFS_HEX))
END_APP1=$(( $((OFF_APP1_HEX)) + $((SIZE_APP1_HEX)) ))

# Pruefung: Das Dateisystem muss HINTER beiden App-Slots liegen.
if [ "${OFF_LITTLEFS}" -lt "${END_APP1}" ]; then
  echo "FEHLER: Dateisystem-Offset 0x$(printf %X "${OFF_LITTLEFS}") liegt" >&2
  echo "        im App-Bereich (endet 0x$(printf %X "${END_APP1}"))." >&2
  echo "        Aufspielen wuerde die Firmware ueberschreiben." >&2
  exit 1
fi
echo "Dateisystem: Offset 0x$(printf %X "${OFF_LITTLEFS}"), Groesse 0x$(printf %X "${SIZE_LITTLEFS}")"

rm -rf release
mkdir -p release

for ENV in "${ENVS[@]}"; do
  echo
  echo "=== ${ENV} ==============================================="
  "${PIO}" run -e "${ENV}"
  "${PIO}" run -e "${ENV}" -t buildfs

  SRC=".pio/build/${ENV}"
  OUT="release/${ENV}"
  mkdir -p "${OUT}"

  for f in bootloader.bin partitions.bin firmware.bin; do
    [ -f "${SRC}/${f}" ] || { echo "fehlt: ${SRC}/${f}" >&2; exit 1; }
    cp "${SRC}/${f}" "${OUT}/${f}"
  done

  # Das Dateisystemabbild heisst je nach Version anders.
  FS=""
  for cand in littlefs.bin spiffs.bin; do
    [ -f "${SRC}/${cand}" ] && FS="${SRC}/${cand}" && break
  done
  [ -n "${FS}" ] || { echo "kein Dateisystemabbild in ${SRC}" >&2; exit 1; }
  cp "${FS}" "${OUT}/littlefs.bin"

  # boot_app0 kommt aus dem Arduino-Kern, nicht aus dem Build.
  BOOTAPP0="$(find "${HOME}/.platformio/packages" -name boot_app0.bin \
              -path '*framework-arduinoespressif32*' 2>/dev/null | head -1)"
  [ -n "${BOOTAPP0}" ] || { echo "boot_app0.bin nicht gefunden" >&2; exit 1; }
  cp "${BOOTAPP0}" "${OUT}/boot_app0.bin"

  cat > "${OUT}/manifest.json" <<JSON
{
  "name": "${NAME} (${ENV})",
  "version": "${VERSION}",
  "new_install_prompt_erase": true,
  "builds": [
    {
      "chipFamily": "ESP32",
      "parts": [
        { "path": "bootloader.bin", "offset": ${OFF_BOOTLOADER} },
        { "path": "partitions.bin", "offset": ${OFF_PARTITIONS} },
        { "path": "boot_app0.bin",  "offset": ${OFF_BOOT_APP0} },
        { "path": "firmware.bin",   "offset": ${OFF_FIRMWARE} },
        { "path": "littlefs.bin",   "offset": ${OFF_LITTLEFS} }
      ]
    }
  ]
}
JSON

  # --- Passen die Abbilder in ihre Partitionen? ----------------------
  #
  # esptool wuerde es beim Schreiben merken, der Web-Flasher nicht
  # unbedingt - und dann faellt es erst auf, wenn ein Nachbauer ein
  # halb beschriebenes Geraet hat.
  FS_BYTES=$(wc -c < "${OUT}/littlefs.bin")
  FW_BYTES=$(wc -c < "${OUT}/firmware.bin")
  SLOT=$(( $(read_part app0 5) ))
  if [ "${FS_BYTES}" -gt "${SIZE_LITTLEFS}" ]; then
    echo "FEHLER: Dateisystem ${FS_BYTES} B > Partition ${SIZE_LITTLEFS} B" >&2
    exit 1
  fi
  if [ "${FW_BYTES}" -gt "${SLOT}" ]; then
    echo "FEHLER: Firmware ${FW_BYTES} B > App-Slot ${SLOT} B" >&2
    exit 1
  fi
  echo "--- ${ENV} ---"
  ls -l "${OUT}" | awk 'NR>1 {printf "  %-18s %8d\n", $9, $5}'
  awk -v fw="${FW_BYTES}" -v slot="${SLOT}" \
      'BEGIN { printf "  Firmware belegt %.1f %% des App-Slots\n", 100*fw/slot }'
done

# --- Seite mit den Schaltflaechen -------------------------------------
sed -e "s/@VERSION@/${VERSION}/g" -e "s/@NAME@/${NAME}/g" \
    tools/flash_index.html.in > release/index.html

echo
echo "Fertig. release/ enthaelt:"
find release -type f | sort | sed 's/^/  /'
echo
echo "Zum Ausprobieren:"
echo "  cd release && python3 -m http.server 8000"
echo "  dann http://localhost:8000 in Chrome oder Edge oeffnen."
echo
echo "Web Serial gibt es nur in Chrome, Edge und Opera, und nur ueber"
echo "https:// oder http://localhost. Auf einer http-Seite im Netz"
echo "bleibt die Schaltflaeche grau."
