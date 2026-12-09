"""Messrechner der Windkanal-Messeinrichtung (Etappe M3).

Ablaufsteuerung, Auswertung, Datenformat, Vergleichsrechnung und
Weboberfläche. Reine Standardbibliothek, damit das Ganze auf dem
Raspberry Pi ohne Installation läuft.

Module:
  konfig        Werte, die der Bediener ändern darf
  ventilator    Client der Ventilator-API (REST, Lebenszeichen-Thread)
  messknoten    Quelle der Messwerte (Simulation oder später Hardware)
  simulation    Modellkanal: Kräfte und Nachlauf mit Rauschen und Drift
  aero          Vergleichsrechnung (XFOIL, sonst Panelverfahren)
  korrektur     Wandkorrekturen nach Allen/Vincenti, Nachlauf nach Jones
  auswertung    Rohwerte zu Beiwerten mit Unsicherheiten
  ablauf        Zustandsautomat einer Messreihe
  datenformat   messreihe.json, punkte.csv, Nachlaufdateien
  server        HTTP-Server und Weboberfläche
"""

__version__ = "0.1.0"
