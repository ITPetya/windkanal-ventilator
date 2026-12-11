# Bauteilstatus

Jedes Bauteil hat genau einen Status:

| Status | Bedeutung |
|---|---|
| **konzept** | Idee oder Platzhalter, noch nicht als fertiges CAD vorhanden |
| **konstruiert** | CAD fertig, hängt aber noch an einer Messung, einem Kaufteil oder einer Entscheidung |
| **freigegeben** | fertig, wird nicht mehr angepasst; liegt in `druckfreigabe/` (Druckteile) |
| **gedruckt** | gefertigt (Datum, wer, Material) |

Regel: Ein Teil wird **freigegeben**, indem es in `druckfreigabe/Platte_N/` aufgenommen wird
(`scripts/druckfreigabe.py`). Danach ändern KI-Sitzungen an diesem Teil nichts mehr ohne
ausdrückliche Rückfrage; nötige Änderungen werden eine neue Teilnummer oder Revision.
Nach dem Druck hier auf **gedruckt** setzen.

Stand: 11.12.2026, Rev. 7

## Turbine (Ventilator, Steuerung)

| Nr | Bauteil | Status | Platte / Bemerkung |
|---|---|---|---|
| 01 | Einlaufmodul | konstruiert | wartet auf Motormaße (Achslage) |
| 02 | Spinner | konstruiert | wartet auf Motormaße |
| 03 | Nabe (SLS) | konstruiert | wartet auf Prüfstück 13 und Motormaße |
| 04 | Schaufel Rotor x 9 (SLS) | konstruiert | wartet auf Prüfstück 13 |
| 05 | Rotoradapter (SLS) | konstruiert | wartet auf Motormaße (Lochbild, Welle) |
| 06 | Stator-Heckmodul | konstruiert | wartet auf Motormaße (Achslage) |
| 07 | Motoradapter | konstruiert | wartet auf Lochbild des Motors |
| 08 | Heckkegel | konstruiert | wartet auf Motormaße |
| 09 | Schutzgitter | gedruckt | PLA |
| 10 | Prüfring Gehäusebohrung | gedruckt | vermessen, Schrumpfvorhalt +0,15 mm umgesetzt |
| 11 | Prüfstück Flansch | freigegeben | Platte 8 |
| 12 | Prüfstück Schaufelfuß (SLS) | freigegeben | bei Xometry |
| 13 | Prüfstück Nabensegment (SLS) | freigegeben | bei Xometry |
| 14 | Klemmring Diffusor | konstruiert | wartet auf den Handauslass (Flansch) |
| 15 | Klemmring Ventilator | konstruiert | mit 01 zusammen freigeben |
| 16 | Aderkrone Diffusor (TPU) | konstruiert | wartet auf den Handauslass |
| 17 | Aderkrone Ventilator (TPU) | konstruiert | mit 01 zusammen freigeben |
| 18 | Dämpferelement x 4 (TPU) | konstruiert | nach dem Klopftest freigeben |
| 19 | Zentrierlehre | freigegeben | Platte 8 |
| 20 | Ventilatorträger | freigegeben | Platte 1 |
| 21 | Fußplatte | gedruckt | 09./10.12.2026, PETG (bitte bestätigen) |
| 22 | Steuerkasten | konstruiert | wartet auf Kaufteilmaße (C14, XT60, GX12, ESP32, DC/DC) |
| 23 | Kastendeckel | konstruiert | Freigabe (Platte 2) am 11.12.2026 zurückgezogen: 4,0-Zoll-Touchdisplay wird integriert, noch nicht gedruckt |
| 25 | Kabelkanal x 4 | gedruckt | PLA |
| 26 | Kabelkanal-Deckel x 4 | gedruckt | PLA |
| 27 | Zugentlastung x 2 | konstruiert | wartet auf Außendurchmesser der Motorkabel |
| 28 | Berührungsschutz 230 V | konstruiert | wartet auf Einbautiefe C14 |
| 29 | Fuß x 16 (TPU) | freigegeben | Platte 9 |
| 30 | Prüfteil C14-Ausschnitt | gedruckt | 09./10.12.2026, PETG (bitte bestätigen) |
| 31 | Einlaufdüse (Einlaufschutz) | freigegeben | Platte 7, nur für Betrieb ohne Kanal |
| 32 | Einlaufgitter | gedruckt | PLA |
| 33 | Not-Aus-Platte | freigegeben | Platte 1 |
| 34 | Anschlussring | freigegeben | Platte 6 |
| 35 | Austrittsdiffusor vorn | freigegeben | Platte 3 |
| 36 | Austrittsdiffusor hinten | freigegeben | Platte 4 |
| 37 | Diffusorsattel vorn | freigegeben | Platte 5 |
| 38 | Diffusorsattel hinten | freigegeben | Platte 5 |
| 39 | Unterlegplatte x 48 | freigegeben | Platten 5 (21), 6 (19), 8 (8) |
| H1 | Containmentblech, 2 Halbschalen (Handkonstruktion) | freigegeben | `konstruktion-hand/Containmentblech.stp`, verzinktes Blech 1,0 mm, Zuschnitt je ca. 285 x 109 mm, Laschen beim Einbau seitlich |

## Windkanal (Handkonstruktion, `konstruktion-hand/`)

| Abschnitt | Status | Bemerkung |
|---|---|---|
| Einlauf | konzept | STL ist noch kein Volumenkörper, neu exportieren |
| Beruhigungskammer | konzept | wie Einlauf |
| Düse | konzept | wie Einlauf |
| Messstrecke | konzept | nach `messeinrichtung/docs/Anforderungen_Messstrecke.md` |
| Versuchskammer | konzept | Alternative zur Messstrecke |
| Auslass / Diffusor | konzept | Flansch zum Ventilator nach `FLANGE_DIFFUSOR` |

## Messeinrichtung (Branch `messeinrichtung`)

| Nr | Bauteil | Status | Bemerkung |
|---|---|---|---|
| 101 bis 125 | alle Druckteile (Etappe M1) | konstruiert | Referenz für die Hand-Messstrecke, wartet auf deren Zeichnung und auf Kaufteile |
| 123 | Fangsicherung | konzept | wird eigenes Zwischenteil (Fanggitter) für Messstrecke und Versuchskammer |
