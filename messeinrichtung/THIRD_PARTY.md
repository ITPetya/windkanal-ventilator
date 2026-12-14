<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->

# Fremde Bestandteile / Third-party components

Dieses Projekt **verteilt keinen fremden Code**. Alles in
`messeinrichtung/` ist selbst geschrieben; die Weboberfläche kommt ohne
Framework aus (kein jQuery, kein React, keine CDN-Einbindung), und die
Firmware kommt ohne Fremdbibliothek für Sensoren und Schrittmotoren aus
(Begründung: `docs/Entscheidungen.md`, E21).

This project **ships no third-party code**. The tools below are needed
to run or build it and keep their own licenses; install them yourself.

## Werkzeuge zum Ausführen / tools you need

| Werkzeug | Version (geprüft) | Lizenz | Wofür |
|---|---|---|---|
| Python | 3.11 oder neuer | PSF-2.0 | alles |
| CadQuery | 2.8.0 | Apache-2.0 | `scripts/` (CAD, STEP und STL erzeugen) |
| cadquery-ocp (OpenCASCADE) | 7.9.3 | LGPL-2.1 (OCCT), Apache-2.0 (Bindung) | Geometriekern unter CadQuery |
| NumPy | 2.5.5 | BSD-3-Clause | Abhängigkeit von CadQuery und Matplotlib |
| Matplotlib | 3.11.2 | Matplotlib-Lizenz (BSD-artig, PSF-abgeleitet) | nur `scripts/masszeichnung.py` (Maßzeichnung als PDF) |
| trimesh | 5.2.2 | MIT | nur `scripts/pruefe_handteile.py` (fremde STL vermessen) |
| PlatformIO Core | 6.2.0 | Apache-2.0 | Firmware übersetzen und hochladen |
| Arduino-Core für ESP32 | wie von PlatformIO geladen | LGPL-2.1 (Core), Apache-2.0 (Teile) | Firmware |
| ziglang (als C++-Übersetzer) | 0.17.1 | MIT | nur `firmware/test/run_host_tests.sh`, wenn kein g++ oder clang++ da ist |
| XFOIL | 6.99 | GPL-2.0-or-later | **optional**: Vergleichsrechnung in `messrechner/aero.py`. Ohne XFOIL rechnet das eigene Panelverfahren. XFOIL wird **nicht** mitgeliefert und **nicht** eingebunden, sondern nur als eigenständiges Programm aufgerufen |

**Der Messrechner selbst braucht nichts davon.** `messrechner/` benutzt
ausschließlich die Standardbibliothek von Python, damit er auf einem
beliebigen Rechner ohne Installation läuft (`docs/Entscheidungen.md`,
E9). Nur die CAD-Skripte und die Firmware brauchen die Liste oben.

## Quellen für Zahlen und Verfahren / data and method sources

Diese Arbeiten sind **nicht** Bestandteil der Veröffentlichung; sie
werden in den Rechnungen zitiert. Wer die Rechnungen nachvollziehen
will, braucht sie.

| Quelle | Wofür | Zugang |
|---|---|---|
| Barlow, Rae, Pope: *Low-Speed Wind Tunnel Testing*, 3. Auflage | Wandkorrekturen (Allen/Vincenti), Nachlaufauswertung (Jones), Gleichrichter und Siebe | Fachbuch |
| Idelchik: *Handbook of Hydraulic Resistance* | Verlustbeiwerte von Sieben, Gittern, Diffusoren | Fachbuch |
| Bell und Mehta: *Contraction Design for Small Low-Speed Wind Tunnels*, NASA CR-177488 (1988) | Düsenkontur 5. Ordnung | frei bei NASA NTRS |
| Harris: *NASA Supercritical Airfoils*, NASA TP-2969 (1990) | Koordinaten SC(2)-0712 (nur als Beispielprofil genannt) | frei bei NASA NTRS |
| Hess und Smith: Panelverfahren | `messrechner/aero.py` (eigene Umsetzung) | Fachliteratur |
| Austin (2005): Schrittmotor-Rampen | `firmware/lib/kern/Schrittplaner.h` (eigene Umsetzung) | frei im Netz |
| UIUC Low-Speed Airfoil Tests | Vergleichsdaten für Profile bei kleinen Reynoldszahlen | frei, UIUC |

Die Umsetzung der Verfahren ist jeweils eigener Code nach der
veröffentlichten Formel, keine Übernahme fremden Codes.
