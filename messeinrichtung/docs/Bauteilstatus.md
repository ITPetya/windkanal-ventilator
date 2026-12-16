<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors -->
# Bauteilstatus der Messeinrichtung

Gleiche Stufen und Regeln wie `docs/Bauteilstatus.md` auf dem Zweig main:

| Status | Bedeutung |
|---|---|
| **konzept** | Idee oder Platzhalter |
| **konstruiert** | CAD fertig, hängt noch an einer Messung, einem Kaufteil oder einer Entscheidung |
| **druckbereit** | konstruiert und in Drucklage geprüft (`scripts/_schichtpruefung.py`: 1 Hülle, 0 Inseln, 0 Hohlräume, 0 Überhänge über 8 mm), Druckanweisung liegt als ENTWURF in `druckvorbereitung/`; **nicht freigegeben** |
| **freigegeben** | vom Nutzer in `scripts/druckfreigabe.py` (FREIGABE) eingetragen, liegt in `druckfreigabe/` |
| **gedruckt** | gefertigt (Datum, wer, Material) |

Die Stufe **druckbereit** ist neu (Rev. 3). Sie trennt „geprüft und vorbereitet“ von „freigegeben“: Nach der Regel auf main gilt ein Teil als freigegeben, sobald es in `druckfreigabe/` liegt, und an freigegebenen Teilen wird ohne Rückfrage nichts mehr geändert.

Stand: 16.12.2026, Rev. 3 (Bauplan, `docs/Bauplan.md`). **Kein Teil ist freigegeben, keines gedruckt.**

| Nr | Bauteil | Bauplan-Stufe | Status | Platte / Bemerkung |
|---|---|---|---|---|
| 101 | Messstreckenmodul A | 3 | konstruiert | Referenz, Rev. 3: Anschluss Rauchsonde (Stufe 6); ersetzbar durch Handmessstrecke (`Schnittstelle_Handmessstrecke.md`) |
| 102 | Messstreckenmodul B | 3 | konstruiert | Referenz, ersetzbar wie 101 |
| 103 | Fluchtlehre | 3 | konstruiert |  |
| 104 | Fensterrahmen | 3 | konstruiert |  |
| 105 | Nullwinkellehre | 2 | konstruiert |  |
| 106 | Endscheibe oben | 1 | druckbereit | Platte 103 (Entwurf). Freigabe offen: Zellen kaufen und ausmessen (Messliste 1), Lager 608/686 messen |
| 107 | Endscheibe unten | 3 | konstruiert |  |
| 108 | Beispielprofil | 4 | konstruiert |  |
| 109 | Labyrinthbuchse | 3 | konstruiert |  |
| 110 | Gehaeuse Unterschale | 3 | konstruiert | Montage 1: Stützen unter dem Stoßflansch; vor Plattenbildung Schichtprüfung |
| 111 | Gehaeuse Oberschale | 3 | konstruiert | wie 110 |
| 112 | Gehaeuse Deckel | 3 | konstruiert |  |
| 113 | Messrahmen | 1 | druckbereit | Rev. 3: Motor 45 Grad, Augen auf 136. Platte 103 (Entwurf). Freigabe offen: Zellen kaufen und ausmessen (Messliste 1), Lager 608/686 messen |
| 114 | Festrahmen | 1 | druckbereit | Platte 103 (Entwurf). Freigabe offen: Zellen kaufen und ausmessen (Messliste 1), Lager 608/686 messen |
| 115 | Portalfuss | 1 | druckbereit | Rev. 3: 4 Stück. Platte 102 (Entwurf). Freigabe offen: Profilmaß messen |
| 116 | Portalstrebe | 1 | druckbereit | Rev. 3: an den Beinen, ohne Hohlraum. Platte 102 (Entwurf). Freigabe offen: Profilmaß messen |
| 117 | Portalquerhaupt | 1 | druckbereit | Rev. 3: 190 x 244, M8 auf den Kernbohrungen. Platte 101 (Entwurf). Freigabe offen: Aluprofil kaufen, Kernbohrungen messen |
| 118 | Schneckenrad | 2 | konstruiert |  |
| 119 | Schnecke | 2 | konstruiert |  |
| 120 | Traversenarm | 5 | konstruiert |  |
| 121 | Traversenlager | 3 | konstruiert | Brücke 28 mm; vor Plattenbildung Schichtprüfung |
| 122 | Kalibrierkreuz | 1 | druckbereit | Platte 103 (Entwurf). Freigabe offen: Zellen kaufen und ausmessen (Messliste 1), Lager 608/686 messen |
| 123 | Fanggitter Rahmen | 3 | konstruiert |  |
| 124 | Einlegeschale | 4 | konstruiert |  |
| 125 | Fuss Messstrecke | 3 | konstruiert |  |
| 126 | Fanggitter Klemmplatte | 3 | konstruiert |  |
| 127 | Wellensperre | 1 | druckbereit | Platte 104 (Entwurf). Freigabe offen: Lager 683 messen, Platten 101 bis 103 montiert |
| 128 | Rollenleiste | 1 | druckbereit | Platte 104 (Entwurf). Freigabe offen: Lager 683 messen, Platten 101 bis 103 montiert |
| 129 | Laufrad | 1 | druckbereit | Platte 104 (Entwurf). Freigabe offen: Lager 683 messen, Platten 101 bis 103 montiert |
| 130 | Rollenhaenger | 1 | druckbereit | Platte 104 (Entwurf). Freigabe offen: Lager 683 messen, Platten 101 bis 103 montiert |
| 131 | Gewichtstraeger | 1 | druckbereit | Platte 104 (Entwurf). Freigabe offen: Lager 683 messen, Platten 101 bis 103 montiert |
| 136 | Anschlagjoch | 1 | druckbereit | Platte 103 (Entwurf). Freigabe offen: Zellen kaufen und ausmessen (Messliste 1), Lager 608/686 messen |
| 132 | Rauchsondenfuehrung | 6 | konstruiert |  |
| 133 | Tuftlehre | 6 | konstruiert |  |
| 134 | Kamerabruecke | 6 | konstruiert |  |
| 135 | Leuchtenhalter | 6 | konstruiert |  |

Der Eintrag „101 bis 125 konstruiert“ in `docs/Bauteilstatus.md` auf main ist damit überholt. Er wird beim nächsten Abgleich der Zweige nachgezogen; diese Datei gilt für die Messeinrichtung.
