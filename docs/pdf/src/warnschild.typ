// Aufkleber-Vorlage "Berstgefahr" (Rev. 9) - Projekt Windkanal, Teilprojekt Turbine
// Lizenz: CC BY-SA 4.0. Druck 1:1 (Skalierung "Tatsaechliche Groesse"), Klebefolie gelb oder weiss.
#set document(title: "Warnschild Berstgefahr", keywords: ("rev:9",))
#set page(paper: "a4", margin: (x: 12mm, y: 9mm))
#set text(font: "DejaVu Sans", lang: "de", size: 9pt)

#let gelb = rgb("#F9C800")
#let schwarz = rgb("#101010")

#let dreieck(s) = box(width: s, height: s * 0.866, {
  place(polygon(fill: schwarz, (0pt, s * 0.866), (s, s * 0.866), (s / 2, 0pt)))
  let r = s * 0.62
  let dx = (s - r) / 2
  let dy = s * 0.866 - r * 0.866 - s * 0.085
  place(dx: dx, dy: dy, polygon(fill: gelb, (0pt, r * 0.866), (r, r * 0.866), (r / 2, 0pt)))
  place(dx: s / 2 - s * 0.045, dy: s * 0.36, rect(width: s * 0.09, height: s * 0.25, fill: schwarz, radius: 1pt))
  place(dx: s / 2 - s * 0.05, dy: s * 0.66, circle(radius: s * 0.05, fill: schwarz))
})

#let pfeil(s, rechts) = box(width: s, height: s, polygon(fill: schwarz,
  ..if rechts { ((0pt, 0pt), (0pt, s), (s, s / 2)) } else { ((s, 0pt), (s, s), (0pt, s / 2)) }))

#let schild(b, h, gross) = {
  let t = h * 0.035
  rect(width: b, height: h, fill: gelb, stroke: (paint: schwarz, thickness: 0.3mm, dash: "dashed"), inset: t,
    rect(width: 100%, height: 100%, stroke: schwarz + t, radius: h * 0.05, inset: h * 0.05,
      align(center + horizon, stack(spacing: h * 0.04,
        text(weight: "bold", size: h * 0.15, fill: schwarz)[BERSTGEFAHR],
        stack(dir: ltr, spacing: h * 0.07, align(horizon, pfeil(h * 0.1, true)), dreieck(h * 0.32), align(horizon, pfeil(h * 0.1, false))),
        text(weight: "bold", size: h * (if gross { 0.075 } else { 0.08 }), fill: schwarz)[ROTOREBENE –\ NICHT DAVOR STEHEN],
        if gross { text(size: h * 0.048, fill: schwarz)[Nur mit Containment, Einlass- und Auslassgitter betreiben.\ Bei Unwucht, Geräusch oder Schlag sofort Not-Aus.] },
      ))))
}

#let streifen(b, h) = rect(width: b, height: h, stroke: (paint: schwarz, thickness: 0.3mm, dash: "dashed"), inset: 0pt, fill: gelb,
  align(center + horizon, stack(dir: ltr, spacing: 2mm,
    pfeil(h * 0.55, true), text(weight: "bold", size: h * 0.42)[ROTOREBENE], pfeil(h * 0.55, false))))

#text(size: 14pt, weight: "bold")[Warnschild „Berstgefahr“ – Aufkleber-Vorlage (1 : 1)]
#v(1mm)
Ausdrucken in *tatsächlicher Größe* (100 %), auf Klebefolie oder auf Papier mit Klarsicht-Laminierfolie.
Gestrichelte Linie = Schnittlinie. Kontrolle: Das kleine Schild misst 96 x 62 mm.
Anbringen: *Mitte (Pfeile) genau in der Rotorebene*. Das kleine Schild auf das Containmentblech, 60° von der
Bedienseite nach oben gedreht (wie Druckteil 41). Das große Schild seitlich an beide Gehäuseseiten bzw. auf den
Kasten oder Diffusor, gut sichtbar vom Bedienplatz. Die Streifen „Rotorebene“ an beiden Seiten des Gehäuses.
Bei einem gekauften Antrieb (Adapter) in dessen Rotorebene kleben.
#v(2mm)
#schild(135mm, 88mm, true)
#v(3mm)
#grid(columns: 2, gutter: 5mm,
  schild(96mm, 62mm, false), stack(spacing: 4mm, streifen(80mm, 14mm), streifen(80mm, 14mm), streifen(80mm, 14mm)),
  schild(96mm, 62mm, false), stack(spacing: 4mm, streifen(80mm, 14mm), streifen(80mm, 14mm), streifen(80mm, 14mm)),
)
#v(2mm)
#text(size: 7pt)[Projekt Windkanal, Teilprojekt Turbine (BETA). Lizenz CC BY-SA 4.0. Allgemeines Warnzeichen nach ISO 7010 W001.
Dieses Schild ersetzt keine Schutzeinrichtung und keine Unterweisung.]
