// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"use strict";
// Zweisprachige Oberfläche / bilingual interface.
//
// Alle sichtbaren Texte stehen hier, einmal deutsch und einmal
// englisch. Statische Texte im HTML tragen data-t="schluessel", alles
// andere holt sich den Text mit t("schluessel").
//
// Meldungen aus dem Messrechner (Abbruchgründe, Warnungen) kommen
// bereits zweisprachig über die Schnittstelle, als {de, en}; sie
// stehen in messrechner/texte.py und nicht hier, damit es keine zweite
// Tabelle gibt, die veralten kann.

const TEXTE = {
  titel: ["Windkanal Messrechner", "Wind tunnel measurement computer"],
  untertitel: ["Messrechner", "Measurement computer"],
  beta_titel: ["BETA", "BETA"],
  beta_hinweis: [
    "Beta: gerechnet und geprüft, aber noch nicht vollständig gebaut und gemessen. Siehe RELEASE_CHECK.md.",
    "Beta: computed and checked, but not yet fully built and measured. See RELEASE_CHECK.md."],
  sprache: ["Sprache", "Language"],
  // Kopf und Knöpfe
  btn_start: ["Messreihe starten", "Start run"],
  btn_stopp: ["Abbrechen", "Abort"],
  btn_notaus: ["Ventilator sperren", "Lock out fan"],
  kopf_phase: ["Phase", "Phase"],
  kopf_punkte: ["Punkte", "Points"],
  kopf_betrieb: ["Betrieb", "Mode"],
  // Reiter
  tab_live: ["Live", "Live"],
  tab_polare: ["Polare", "Polar"],
  tab_ablauf: ["Ablauf", "Sequence"],
  tab_nachlauf: ["Nachlauf", "Wake"],
  tab_vergleich: ["Vergleich", "Comparison"],
  tab_kalibrierung: ["Kalibrierung", "Calibration"],
  tab_optimierer: ["Optimierer", "Optimiser"],
  // Live
  h_stroemung: ["Strömung", "Flow"],
  h_kraefte: ["Kräfte", "Forces"],
  h_modell: ["Modell", "Model"],
  h_ueberwachung: ["Überwachung", "Monitoring"],
  hinweis_balken: [
    "Der Balken zeigt den Anteil am Messbereich der Zelle. Ab 80 Prozent wird abgebrochen.",
    "The bar shows the fraction of the load cell's range in use. Above 80 percent the run is aborted."],
  geschwindigkeit: ["Geschwindigkeit", "Velocity"],
  staudruck: ["Staudruck", "Dynamic pressure"],
  reynoldszahl: ["Reynoldszahl", "Reynolds number"],
  sollwert: ["Sollwert", "Set point"],
  gasvorgabe: ["Gasvorgabe", "Throttle"],
  zustand_ventilator: ["Zustand Ventilator", "Fan state"],
  anstellwinkel: ["Anstellwinkel", "Angle of attack"],
  zweig: ["Zweig", "Branch"],
  traverse: ["Traverse", "Traverse"],
  grad: ["Grad", "degrees"],
  zelle_auftrieb_1: ["Auftrieb Zelle 1", "Lift cell 1"],
  zelle_auftrieb_2: ["Auftrieb Zelle 2", "Lift cell 2"],
  zelle_widerstand: ["Widerstand", "Drag"],
  gehaeusedruck: ["Gehäusedruck", "Housing pressure"],
  gehaeusedruck_soll: ["Soll −5 bis −50", "target −5 to −50"],
  beruehrung: ["Berührung", "Contact"],
  anschlag: ["Anschlag", "End stop"],
  fenster: ["Fenster", "Window"],
  ja: ["ja", "yes"],
  nein: ["nein", "no"],
  offen: ["offen", "open"],
  zu: ["zu", "closed"],
  simulation: ["Simulation", "Simulation"],
  messung: ["Messung", "Measurement"],
  m_beruehrung: ["Berührung erkannt: Modell liegt an der Wand an",
                 "Contact detected: the model touches the wall"],
  m_anschlag: ["Anschlag erreicht: Waage am Weganschlag",
               "End stop reached: balance against its travel stop"],
  m_fenster: ["Fenster offen: Start gesperrt", "Window open: start blocked"],
  m_abbruch: ["Abbruch: ", "Aborted: "],
  // Polare
  h_cl_alpha: ["c<sub>l</sub> über α", "c<sub>l</sub> versus α"],
  h_cd_cl: ["c<sub>d</sub> über c<sub>l</sub>", "c<sub>d</sub> versus c<sub>l</sub>"],
  h_cm_alpha: ["c<sub>m,c/4</sub> über α", "c<sub>m,c/4</sub> versus α"],
  h_punkte: ["Punkte", "Points"],
  hinweg: ["Hinweg", "Up sweep"],
  rueckweg: ["Rückweg", "Down sweep"],
  achse_alpha: ["α in Grad", "α in degrees"],
  sp_quelle_cd: ["Quelle c_d", "c_d source"],
  sp_flags: ["Flags", "Flags"],
  // Ablauf
  h_wo_steht: ["Wo steht die Anlage", "Where the rig stands"],
  h_einstellen: ["Messreihe einstellen", "Run settings"],
  h_warnungen: ["Warnungen", "Warnings"],
  keine: ["keine", "none"],
  f_profil: ["Profil (NACA 4 Ziffern)", "Airfoil (NACA 4 digits)"],
  f_kennung: ["Kennung", "Label"],
  f_re: ["Reynoldszahl", "Reynolds number"],
  f_alpha_von: ["α von", "α from"],
  f_alpha_bis: ["α bis", "α to"],
  f_schritt: ["Schritt", "Step"],
  f_mittelung: ["Mittelung s", "Averaging s"],
  f_zeitraffer: ["Zeitraffer", "Time lapse"],
  f_zeitraffer_hinweis: ["1 = Echtzeit, 0 = so schnell wie möglich",
                         "1 = real time, 0 = as fast as possible"],
  f_beide_zweige: ["Hin- und Rückweg", "Up and down sweep"],
  ph_nullpunkt: ["Nullpunkt", "Zero"],
  ph_anfahren: ["Anfahren", "Spin up"],
  ph_winkel: ["Winkel anfahren", "Set angle"],
  ph_einschwingen: ["Einschwingen", "Settle"],
  ph_mitteln: ["Mitteln", "Average"],
  ph_traversieren: ["Traversieren", "Traverse"],
  ph_naechster: ["nächster Winkel", "next angle"],
  ph_herunterfahren: ["Herunterfahren", "Spin down"],
  ph_fertig: ["fertig", "done"],
  noch: ["noch", "remaining"],
  start_abgelehnt: ["Start abgelehnt: ", "Start refused: "],
  // Nachlauf
  h_nachlauf: ["Totaldruck im Nachlauf", "Total pressure in the wake"],
  hinweis_nachlauf: [
    "Die farbige Fläche ist der Impulsverlust. Ihr Integral ist der Widerstand (Jones).",
    "The shaded area is the momentum deficit. Its integral is the drag (Jones method)."],
  achse_y: ["y quer zur Strömung in mm", "y across the flow in mm"],
  q_frei: ["q der freien Strömung", "q of the free stream"],
  cd_nachlauf: ["c_d aus Nachlauf", "c_d from the wake"],
  cd_waage: ["c_d aus Waage", "c_d from the balance"],
  unterschied: ["Unterschied", "Difference"],
  kein_profil: ["noch kein Profil gefahren", "no wake traverse yet"],
  keine_daten: ["noch keine Daten", "no data yet"],
  // Vergleich
  h_vergleich: ["Messung gegen Rechnung", "Measurement versus computation"],
  mit_korrektur: ["Wandkorrektur anwenden", "Apply wall correction"],
  btn_vergleich: ["Rechnung holen", "Fetch computation"],
  gemessen: ["gemessen", "measured"],
  rechnung: ["Rechnung", "computation"],
  keine_rechnung: ["Noch keine Rechnung geholt.", "No computation fetched yet."],
  mittlere_abweichung: ["Mittlere Abweichung", "Mean deviation"],
  prozent_in_cl: ["Prozent in c_l.", "percent in c_l."],
  // Kalibrierung
  h_kal_ablauf: ["Ablauf der Kalibrierung", "Calibration procedure"],
  h_kal_stand: ["Zuletzt gültige Kalibrierung", "Last valid calibration"],
  hinweis_kal: [
    "Die Kalibrierung braucht Hardware und kommt in Etappe M2. Die Schritte stehen hier, damit die Reihenfolge klar ist.",
    "Calibration needs hardware and belongs to stage M2. The steps are listed so the order is clear."],
  kennung: ["Kennung", "Label"],
  hinweis: ["Hinweis", "Note"],
  kal_keine: ["Werkseinstellung (noch nicht kalibriert)",
              "factory setting (not calibrated yet)"],
  kal_hinweis: [
    "Ohne Kalibrierung gilt die Einheitsmatrix. Die Beiwerte sind dann richtig skaliert, aber nicht entkoppelt.",
    "Without calibration the identity matrix applies: coefficients are scaled correctly but not decoupled."],
  kal_1: ["Waage frei hängend, Ventilator aus, 10 min warmlaufen lassen.",
          "Balance hanging free, fan off, warm up for 10 min."],
  kal_2: ["Nullpunkt mitteln (30 s) und Drift notieren. Grenze 5 mN in 10 min.",
          "Average the zero for 30 s and note the drift. Limit 5 mN in 10 min."],
  kal_3: ["Kalibrierkreuz (Teil 122) aufstecken, Wasserwaage prüfen.",
          "Fit the calibration cross (part 122), check it with a spirit level."],
  kal_4: ["Auftrieb: Gewichte 0, 20, 50, 100, 200, 100, 50, 20, 0 g auflegen. Hysterese ablesen.",
          "Lift: apply 0, 20, 50, 100, 200, 100, 50, 20, 0 g. Read the hysteresis."],
  kal_5: ["Widerstand: dieselbe Reihe über die Umlenkrolle in x.",
          "Drag: the same series in x, over the pulley."],
  kal_6: ["Moment: Gewicht auf dem Hebelarm ±40 mm, beide Richtungen.",
          "Moment: weight on the ±40 mm lever arm, both directions."],
  kal_7: ["Übersprechen: reine Auftriebslast auflegen, Widerstandsachse ablesen (Ziel unter 1 %).",
          "Cross talk: apply pure lift, read the drag axis (target below 1 %)."],
  kal_8: ["Matrix aus den drei Reihen bestimmen und speichern; Kennung ist der SHA256 der Datei.",
          "Derive the matrix from the three series and save it; the label is the file's SHA256."],
  kal_9: ["Gegenprobe mit einer unbekannten Last; Abweichung muss unter 0,5 % liegen.",
          "Cross check with an unknown load; the deviation must stay below 0.5 %."],
  // Optimierer
  h_messreihen: ["Gemessene Messreihen", "Recorded runs"],
  hinweis_stammbaum: [
    "Der Stammbaum entsteht, sobald der Optimierer Profile erzeugt: jede Messreihe nennt ihre Eltern.",
    "The family tree appears once the optimiser generates airfoils: every run names its parents."],
  sp_messreihe: ["Messreihe", "Run"],
  sp_zustand: ["Zustand", "State"],
  vollstaendig: ["vollständig", "complete"],
  unvollstaendig: ["unvollständig", "incomplete"],
};

let SPRACHE = (localStorage.getItem("sprache")
  || (navigator.language || "de").slice(0, 2).toLowerCase());
if (SPRACHE !== "en") SPRACHE = "de";

function t(schluessel) {
  const e = TEXTE[schluessel];
  if (!e) return schluessel;              // fehlender Text soll auffallen
  return SPRACHE === "en" ? e[1] : e[0];
}

/** Meldung des Messrechners: {de, en} oder einfacher Text. */
function tm(m) {
  if (m === null || m === undefined) return "";
  if (typeof m === "string") return m;
  return m[SPRACHE] || m.de || "";
}

function setzeSprache(s) {
  SPRACHE = s === "en" ? "en" : "de";
  localStorage.setItem("sprache", SPRACHE);
  document.documentElement.lang = SPRACHE;
  uebersetzeStatisch();
  document.querySelectorAll("#sprachwahl button").forEach(b =>
    b.classList.toggle("aktiv", b.dataset.sprache === SPRACHE));
  if (typeof neuzeichnen === "function") neuzeichnen();
}

/** Alle Texte mit data-t ersetzen, Platzhalter mit data-t-ph. */
function uebersetzeStatisch() {
  document.querySelectorAll("[data-t]").forEach(e => {
    e.innerHTML = t(e.dataset.t);
  });
  document.querySelectorAll("[data-t-title]").forEach(e => {
    e.title = t(e.dataset.tTitle);
  });
  document.title = t("titel");
}
