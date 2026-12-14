# Adapter für gekaufte Antriebe (parametrisch, OpenSCAD)

> Projekt Windkanal – Teilprojekt **Adapter**. Status **BETA**.
> Lizenz: CC BY-SA 4.0 (Konstruktion, Dokumentation), MIT (Skripte).

Mit diesem Adapter lässt sich der Windkanal auch ohne die eigene Turbine betreiben,
mit einem gekauften Antrieb: Rohrventilator, Lüftungsrohr zu einem anderen Gebläse,
EDF-Impeller oder PC-Lüfter. Der Kanal arbeitet **saugend**. Die Luft strömt aus der
Messstrecke durch den Diffusor (Ø150) in den Adapter und von dort in den Antrieb.

| Datei | Inhalt |
|---|---|
| `windkanal_adapter.scad` | Modell, Quelle der Geometrie. Kompatibel mit dem OpenSCAD-Customizer und dem MakerWorld Parametric Model Maker: eine Datei, keine Bibliotheken, Auswahllisten und Schieberegler. |
| `windkanal_adapter.json` | Parametersätze (Presets) für die Standardartikel unten |
| `antriebe.json` | angenommene Kennlinien der Antriebe für die Geschwindigkeitsabschätzung |
| `stl/`, `step/` | je Preset ein fertiges Modell. STL kommt aus OpenSCAD, STEP aus einem gleichwertigen CadQuery-Modell (OpenSCAD 2021 schreibt kein STEP); die Volumina stimmen auf < 0,1 % überein. |
| `ergebnis.json` | Kennwerte und Abschätzung je Preset (automatisch) |

Erzeugen: `OPENSCAD=/pfad/zu/openscad python scripts/adapter_export.py`.
Das Skript schreibt STL, STEP, `ergebnis.json` und die Tabelle in Abschnitt 4.

---

## 1. Einstellungen

**Kanalseite** (`kanal_anschluss`)

- `flansch`: Der Adapter wird direkt an den **Diffusorflansch** des Windkanals
  geschraubt (innen Ø150, 8 x M3 auf Lochkreis 172, wie `FLANGE_DIFFUSOR` der
  Turbine). Im Adapterflansch (8 mm) sitzen **Gewindeeinsätze M3**; die Schrauben
  kommen vom Diffusor her. Dichtnut für Moosgummiband 5 x 3 innerhalb des Lochkreises.
- `kupplung`: Die Kanalseite ist genau wie der Vorderflansch des Einlaufmoduls der
  Turbine gebaut: Eintritt r 75,65 auf 4 mm, dann ein flacher Kegel auf Ø150,
  8 Durchgangsbohrungen M3 und 2 Stiftbohrungen Ø3 bei 22,5° und 202,5°. Damit
  passt die schwingungsentkoppelte **Kupplung der Turbine** (Teile 14–17 und
  Silikonhaut) unverändert. Die Schrauben gehen von hinten in die Einsätze von
  Klemmring 15.

**Antriebsseite** (`antrieb_form`)

- `rund_aussen`: **Stutzen** mit Außen-Ø `antrieb_d`. Darüber werden ein
  Lüftungsrohr, eine Rohrmuffe oder der Anschluss eines Rohrventilators geschoben.
  Außen sitzt eine Dichtnut für das Moosgummiband.
- `rund_innen`: **Muffe**, in die der Antrieb gesteckt wird (Innen-Ø
  `antrieb_d + spiel`). Am Grund der Muffe ist ein Anschlag (`anschlag_d`, etwa der
  Rotor-Ø). Innen sitzt eine Dichtnut. Längsschlitze erlauben das Festziehen mit
  einer Schlauchschelle.
- `quadrat`: **Quadratflansch** mit Lochbild für PC-Lüfter: Kante, Lochabstand,
  Öffnung und Kernlöcher für lange Lüfterschrauben 4,2 mm. Darunter liegt eine
  45°-Stütze, damit der Flansch ohne Stützmaterial druckbar ist.

**Übergang**

- `uebergang_laenge` ist die gewünschte Kegellänge. Ist sie zu kurz für den
  erlaubten Öffnungswinkel, verlängert das Modell den Kegel selbst und meldet das
  in der Konsole (`ECHO: ADAPTER HINWEIS`).
- **Öffnungswinkel begrenzt**, Begründung:
  - **Erweiterung** (Antrieb größer als Ø150, Diffusorwirkung): Halbwinkel
    höchstens **6°**, einstellbar 3–7°. Darüber löst die Strömung ab. Die Verluste
    steigen dann stark (Idelchik, Diffusoren), und die Antriebsseite wird
    ungleichmäßig angeströmt. Der Austrittsdiffusor der Turbine ist ebenso
    ausgelegt (2θ = 12°).
  - **Verengung** (Antrieb kleiner, Düsenwirkung): Halbwinkel höchstens **30°**,
    einstellbar 10–40°. Beschleunigte Strömung löst nicht ab, ihr Verlust bleibt
    klein (ζ ≈ 0,05). Die Innenwand hat dabei 30° Überhang, gut unter der
    FDM-Grenze von 45°.
- `wand`: Wandstärke, Vielfaches der Linienbreite 0,4 mm. An Stutzen und Muffe
  wird die Wand so weit verstärkt, dass unter der Dichtnut noch 4 Bahnen bleiben.

---

## 2. Presets und Maße (Quellen)

| Preset | Form | `antrieb_d` / Kante | Weitere Werte | Herkunft |
|---|---|---|---|---|
| DN100 Lüftungsrohr und Rohrventilator | Stutzen | **99,0** | – | DIN EN 1506: Einsteckende (Nippel) d1 = 98,8–99,3 mm; Rohr 100,0–100,5 außen. Rohrventilatoren haben Stutzen in Rohrmaß, Verbindung über eine Rohrmuffe. |
| DN125 … | Stutzen | **124,0** | – | DIN EN 1506: d1 = 123,8–124,3 mm |
| DN150 … | Stutzen | **149,0** | – | DIN EN 1506: d1 = 148,7–149,3 mm |
| EDF 70 mm | Muffe | **74,0** | Anschlag 69 | Gehäuse-Ø je Hersteller 71,5–76 mm, **messen** |
| EDF 80 mm | Muffe | **84,0** | Anschlag 79 | Gehäuse-Ø typisch 83–86 mm, **messen** |
| EDF 90 mm | Muffe | **94,0** | Anschlag 89 | Gehäuse-Ø 92–96 mm, **messen** |
| EDF 120 mm | Muffe | **125,0** | Anschlag 119 | Gehäuse-Ø 123–126 mm, **messen** |
| PC-Lüfter 120 mm | Quadrat | **120** | Lochabstand 105, Öffnung 116 | Lüfterrahmen 120 x 120 x 25 (übliche Bauform) |
| PC-Lüfter 140 mm | Quadrat | **140** | Lochabstand 124,5, Öffnung 136 | Lüfterrahmen 140 x 140 x 25 |

Bei EDF-Impellern streuen die Gehäusedurchmesser je Hersteller um mehrere
Millimeter. Viele haben am Eintritt eine breitere **Einlauflippe**, die dann vorn
in der Muffe sitzen würde. Vor dem Druck den Außen-Ø an der Stelle messen, die in
der Muffe sitzt, und `antrieb_d` darauf setzen. Den Lippenring abnehmen oder den
Lippen-Ø eintragen.

---

## 3. Druckhinweise

- Werkstoff **PETG** (oder ASA), Düse 0,4 mm, Schicht 0,2 mm.
- **Kanalflansch auf dem Bett**, ohne Stützmaterial: Alle Überhänge sind
  ≤ 45°, der Kegel ≤ 30°.
- Wände 2,4 mm = 6 Bahnen: 3 Wandlinien je Seite. Füllung 15–20 % Gyroid.
  Ober- und Unterseite je 4 Schichten.
- Rand (Brim) 5 mm nur bei großen Presets, falls sich die Ecken heben.
- `flansch`: 8 Gewindeeinsätze M3 (Länge 5,7 mm) mit dem Lötkolben von der
  Flanschseite einsetzen und plan abziehen.
- Dichtungen: Moosgummiband 5 x 3 mm, selbstklebend, in die Nuten.
- Muffe (EDF): Schlauchschelle mit passendem Spannbereich über die geschlitzte
  Muffe. Nur so fest anziehen, dass das EDF-Gehäuse nicht verformt wird.
- PC-Lüfter: Lüfter mit der **Ansaugseite zum Adapter** einbauen; der Lüfter muss
  aus dem Kanal saugen. Befestigung mit 4 Blechschrauben 4,2 x 32 durch den
  Lüfterrahmen in die Kernlöcher.

---

## 4. Erreichbare Geschwindigkeit in der Messstrecke (Abschätzung)

Rechnung (`scripts/adapter_export.py`):

- **Anlagenkennlinie:** Druckverluste des Kanals vor dem Antrieb aus
  `params.windkanal_verluste` (Einlauf, Wabe, 2 Siebe, Düse, Messstrecke, Modell,
  Diffusor; 129 Pa bei 0,30 m³/s), plus Adapterverlust ζ = 0,05 (Verengung)
  bzw. 0,15 (Erweiterung).
- **Antrieb:** Kennlinie als Gerade p = p0 (1 – Q/Q0), mit einer niedrigen und
  einer hohen Annahme (`antriebe.json`). Der Betriebspunkt ist der Schnittpunkt.
  Messstrecke 100 x 100 mm.
- **Grenze:** Kanal und Kupplung sind für **300 Pa Unterdruck** ausgelegt. Der
  statische Unterdruck am Kanalende (Verluste + Staudruck im Ø150) erreicht das
  bei ca. 30 m/s in der Messstrecke. Stärkere Antriebe müssen gedrosselt werden.

<!-- TABELLE-ANFANG -->
| Preset | Anschluss | Höhe | Halbwinkel | Masse PETG | Messstrecke 100 x 100 (Spanne) | Unterdruck am Kanal | Hinweis |
|---|---|---|---|---|---|---|---|
| DN100 Lüftungsrohr und Rohrventilator | Stutzen außen Ø 99,0 | 98 mm | 30,0° (≤ 30°) | 218 g | 4,1-6,7 m/s | 6-15 Pa | Kanal nicht überlastet |
| DN125 Lüftungsrohr und Rohrventilator | Stutzen außen Ø 124,0 | 76 mm | 30,0° (≤ 30°) | 203 g | 6,6-10,6 m/s | 15-38 Pa | Kanal nicht überlastet |
| DN150 Lüftungsrohr und Rohrventilator | Stutzen außen Ø 149,0 | 68 mm | 10,4° (≤ 30°) | 202 g | 10,4-15,3 m/s | 36-79 Pa | Kanal nicht überlastet |
| EDF 70 mm | Muffe für Ø 74,0 | 112 mm | 30,0° (≤ 30°) | 219 g | 19,1-24,7 m/s | 123-205 Pa | Kanal nicht überlastet |
| EDF 80 mm | Muffe für Ø 84,0 | 103 mm | 30,0° (≤ 30°) | 216 g | 23,7-31,1 m/s | 189-324 Pa | **auf ≤ 30 m/s drosseln** (Kanal 300 Pa) |
| EDF 90 mm | Muffe für Ø 94,0 | 94 mm | 30,0° (≤ 30°) | 212 g | 31,0-41,6 m/s | 322-580 Pa | **auf ≤ 30 m/s drosseln** (Kanal 300 Pa) |
| EDF 120 mm | Muffe für Ø 125,0 | 74 mm | 30,0° (≤ 30°) | 203 g | 57,1-72,5 m/s | 1094-1764 Pa | **auf ≤ 30 m/s drosseln** (Kanal 300 Pa) |
| PC-Lüfter 120 mm | Quadratflansch 120 | 67 mm | 30,0° (≤ 30°) | 259 g | 2,8-4,7 m/s | 3-8 Pa | Kanal nicht überlastet |
| PC-Lüfter 140 mm | Quadratflansch 140 | 61 mm | 19,5° (≤ 30°) | 300 g | 3,5-6,3 m/s | 4-13 Pa | Kanal nicht überlastet |
<!-- TABELLE-ENDE -->

Einordnung, ehrlich:

- **PC-Lüfter** reichen nur für Strömungsbilder (Rauch, Fäden) bei wenigen m/s.
  Kräfte am Modell sind dann kaum messbar: bei 4 m/s ist der Staudruck ≈ 10 Pa.
- **Rohrventilatoren DN100–150** erreichen 4–15 m/s. Das reicht für
  Druckverteilung und Widerstand größerer Modelle. Sie sind leise und haben einen
  230-V-Netzstecker, also keine eigene Elektrik.
- **EDF-Impeller** erreichen die Geschwindigkeit der Turbine und mehr. Sie
  brauchen aber eine eigene Stromversorgung: 6S–12S, 1–7 kW, Regler. Der
  Steuerkasten des Projekts (24 V, max. 280 W) reicht dafür **nicht**. EDFs sind
  sehr laut (> 100 dB(A), Gehörschutz) und ihr Gehäuse hält Bruchstücke des Rotors
  **nicht** auf. Betrieb nur gedrosselt (≤ 30 m/s), nie in der Rotorebene stehen,
  mit Schutzgitter am Austritt.
- Die Kennlinien sind Annahmen. Wer das Datenblatt des eigenen Geräts hat, trägt
  Q0 und p0 in `antriebe.json` ein und lässt das Skript neu laufen.

---

## 5. Sicherheit

- Der Adapter ersetzt nicht die Schutzeinrichtungen des Antriebs. Am offenen
  Austritt ist ein Gitter nach ISO 13857 nötig.
- Warnschild „Berstgefahr“ (Aufkleber-Vorlage `docs/pdf/Warnschild_Berstgefahr.pdf`)
  in der Rotorebene des Antriebs anbringen.
- Kanalseite: höchstens 300 Pa Unterdruck (Kupplung, Silikonhaut, Handteile).
