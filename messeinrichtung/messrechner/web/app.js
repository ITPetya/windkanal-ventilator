// SPDX-License-Identifier: MIT
// SPDX-FileCopyrightText: 2026 windkanal-ventilator contributors
"use strict";
// Oberfläche des Messrechners. Kein Framework, keine Bibliothek aus dem
// Netz: alles, was hier gezeichnet wird, ist handgeschriebenes SVG.

// Phase -> Textschluessel (die Texte stehen in texte.js)
const PHASEN = [
  ["nullpunkt_vor", "ph_nullpunkt"], ["anfahren", "ph_anfahren"],
  ["winkel", "ph_winkel"], ["einschwingen", "ph_einschwingen"],
  ["mitteln", "ph_mitteln"], ["traversieren", "ph_traversieren"],
  ["naechster", "ph_naechster"], ["herunterfahren", "ph_herunterfahren"],
  ["nullpunkt_nach", "ph_nullpunkt"], ["fertig", "ph_fertig"]];

const ZELLEN = [
  ["zelle_auftrieb_1", 4.9], ["zelle_auftrieb_2", 4.9], ["zelle_widerstand", 0.98]];

let zustand = {}, vergleich = null;

const $ = (s) => document.querySelector(s);
const el = (t, attr, inhalt) => {
  const e = document.createElementNS("http://www.w3.org/2000/svg", t);
  for (const k in (attr || {})) e.setAttribute(k, attr[k]);
  if (inhalt !== undefined) e.textContent = inhalt;
  return e;
};
const zahl = (v, n) => (v === null || v === undefined || Number.isNaN(v))
  ? "–" : Number(v).toFixed(n === undefined ? 2 : n);
// Tausenderpunkte nach der gewaehlten Sprache
const gross = (v) => v ? Math.round(v).toLocaleString(SPRACHE) : "–";

// ------------------------------------------------------------- Diagramme
function diagramm(ziel, reihen, xl, yl, opt) {
  opt = opt || {};
  const b = 560, h = 300, l = 54, r = 14, o = 12, u = 40;
  const alle = reihen.flatMap(s => s.punkte);
  const ziel_el = typeof ziel === "string" ? $(ziel) : ziel;
  ziel_el.innerHTML = "";
  const svg = el("svg", {viewBox: `0 0 ${b} ${h}`});
  if (!alle.length) {
    svg.appendChild(el("text", {x: b / 2, y: h / 2, fill: "#9aa8b6",
      "text-anchor": "middle", "font-size": "13"}, t("keine_daten")));
    ziel_el.appendChild(svg); return;
  }
  let x0 = Math.min(...alle.map(p => p[0])), x1 = Math.max(...alle.map(p => p[0]));
  let y0 = Math.min(...alle.map(p => p[1])), y1 = Math.max(...alle.map(p => p[1]));
  if (opt.x0 !== undefined) x0 = Math.min(x0, opt.x0);
  if (opt.y0 !== undefined) y0 = Math.min(y0, opt.y0);
  const dx = (x1 - x0) || 1, dy = (y1 - y0) || 1;
  x0 -= dx * 0.05; x1 += dx * 0.05; y0 -= dy * 0.08; y1 += dy * 0.08;
  const fx = v => l + (v - x0) / (x1 - x0) * (b - l - r);
  const fy = v => h - u - (v - y0) / (y1 - y0) * (h - u - o);
  const gitter = (von, bis, f, waagerecht) => {
    const n = 5, s = (bis - von) / n;
    for (let i = 0; i <= n; i++) {
      const w = von + i * s, p = f(w);
      svg.appendChild(el("line", waagerecht
        ? {x1: l, x2: b - r, y1: p, y2: p, stroke: "#2a3542"}
        : {x1: p, x2: p, y1: o, y2: h - u, stroke: "#2a3542"}));
      svg.appendChild(el("text", waagerecht
        ? {x: l - 6, y: p + 4, "text-anchor": "end", fill: "#9aa8b6", "font-size": "11"}
        : {x: p, y: h - u + 15, "text-anchor": "middle", fill: "#9aa8b6", "font-size": "11"},
        Math.abs(w) < 1e-9 ? "0" : w.toFixed(Math.abs(bis - von) < 1 ? 3 : 1)));
    }
  };
  gitter(x0, x1, fx, false); gitter(y0, y1, fy, true);
  svg.appendChild(el("text", {x: (b + l) / 2, y: h - 6, "text-anchor": "middle",
    fill: "#9aa8b6", "font-size": "12"}, xl));
  svg.appendChild(el("text", {x: 14, y: h / 2, "text-anchor": "middle",
    fill: "#9aa8b6", "font-size": "12",
    transform: `rotate(-90 14 ${h / 2})`}, yl));
  reihen.forEach(s => {
    if (!s.punkte.length) return;
    const d = s.punkte.map((p, i) => (i ? "L" : "M") + fx(p[0]) + " " + fy(p[1])).join(" ");
    svg.appendChild(el("path", {d, fill: "none", stroke: s.farbe,
      "stroke-width": s.dick || 1.8,
      "stroke-dasharray": s.strich || "none", opacity: s.opak || 1}));
    if (s.marken !== false) s.punkte.forEach(p => svg.appendChild(
      el("circle", {cx: fx(p[0]), cy: fy(p[1]), r: 2.6, fill: s.farbe})));
  });
  let lx = l + 8;
  reihen.forEach(s => {
    svg.appendChild(el("rect", {x: lx, y: o + 2, width: 12, height: 3, fill: s.farbe}));
    const t = el("text", {x: lx + 16, y: o + 8, fill: "#9aa8b6", "font-size": "11"}, s.name);
    svg.appendChild(t); lx += 20 + s.name.length * 6.2;
  });
  ziel_el.appendChild(svg);
}

function flaechendiagramm(ziel, y, q, qinf) {
  const b = 620, h = 320, l = 58, r = 14, o = 12, u = 42;
  const ziel_el = $(ziel); ziel_el.innerHTML = "";
  const svg = el("svg", {viewBox: `0 0 ${b} ${h}`});
  if (!y || !y.length) {
    svg.appendChild(el("text", {x: b / 2, y: h / 2, fill: "#9aa8b6",
      "text-anchor": "middle", "font-size": "13"}, t("kein_profil")));
    ziel_el.appendChild(svg); return;
  }
  const x0 = Math.min(...y), x1 = Math.max(...y);
  const y1 = Math.max(qinf, ...q) * 1.05, y0 = 0;
  const fx = v => l + (v - x0) / (x1 - x0) * (b - l - r);
  const fy = v => h - u - (v - y0) / (y1 - y0) * (h - u - o);
  for (let i = 0; i <= 5; i++) {
    const w = y0 + i * (y1 - y0) / 5;
    svg.appendChild(el("line", {x1: l, x2: b - r, y1: fy(w), y2: fy(w), stroke: "#2a3542"}));
    svg.appendChild(el("text", {x: l - 6, y: fy(w) + 4, "text-anchor": "end",
      fill: "#9aa8b6", "font-size": "11"}, w.toFixed(0)));
  }
  const oben = y.map((v, i) => `${fx(v)} ${fy(qinf)}`);
  const unten = y.map((v, i) => `${fx(v)} ${fy(q[i])}`).reverse();
  svg.appendChild(el("path", {d: "M" + oben.join(" L") + " L" + unten.join(" L") + " Z",
    fill: "#d8584a", opacity: 0.35}));
  svg.appendChild(el("path", {d: "M" + y.map((v, i) => `${fx(v)} ${fy(q[i])}`).join(" L"),
    fill: "none", stroke: "#8ec2f0", "stroke-width": 2}));
  svg.appendChild(el("line", {x1: l, x2: b - r, y1: fy(qinf), y2: fy(qinf),
    stroke: "#4ea172", "stroke-dasharray": "5 4"}));
  svg.appendChild(el("text", {x: b - r - 4, y: fy(qinf) - 5, "text-anchor": "end",
    fill: "#4ea172", "font-size": "11"}, t("q_frei")));
  svg.appendChild(el("text", {x: (b + l) / 2, y: h - 8, "text-anchor": "middle",
    fill: "#9aa8b6", "font-size": "12"}, t("achse_y")));
  ziel_el.appendChild(svg);
}

// ----------------------------------------------------------------- Anzeige
function zeichneLive(z) {
  const k = z.knoten || {}, v = z.ventilator || {};
  $("#stroemung").innerHTML = [
    [t("geschwindigkeit"), zahl(z.v_m_s, 2) + " m/s"],
    [t("staudruck"), zahl(z.q_pa, 1) + " Pa"],
    [t("reynoldszahl"), gross(z.re_ist)],
    [t("sollwert"), gross(z.re_soll)],
    [t("gasvorgabe"), zahl(z.gas_pct, 1) + " %"],
    [t("zustand_ventilator"), v.state || "–"],
  ].map(([a, b]) => `<span>${a}</span><span>${b}</span>`).join("");

  const letzte = (z.punkte || []).slice(-1)[0];
  const roh = letzte ? [letzte.roh.zelle_y1_n, letzte.roh.zelle_y2_n,
    letzte.roh.zelle_x_n] : [0, 0, 0];
  $("#kraefte").innerHTML = '<div class="balken">' + ZELLEN.map((c, i) => {
    const anteil = Math.min(1, Math.abs(roh[i]) / c[1]);
    const klasse = anteil > 0.8 ? "schlecht" : anteil > 0.6 ? "warn" : "";
    return `<div class="zeile"><span class="name">${t(c[0])}</span>
      <span class="spur"><span class="fuell ${klasse}" style="width:${(anteil * 100).toFixed(1)}%"></span>
      <span class="marke" style="left:80%"></span></span>
      <span class="zahl">${(roh[i] * 1000).toFixed(1)} mN</span></div>`;
  }).join("") + "</div>";

  $("#modell").innerHTML = [
    [t("anstellwinkel"), zahl(k.alpha_ist_grad, 2) + " " + t("grad")],
    [t("zweig"), z.zweig || "–"],
    [t("traverse"), zahl(k.y_traverse_mm, 1) + " mm"],
    ["c_l", letzte ? zahl(letzte.cl, 3) : "–"],
    ["c_d", letzte ? zahl(letzte.cd, 4) : "–"],
    ["c_m", letzte ? zahl(letzte.cm_c4, 4) : "–"],
  ].map(([a, b]) => `<span>${a}</span><span>${b}</span>`).join("");

  const meldungen = [];
  if (k.beruehrung) meldungen.push(t("m_beruehrung"));
  if (k.anschlag) meldungen.push(t("m_anschlag"));
  if (k.fenster_offen) meldungen.push(t("m_fenster"));
  // Abbruchgrund kommt zweisprachig aus dem Messrechner
  if (z.fehler) meldungen.push(t("m_abbruch") + tm(z.fehler_texte || z.fehler));
  const dp = k.gehaeuse_dp_pa;
  const dpok = dp !== undefined && dp >= -50 && dp <= -5;
  $("#alarm").innerHTML =
    meldungen.map(m => `<div class="rot">${m}</div>`).join("") +
    `<div class="werte">
      <span>${t("gehaeusedruck")}</span><span><span class="ampel ${dpok ? "gut" : "schlecht"}"></span>${zahl(dp, 1)} Pa (${t("gehaeusedruck_soll")})</span>
      <span>${t("beruehrung")}</span><span><span class="ampel ${k.beruehrung ? "schlecht" : "gut"}"></span>${k.beruehrung ? t("ja") : t("nein")}</span>
      <span>${t("anschlag")}</span><span><span class="ampel ${k.anschlag ? "schlecht" : "gut"}"></span>${k.anschlag ? t("ja") : t("nein")}</span>
      <span>${t("fenster")}</span><span><span class="ampel ${k.fenster_offen ? "schlecht" : "gut"}"></span>${k.fenster_offen ? t("offen") : t("zu")}</span>
      <span>${t("kopf_betrieb")}</span><span>${z.simulation ? `<span class="sim">${t("simulation")}</span>` : t("messung")}</span>
    </div>`;
}

function zeichnePolare(z) {
  const p = z.punkte || [];
  const auf = p.filter(q => q.zweig === "auf"), ab = p.filter(q => q.zweig === "ab");
  const r = (menge, fx, fy, name, farbe, strich) =>
    ({name, farbe, strich, punkte: menge.map(q => [fx(q), fy(q)])});
  const a = q => q.alpha_korr_grad !== undefined ? q.alpha_korr_grad : q.alpha_soll_grad;
  diagramm("#d-cl-alpha", [
    r(auf, a, q => q.cl, t("hinweg"), "#4a90d9"),
    r(ab, a, q => q.cl, t("rueckweg"), "#d8a13a", "5 4")], t("achse_alpha"), "c_l");
  diagramm("#d-cd-cl", [
    r(auf, q => q.cd, q => q.cl, t("hinweg"), "#4a90d9"),
    r(ab, q => q.cd, q => q.cl, t("rueckweg"), "#d8a13a", "5 4")], "c_d", "c_l", {x0: 0});
  diagramm("#d-cm-alpha", [
    r(auf, a, q => q.cm_c4, t("hinweg"), "#4a90d9"),
    r(ab, a, q => q.cm_c4, t("rueckweg"), "#d8a13a", "5 4")], t("achse_alpha"), "c_m");

  $("#punkttabelle").innerHTML = "<table><thead><tr>" +
    ["α", t("zweig"), "c_l", "c_d", "c_m", "u(c_l)", t("sp_quelle_cd"), "Re", t("sp_flags")]
      .map(h => `<th>${h}</th>`).join("") + "</tr></thead><tbody>" +
    p.slice().reverse().map(q => `<tr>
      <td>${zahl(q.alpha_soll_grad, 1)}</td><td>${q.zweig}</td>
      <td>${zahl(q.cl, 3)}</td><td>${zahl(q.cd, 4)}</td><td>${zahl(q.cm_c4, 4)}</td>
      <td>${zahl(q.u_cl, 4)}</td><td>${q.cd_quelle}</td>
      <td>${gross(q.re)}</td>
      <td>${(q.flags || []).join(" ") || "–"}</td></tr>`).join("") +
    "</tbody></table>";
}

function zeichneAblauf(z) {
  $("#kette").innerHTML = PHASEN.map(([k, schluessel]) => {
    const an = z.phase === k;
    return `<div class="kasten ${an ? "an" : ""}">${t(schluessel)}</div>`;
  }).join("");
  const rest = z.rest_s !== null && z.rest_s !== undefined
    ? `, ${t("noch")} ${zahl(z.rest_s, 1)} s` : "";
  $("#ablauftext").textContent =
    `${tm(z.meldung_texte || z.meldung)}${rest}  |  ${t("kopf_punkte")} ${z.anzahl || 0}` +
    (z.fortschritt ? `  |  ${Math.round(z.fortschritt * 100)} %` : "");
  $("#warnungen").innerHTML = (z.warnungen || []).map(w => `<li>${tm(w)}</li>`).join("")
    || `<li>${t("keine")}</li>`;
}

function zeichneNachlauf(z) {
  const n = z.nachlauf;
  flaechendiagramm("#d-nachlauf", n ? n.y_mm : null, n ? n.q_pa : null,
    n ? n.q_inf_pa : 0);
  const letzte = (z.punkte || []).filter(p => p.cd_nachlauf).slice(-1)[0];
  $("#nachlaufwerte").innerHTML = letzte ? [
    ["α", zahl(letzte.alpha_soll_grad, 1) + " " + t("grad")],
    [t("cd_nachlauf"), zahl(letzte.cd_nachlauf, 4)],
    [t("cd_waage"), zahl(letzte.cd_waage, 4)],
    [t("unterschied"), zahl(100 * (letzte.cd_waage - letzte.cd_nachlauf) /
      Math.max(1e-9, letzte.cd_nachlauf), 1) + " %"],
  ].map(([a, b]) => `<span>${a}</span><span>${b}</span>`).join("") : "";
}

function zeichneVergleich(z) {
  const mit = $("#mit-korrektur").checked;
  const p = z.punkte || [];
  const gem = p.filter(q => q.zweig === "auf").map(q => [
    mit ? q.alpha_korr_grad : q.alpha_soll_grad, mit ? q.cl : q.cl_unkorrigiert]);
  const reihen = [{name: t("gemessen"), farbe: "#4a90d9", punkte: gem}];
  if (vergleich) reihen.push({name: t("rechnung") + " (" + vergleich.quelle + ")",
    farbe: "#4ea172", strich: "6 4", marken: false,
    punkte: vergleich.punkte.map(q => [q.alpha, q.cl])});
  diagramm("#d-vergleich", reihen, t("achse_alpha"), "c_l");
  let text = vergleich ? tm(vergleich.hinweis_texte || vergleich.hinweis)
    : t("keine_rechnung");
  if (vergleich && gem.length) {
    let summe = 0, n = 0;
    gem.forEach(([a, cl]) => {
      const r = vergleich.punkte.reduce((best, q) =>
        Math.abs(q.alpha - a) < Math.abs(best.alpha - a) ? q : best, vergleich.punkte[0]);
      if (Math.abs(r.alpha - a) < 0.6 && Math.abs(r.cl) > 0.05) {
        summe += Math.abs(cl - r.cl) / Math.abs(r.cl); n++;
      }
    });
    if (n) text = `${t("mittlere_abweichung")} ${(100 * summe / n).toFixed(1)} ${t("prozent_in_cl")} ` + text;
  }
  $("#vergleichstext").textContent = text;
}

const KALSCHRITTE = ["kal_1", "kal_2", "kal_3", "kal_4", "kal_5",
  "kal_6", "kal_7", "kal_8", "kal_9"];

function zeichneKalibrierung(z) {
  $("#kalschritte").innerHTML = KALSCHRITTE.map(s => `<li>${t(s)}</li>`).join("");
  $("#kalstand").innerHTML = [
    [t("kennung"), t("kal_keine")],
    [t("hinweis"), t("kal_hinweis")],
  ].map(([a, b]) => `<span>${a}</span><span>${b}</span>`).join("");
}

async function zeichneMessreihen() {
  const l = await (await fetch("/api/messreihen")).json();
  $("#messreihen").innerHTML = "<table><thead><tr>" +
    [t("sp_messreihe"), t("f_profil"), t("kopf_punkte"), t("kopf_betrieb"),
     t("sp_zustand")].map(h => `<th>${h}</th>`).join("") +
    "</tr></thead><tbody>" + l.map(m => `<tr>
      <td>${m.id}</td><td>${m.profil || "–"}</td><td>${m.punkte}</td>
      <td>${m.simulation ? t("simulation") : t("messung")}</td>
      <td>${m.unvollstaendig ? t("unvollstaendig") : t("vollstaendig")}</td></tr>`).join("") +
    "</tbody></table>";
}

function zeichneKopf(z) {
  const v = z.ventilator || {};
  if (z.version) $("#beta").textContent = "BETA " + z.version.replace("-beta", "");
  const phase = (PHASEN.find(([k]) => k === z.phase) || [null, null])[1];
  $("#kopfwerte").innerHTML = [
    [t("kopf_phase"), phase ? t(phase) : (z.phase || "–")],
    ["v", zahl(z.v_m_s, 1) + " m/s"],
    ["Re", z.re_ist ? Math.round(z.re_ist / 1000) + "k" : "–"],
    ["q", zahl(z.q_pa, 0) + " Pa"], [t("gasvorgabe"), zahl(z.gas_pct, 1) + " %"],
    [t("kopf_punkte"), String(z.anzahl || 0)],
  ].map(([a, b]) => `<div><b>${b}</b><span>${a}</span></div>`).join("") +
    (z.simulation ? `<div><b class="sim">SIM</b><span>${t("kopf_betrieb")}</span></div>` : "");
}

function neuzeichnen() {
  if (zustand && Object.keys(zustand).length) alles(zustand);
  if ($("#tab-optimierer").classList.contains("aktiv")) zeichneMessreihen();
}

function alles(z) {
  zustand = z;
  zeichneKopf(z); zeichneLive(z); zeichnePolare(z); zeichneAblauf(z);
  zeichneNachlauf(z); zeichneVergleich(z); zeichneKalibrierung(z);
}

// -------------------------------------------------------------- Bedienung
document.querySelectorAll("#reiter button").forEach(b => b.onclick = () => {
  document.querySelectorAll("#reiter button").forEach(x => x.classList.remove("aktiv"));
  document.querySelectorAll(".tab").forEach(x => x.classList.remove("aktiv"));
  b.classList.add("aktiv");
  $("#tab-" + b.dataset.tab).classList.add("aktiv");
  if (b.dataset.tab === "optimierer") zeichneMessreihen();
});

$("#btn-start").onclick = async () => {
  const f = new FormData($("#einstellungen"));
  const w = {}; f.forEach((v, k) => w[k] = v);
  w.beide_zweige = $("#einstellungen [name=beide_zweige]").checked;
  const a = await fetch("/api/start", {method: "POST", body: JSON.stringify(w)});
  const j = await a.json();
  if (!j.ok) alert(t("start_abgelehnt") + tm(j.fehler_texte || j.fehler || t("keine")));
};
$("#btn-stopp").onclick = () => fetch("/api/stopp", {method: "POST"});
$("#btn-notaus").onclick = () => fetch("/api/notaus", {method: "POST"});
$("#mit-korrektur").onchange = () => zeichneVergleich(zustand);
$("#btn-vergleich").onclick = async () => {
  const f = new FormData($("#einstellungen"));
  const a = await fetch(`/api/vergleich?profil=${f.get("profil")}&re=${f.get("re_soll")}`);
  vergleich = await a.json();
  zeichneVergleich(zustand);
};

document.querySelectorAll("#sprachwahl button").forEach(b =>
  b.onclick = () => setzeSprache(b.dataset.sprache));
setzeSprache(SPRACHE);

const strom = new EventSource("/api/strom");
strom.onmessage = e => alles(JSON.parse(e.data));
fetch("/api/zustand").then(r => r.json()).then(alles);
