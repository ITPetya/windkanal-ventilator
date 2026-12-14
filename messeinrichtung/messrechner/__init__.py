# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"""Messrechner der Windkanal-Messeinrichtung / wind tunnel measurement computer.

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

# Version der ganzen Veroeffentlichung (Messrechner, Firmware,
# Konstruktion). BETA: gerechnet und geprueft, aber noch nicht
# vollstaendig gebaut und gemessen. Siehe RELEASE_CHECK.md.
__version__ = "0.9.0-beta"
__stand__ = "beta"
