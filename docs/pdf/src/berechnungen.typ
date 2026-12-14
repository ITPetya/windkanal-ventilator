// Berechnungsdokumentation Windkanal-Ventilator
// Vorlage: liest alle Zahlen aus daten.json (erzeugt von scripts/berechnungen.py).
// Nicht von Hand Zahlen eintragen - die Vorlage enthaelt nur Form und Gestaltung.

#let d = json("daten.json")
#let m(s) = eval(s, mode: "math")
#let md(s) = math.equation(block: false, math.display(eval(s, mode: "math")))
#let ok-farbe = rgb("#1b7a3a")
#let nok-farbe = rgb("#b3261e")
#let rand = luma(170)

#set document(
  title: "Berechnungsdokumentation Windkanal-Ventilator, Rev. " + str(d.revision),
  author: "Projekt Windkanal (automatisch erzeugt)",
  keywords: ("params:" + d.params_hash, "rev:" + str(d.revision), "commit:" + d.commit),
)
#set text(lang: "de", size: 9.5pt)
#set par(justify: true, leading: 0.55em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(below: 0.9em, text(size: 15pt, it))
#show heading.where(level: 2): it => block(above: 1.1em, below: 0.6em, text(size: 11pt, it))

#let kopfzeile = [
  #set text(size: 7.5pt, fill: luma(80))
  #grid(columns: (1fr, auto), [Berechnungsdokumentation Windkanal-Ventilator], [#d.revision_label])
  #v(-4pt) #line(length: 100%, stroke: 0.4pt + rand)
]
#let fusszeile = context [
  #set text(size: 7.5pt, fill: luma(80))
  #line(length: 100%, stroke: 0.4pt + rand) #v(-4pt)
  #grid(columns: (1fr, 1fr, 1fr, auto),
    [Rev. #d.revision · Commit #raw(d.commit_text)],
    [Erzeugt #d.datum],
    [Parameter #raw(d.params_hash)],
    [Seite #counter(page).display() / #counter(page).final().first()])
]
#set page(paper: "a4", margin: (x: 2cm, top: 2.2cm, bottom: 2.2cm), header: kopfzeile, footer: fusszeile)

// ---------------------------------------------------------------- Bausteine
#let tab(kopf, zeilen, gross: false) = {
  set text(size: if gross { 8.5pt } else { 7.6pt })
  set par(justify: false)
  table(
    columns: kopf.len(),
    stroke: (x, y) => (bottom: if y == 0 { 0.7pt } else { 0.3pt + rand }),
    inset: (x: 4pt, y: 3pt),
    fill: (x, y) => if y == 0 { luma(235) },
    table.header(..kopf.map(k => strong(k))),
    ..zeilen.flatten().map(z => {
      if z == "NEIN" { text(fill: nok-farbe, strong(z)) } else { z }
    }),
  )
}

#let annahme-box(text-, grund) = block(
  width: 100%, fill: rgb("#fff4d6"), stroke: (left: 2.5pt + rgb("#e0a400")), inset: (x: 6pt, y: 4pt), above: 4pt, below: 4pt,
)[#set text(size: 8.5pt); *ANNAHME:* #text- #h(0.4em) _Begruendung:_ #grund]

#let zeile(name, inhalt) = (text(size: 8.5pt, fill: luma(70), strong(name)), inhalt)

#let nachweis(n) = block(width: 100%, breakable: true, stroke: 0.5pt + rand, radius: 2pt, inset: 7pt, above: 10pt, below: 10pt)[
  #block(below: 6pt, text(size: 10pt, strong[Nachweis #n.nr: #n.titel]))
  #grid(columns: (2.2cm, 1fr), row-gutter: 6pt, column-gutter: 6pt,
    ..zeile("Aufgabe", n.aufgabe),
    ..zeile("gegeben", {
      set text(size: 8pt)
      set par(justify: false)
      table(columns: (auto, auto, auto, 1fr), stroke: none, inset: (x: 3pt, y: 1.5pt),
        ..n.gegeben.map(g => (m(g.at(0)), "= " + g.at(1), g.at(2), text(fill: luma(90), g.at(3)))).flatten())
    }),
    ..zeile("gesucht", n.gesucht),
    ..zeile("Formel", [
      #for f in n.formel [#md(f) \ ]
      #if n.quelle != "" { text(size: 8pt, fill: luma(90))[Quelle: #n.quelle] }
    ]),
    ..zeile("Einsetzen", [#for e in n.einsetzen [#md(e) \ ]]),
    ..zeile("Ergebnis", box(fill: luma(240), inset: (x: 5pt, y: 4pt), radius: 2pt, md(n.ergebnis))),
    ..zeile("Bewertung", [
      #if n.ok == true { text(fill: ok-farbe, strong[✓ erfuellt]) }
      #if n.ok == false { text(fill: nok-farbe, strong[✗ NICHT erfuellt]) }
      #if n.ok == none { text(fill: luma(90))[(informativ)] }
      #if n.grenzwert != "" and n.grenzwert != "-" { [ – Grenzwert: ] + n.grenzwert + [. ] }
      #n.bewertung
    ]),
  )
  #for a in n.annahmen { annahme-box(a.text, a.grund) }
]

#let diagramm(dg) = {
  let qs = dg.curve.map(c => c.q)
  let qmax = calc.max(..qs) * 1.02
  let pmax = 400.0
  let w = 14cm
  let h = 7cm
  let px(q) = w * (q / qmax)
  let py(p) = h * (1 - calc.max(calc.min(p, pmax * 1.05), -20) / pmax)
  let linie(pts, farbe, dash: none) = place(curve(stroke: (paint: farbe, thickness: 1.2pt, dash: dash),
    curve.move((px(pts.at(0).at(0)), py(pts.at(0).at(1)))),
    ..pts.slice(1).map(p => curve.line((px(p.at(0)), py(p.at(1)))))))
  figure(caption: [Ventilatorkennlinie bei Nenndrehzahl (durchgezogen dick: gueltiger Bereich) und Anlagenkennlinien.],
    box(width: w + 1.6cm, height: h + 1.2cm, inset: (left: 1.2cm, bottom: 0.9cm), {
      // Raster und Achsen
      for p in range(0, 401, step: 50) {
        place(dx: 0pt, dy: py(p), line(length: w, stroke: 0.3pt + luma(215)))
        place(dx: -1.0cm, dy: py(p) - 4pt, box(width: 0.85cm, align(right, text(size: 7pt, str(p)))))
      }
      for i in range(0, 8) {
        let q = i * 0.05
        if q <= qmax {
          place(dx: px(q), dy: 0pt, line(length: h, angle: 90deg, stroke: 0.3pt + luma(215)))
          place(dx: px(q) - 0.5cm, dy: h + 3pt, box(width: 1cm, align(center, text(size: 7pt, str(calc.round(q, digits: 2)).replace(".", ",")))))
        }
      }
      place(dx: 0pt, dy: 0pt, rect(width: w, height: h, stroke: 0.6pt))
      place(dx: w / 2 - 1.5cm, dy: h + 0.45cm, text(size: 8pt)[$Q$ in m³/s])
      place(dx: -1.15cm, dy: -0.45cm, text(size: 8pt)[$Delta p_t$ in Pa])
      place(box(width: w, height: h, clip: true, {
        linie(dg.curve.map(c => (c.q, c.dp)), luma(150))
        linie(dg.curve.filter(c => c.valid).map(c => (c.q, c.dp)), rgb("#1f5fa8"))
        linie(dg.anlage.vorgabe, rgb("#d07a00"))
        linie(dg.anlage.kanal, rgb("#b3261e"), dash: "dashed")
        linie(dg.anlage.frei, rgb("#1b7a3a"), dash: "dotted")
      }))
      place(dx: w - 5.2cm, dy: 6pt, block(fill: white, inset: 4pt, stroke: 0.3pt + rand, text(size: 7pt)[
        #text(fill: rgb("#1f5fa8"))[━] Ventilator #d.auslegung.n 1/min \
        #text(fill: rgb("#d07a00"))[━] Kanal, Vorgabe #d.auslegung.dp Pa bei #d.auslegung.q m³/s \
        #text(fill: rgb("#b3261e"))[┅] Kanal, abgeschaetzt (Kap. 2) \
        #text(fill: rgb("#1b7a3a"))[┈] ohne Kanal (Einlaufschutz + Austritt)]))
    }))
}

#let block-render(b) = {
  if b.typ == "text" {
    if b.titel != none { block(above: 8pt, below: 3pt, strong(b.titel)) }
    par(b.text)
  } else if b.typ == "tabelle" {
    block(above: 10pt, below: 3pt, breakable: false, text(size: 9pt, strong(b.titel)))
    tab(b.kopf, b.zeilen)
    if b.fuss != none { block(above: 3pt, below: 8pt, text(size: 8pt, fill: luma(60), b.fuss)) }
  } else if b.typ == "annahme" {
    annahme-box(b.text, b.grund)
  } else if b.typ == "nachweis" {
    nachweis(b)
  } else if b.typ == "diagramm" {
    diagramm(d.diagramm)
  }
}

// ---------------------------------------------------------------- Titelseite
#let alle = d.kapitel.map(k => k.bloecke.filter(b => b.typ == "nachweis")).flatten()
#let nok = alle.filter(b => b.ok == false)
#page(header: none)[
  #v(3cm)
  #text(size: 24pt, weight: "bold")[Berechnungsdokumentation]
  #v(2pt)
  #text(size: 15pt)[Projekt Windkanal – Turbine: Axialventilator für einen kleinen saugenden Windkanal (Kanal Ø150)]
  #v(2pt)
  #text(size: 10pt)[Status BETA · Lizenz CC BY-SA 4.0 (Konstruktion, Dokumentation), MIT (Software)]
  #v(1.2cm)
  #text(size: 12pt)[#d.revision_label]
  #v(1cm)
  #table(columns: (5cm, 1fr), stroke: none, inset: 4pt,
    [Auslegungspunkt], [$Q$ = #str(d.auslegung.q).replace(".", ",") m³/s, $Delta p_t$ = #d.auslegung.dp Pa, $n$ = #d.auslegung.n 1/min],
    [Revision], [#d.revision],
    [Commit (Grundstand)], [#raw(d.commit_text)],
    [Erzeugt am], [#d.datum],
    [Kennung Parameterdatei], [#raw(d.params_hash) (SHA-256 über params/\*.py)],
    [Nachweise], [#alle.len(), davon #nok.len() nicht erfüllt],
    [Prüfskript], [#d.ok_n / #d.n_checks bestanden],
  )
  #v(1cm)
  #set text(size: 8.5pt)
  Dieses Dokument wird bei jedem Gesamtlauf (`scripts/generate_all.py`) aus der Parameterdatei `params/` und den
  Auslegungsfunktionen neu erzeugt (`scripts/berechnungen.py`, Vorlage `docs/pdf/src/berechnungen.typ`).
  Keine Zahl ist von Hand eingetragen. `scripts/pruefe_berechnungen.py` prüft, dass die Kennung der
  Parameterdatei im PDF mit der aktuellen übereinstimmt. Der Commit ist der Stand, auf dem die Erzeugung
  lief; „+ Aenderungen" heißt: params/ oder scripts/ hatten nicht eingecheckte Änderungen (das PDF kann seinen
  eigenen Commit nicht kennen). Maßgebend für die Zuordnung ist die Kennung der Parameterdatei.

  Jeder Nachweis folgt dem Schema Aufgabe – gegeben – gesucht – Formel (mit Quelle) – Einsetzen – Ergebnis –
  Bewertung. Annahmen sind gelb markiert und in Kapitel 16 gesammelt. Handrechnungen, keine FEM/CFD.
]

#outline(depth: 1, indent: auto)

// ---------------------------------------------------------------- Kapitel
#for k in d.kapitel {
  pagebreak(weak: true)
  heading(level: 1, k.titel)
  if k.einleitung != "" { par(k.einleitung) }
  for b in k.bloecke { block-render(b) }
}

// ---------------------------------------------------------------- Verzeichnisse
#pagebreak(weak: true)
#heading(level: 1, numbering: none)[Formelzeichen]
#tab(("Zeichen", "Bedeutung", "Einheit"), d.symbole, gross: true)
Indizes: 1 Rotoreintritt, 2 Rotoraustritt / Leitradeintritt, 3 Leitradaustritt; N Nabe, Sp Spitze, K Kanal Ø150, M Messstrecke.

#pagebreak(weak: true)
#heading(level: 1, numbering: none)[Quellen]
#set text(size: 8.5pt)
#for q in d.quellen [
  #block(below: 5pt, grid(columns: (3.4cm, 1fr), strong("[" + q.at(0) + "]"), par(justify: false, q.at(1))))
]
