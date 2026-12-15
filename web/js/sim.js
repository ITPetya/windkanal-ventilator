/* ---------------------------------------------------------------------
 * Tab "Simulation" - Auslegungsrechnung, KEINE CFD.
 *
 * Daten: assets/simulation.json (scripts/export_simulation.py, laeuft mit
 * generate_all.py). Die Ventilatorkennlinie liegt bei Nenndrehzahl als
 * Tabelle ueber der Lieferzahl phi = Q/Q_Auslegung vor; andere Drehzahlen
 * ueber die Affinitaetsgesetze Q ~ n, Dp ~ n^2, P ~ n^3. Die
 * Anlagenkennlinien sind quadratisch, der Betriebspunkt liegt daher fuer
 * jede Drehzahl bei derselben Lieferzahl.
 * ------------------------------------------------------------------- */

const ROTATING = /^(02_|03_|04_|05_|00_motor_glocke)/;
const HOUSING = /^(01_|06[A-D]?_|09_|14_|15_|16_|17_|00_containment|00_gummihaut|31_|32_)/;
// Austrittsdiffusor (Rev. 7) zaehlt, wenn die Teile des Stroemungswegs sichtbar sind
const DIFFUSOR_IDS = ["34_anschlussring", "35_austrittsdiffusor_vorn", "36_austrittsdiffusor_hinten",
  "00_manschette_austritt"];
const VIEW_NAME = { alle: "Alles", kanal: "Windkanal", mess: "Messeinrichtung", turbine: "Turbine" };

export function initSimulation(ctx) {
  const { THREE, scene, getParts, onFrame, getView, isShown, getKinematik, setPose, clearPose, showAll } = ctx;
  const $ = (id) => document.getElementById(id);

  let D = null;           // simulation.json
  let n = 5500;           // 1/min
  let sys = "kanal";      // Anlage, aus der Ansicht abgeleitet (null: keine Turbine)
  let station = 1;        // 0 Nabe, 1 Mitte, 2 Spitze
  let spin = true, particlesOn = false;
  let measured = [];      // {n, q, dp, p}
  let rotorAngle = 0;
  let active = false;     // erst nach dem ersten Oeffnen des Tabs drehen/stroemen

  fetch("assets/simulation.json").then((r) => r.json()).then((d) => {
    D = d;
    n = D.design.n;
    $("simN").value = n;
    $("simSlow").textContent = `1:${D.view_slowdown}`;
    buildParticles();
    syncSystem(true);
  }).catch((e) => {
    console.error(e);
    $("simBanner").textContent = "Simulationsdaten fehlen (scripts/export_simulation.py ausfuehren).";
  });

  /* ---------------- Anlage aus der Ansicht ---------------- */

  // Alles = mit Kanal, Turbine = ohne Kanal (Einlaufschutz); Windkanal und
  // Messeinrichtung allein haben keine Turbine. "+ Austrittsdiffusor", wenn
  // Anschlussring, Diffusor vorn/hinten und Manschette sichtbar sind.
  function diffusorShown() {
    const ps = getParts();
    return DIFFUSOR_IDS.every((id) => { const p = ps.find((q) => q.meta.id === id); return p && isShown(p); });
  }
  function simSystem() {
    const v = getView();
    const base = v.system === "alle" ? "kanal" : v.system === "turbine" ? "frei" : null;
    if (!base) return null;
    return diffusorShown() ? `${base}_diffusor` : base;
  }
  function syncSystem(force) {
    const next = simSystem();
    if (next === sys && !force) return;
    sys = next;
    const v = getView();
    $("simNoTurbine").hidden = !!sys;
    $("simTurbine").hidden = !sys;
    if (!sys) {
      for (const p of getParts()) if (p.meta.rotating ?? ROTATING.test(p.meta.id)) p.group.rotation.z = 0;
      if (points) points.visible = false;
      $("simVariant").innerHTML = `Ansicht „${VIEW_NAME[v.system]}“: keine Turbine, keine Kennlinie.`;
      return;
    }
    if (points) points.visible = particlesOn;
    const lbl = D && D.systems[sys] ? D.systems[sys].label : sys;
    $("simVariant").innerHTML = `Gerechnet: <b>${lbl}</b><br><span class="hint">aus der Ansicht „${VIEW_NAME[v.system]}“` +
      `${sys.endsWith("_diffusor") ? "; Austrittsdiffusor eingeblendet" : "; Austrittsdiffusor ausgeblendet oder nicht vorhanden"}` +
      ` (Teileliste: 34, 35, 36, Manschette)</span>`;
    if (D) { buildMarks(); update(); }
  }
  $("simToAll").addEventListener("click", () => showAll());

  /* ---------------- Polare der Messeinrichtung ---------------- */

  // Wie im Messbetrieb: Anstellwinkel in Schritten von -10 bis +20 Grad, je
  // Punkt kurzer Halt, dazwischen faehrt die Traverse einmal durch den Nachlauf.
  const T_MOVE = 0.7, T_HOLD = 0.35, T_SWEEP = 1.6, T_BACK = 1.6;
  let polarT = 0, polarPosed = false;
  function messShown() {
    const v = getView();
    if (!(v.system === "mess" || (v.system === "alle" && v.variant === "messeinrichtung"))) return false;
    const K = getKinematik();
    if (!K) return false;
    const ps = getParts();
    return K.modell.parts.some((id) => { const p = ps.find((q) => q.meta.id === id); return p && isShown(p); });
  }
  function polarState(t) {
    const K = getKinematik(), A = K.alpha;
    const al = [];
    for (let a = A.start; a <= A.end + 1e-9; a += A.step) al.push(a);
    const per = T_MOVE + T_HOLD + T_SWEEP + T_HOLD;
    const total = T_BACK + (al.length - 1) * per + T_HOLD + T_SWEEP + T_HOLD;
    t %= total;
    const sm = (x) => { x = Math.min(Math.max(x, 0), 1); return x * x * (3 - 2 * x); };
    const sweep = (x, dir) => dir * K.traverse.range_deg * (2 * sm(x) - 1);
    // Rueckfahrt von +20 nach -10, dann Punkt 0 mit Traversenfahrt
    if (t < T_BACK) return { alpha: al[al.length - 1] + (al[0] - al[al.length - 1]) * sm(t / T_BACK), trav: -K.traverse.range_deg, idx: 0, phase: "fahren" };
    t -= T_BACK;
    for (let i = 0; i < al.length; i++) {
      const dir = i % 2 === 0 ? 1 : -1;
      if (i > 0) {
        if (t < T_MOVE) return { alpha: al[i - 1] + (al[i] - al[i - 1]) * sm(t / T_MOVE), trav: -dir * K.traverse.range_deg, idx: i, phase: "fahren" };
        t -= T_MOVE;
      }
      if (t < T_HOLD) return { alpha: al[i], trav: -dir * K.traverse.range_deg, idx: i, phase: "messen" };
      t -= T_HOLD;
      if (t < T_SWEEP) return { alpha: al[i], trav: sweep(t / T_SWEEP, dir), idx: i, phase: "Nachlauf" };
      t -= T_SWEEP;
      if (t < T_HOLD) return { alpha: al[i], trav: dir * K.traverse.range_deg, idx: i, phase: "messen" };
      t -= T_HOLD;
    }
    return { alpha: al[al.length - 1], trav: K.traverse.range_deg, idx: al.length - 1, phase: "messen" };
  }
  function applyPolar(st) {
    const K = getKinematik(), d2r = Math.PI / 180;
    const a = -st.alpha * d2r;
    for (const id of K.modell.parts) setPose(id, K.modell.pivot, K.modell.axis, a);
    for (const id of K.schnecke.parts) setPose(id, K.schnecke.pivot, K.schnecke.axis, a * K.schnecke.ratio);
    for (const id of K.traverse.parts) setPose(id, K.traverse.pivot, K.traverse.axis, st.trav * d2r);
    polarPosed = true;
    const fa = st.alpha.toLocaleString("de-DE", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
    $("simAlpha").textContent = `α = ${fa}° · Punkt ${st.idx + 1}/16 · ${st.phase === "Nachlauf" ? "Traverse im Nachlauf" : st.phase}`;
  }
  function resetPolar() {
    if (!polarPosed) return;
    const K = getKinematik();
    for (const id of [...K.modell.parts, ...K.schnecke.parts, ...K.traverse.parts]) clearPose(id);
    polarPosed = false;
    $("simAlpha").textContent = "α = 0,0° (Nullstellung)";
  }

  /* ---------------- Modell ---------------- */

  function curveAt(phi, key) {
    const c = D.curve;
    if (phi <= c[0].phi) return c[0][key];
    for (let i = 1; i < c.length; i++) {
      if (phi <= c[i].phi) {
        const f = (phi - c[i - 1].phi) / (c[i].phi - c[i - 1].phi);
        return c[i - 1][key] + f * (c[i][key] - c[i - 1][key]);
      }
    }
    return c[c.length - 1][key];
  }
  const validAt = (phi) => D.valid_phi && phi >= D.valid_phi[0] - 1e-9 && phi <= D.valid_phi[1] + 1e-9;

  function shaftPower(phi, nn) {
    const k = nn / D.design.n;
    const q = phi * D.design.q * k;
    const w = curveAt(phi, "w") * k * k;
    return D.design.rho * q * w + D.power.p_kuehl_design_w * k * k + D.power.p_radseite_design_w * k * k * k;
  }

  function motor(nn, pShaft, rMot) {
    const M = D.motor;
    const kt = 60 / (2 * Math.PI * M.kv);
    const omega = nn * 2 * Math.PI / 60;
    const torque = omega > 0 ? pShaft / omega : 0;
    const i = nn > 0 ? torque / kt + M.i0 : 0;
    const r = (rMot ?? M.r_motor) + M.r_regler + M.r_leitung;
    const u = nn / M.kv + i * r;
    return { i, u, duty: u / M.u_supply };
  }

  function point(nn, phi) {
    const k = nn / D.design.n;
    const q = phi * D.design.q * k;
    const dp = curveAt(phi, "dp") * k * k;
    const eta_s = curveAt(phi, "eta_stufe");
    const pShaft = shaftPower(phi, nn);
    const E = D.eta;
    const pDc = pShaft / (E.motor * E.regler);
    const pAc = pDc / E.netzteil;
    const pFluid = Math.max(0, q * dp);
    const m = motor(nn, pShaft);
    const st = D.stations[1];
    const W1 = Math.hypot(st.ca1 * phi * k, st.U * k);
    return {
      q, dp, eta_s, pShaft, pDc, pAc, pFluid, ...m,
      etaVent: pShaft > 0 ? pFluid / pShaft : 0, etaDc: pDc > 0 ? pFluid / pDc : 0,
      etaAc: pAc > 0 ? pFluid / pAc : 0,
      v_test: q / D.design.test_section_m2,
      u_tip: Math.PI * D.design.tip_d_mm / 1000 * nn / 60,
      re_mid: W1 * st.chord_mm / 1000 / D.design.nu,
      valid: validAt(phi),
    };
  }

  /* ---------------- Regler-Marken (Grenzen) ---------------- */

  function marks() {
    const L = D.limits;
    return [
      { n: L.n_nominal, label: "Nenn", cls: "mk-nom" },
      { n: L.n_overspeed, label: "1,2×", cls: "mk-over" },
      { n: L.n_voltage[sys], label: "U-Grenze", cls: "mk-volt" },
    ];
  }
  function buildMarks() {
    const box = $("simMarks");
    box.innerHTML = "";
    const max = Number($("simN").max);
    for (const m of marks()) {
      const el = document.createElement("span");
      el.className = `mk ${m.cls}`;
      const p = Math.min(m.n / max, 1);
      el.style.left = `calc(${(p * 100).toFixed(2)}% + ${(10 - 20 * p).toFixed(1)}px)`;
      el.title = `${m.label}: ${Math.round(m.n)} 1/min`;
      el.textContent = m.n > max ? `${m.label} ${Math.round(m.n).toLocaleString("de-DE")} ▸` : m.label;
      if (m.n > max) { el.style.left = "auto"; el.style.right = "0"; el.style.transform = "none"; el.style.top = "18px"; }
      box.appendChild(el);
    }
  }

  /* ---------------- Diagramm ---------------- */

  function setupCanvas(cv) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = cv.clientWidth, h = cv.clientHeight;
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {
      cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
    }
    const g = cv.getContext("2d");
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, w, h);
    return { g, w, h };
  }

  function drawChart(op) {
    const cv = $("simChart");
    const { g, w, h } = setupCanvas(cv);
    const pad = { l: 44, r: 10, t: 12, b: 30 };
    const L = D.limits;
    const qM = Math.max(0.45, D.design.q * 1.5 * Math.max(n, D.design.n) / D.design.n);
    const dpM = Math.max(450, 1.15 * Math.max(...D.curve.map((c) => c.dp)) * Math.max(1, (n / D.design.n) ** 2));
    const X = (q) => pad.l + (q / qM) * (w - pad.l - pad.r);
    const Y = (dp) => h - pad.b - (dp / dpM) * (h - pad.t - pad.b);

    // Achsen und Gitter
    g.font = "11px system-ui, sans-serif";
    g.strokeStyle = "#2d3540"; g.fillStyle = "#9aa4b2"; g.lineWidth = 1;
    for (let dp = 0; dp <= dpM; dp += 100) {
      g.beginPath(); g.moveTo(pad.l, Y(dp)); g.lineTo(w - pad.r, Y(dp)); g.stroke();
      g.fillText(String(dp), 6, Y(dp) + 4);
    }
    for (let q = 0; q <= qM + 1e-9; q += 0.1) {
      g.beginPath(); g.moveTo(X(q), pad.t); g.lineTo(X(q), h - pad.b); g.stroke();
      g.fillText(q.toFixed(1), X(q) - 8, h - pad.b + 14);
    }
    g.fillText("Δp_t / Pa", 6, pad.t - 1 + 0);
    g.fillText("Q / m³/s", w - pad.r - 52, h - 4);

    // Ventilatorkennlinie bei Drehzahl nn (gueltig durchgezogen, sonst gestrichelt)
    const fan = (nn, color, width, labelText) => {
      const k = nn / D.design.n;
      let prevValid = null;
      g.lineWidth = width; g.strokeStyle = color;
      for (let i = 1; i < D.curve.length; i++) {
        const a = D.curve[i - 1], b = D.curve[i];
        if (b.dp < -20 && a.dp < -20) continue;
        const v = a.valid && b.valid;
        if (v !== prevValid) g.setLineDash(v ? [] : [4, 4]);
        prevValid = v;
        g.beginPath();
        g.moveTo(X(a.q * k), Y(Math.max(0, a.dp) * k * k));
        g.lineTo(X(b.q * k), Y(Math.max(0, b.dp) * k * k));
        g.stroke();
      }
      g.setLineDash([]);
      if (labelText) {
        const top = D.curve.reduce((m, c) => (c.dp > m.dp ? c : m), D.curve[0]);
        g.fillStyle = color;
        g.fillText(labelText, X(top.q * k) + 4, Y(top.dp * k * k) - 4);
      }
    };
    fan(L.n_overspeed, "rgba(255,120,120,0.55)", 1, "1,2×");
    if (L.n_voltage[sys] < L.n_slider_max * 1.3) fan(L.n_voltage[sys], "rgba(255,180,84,0.45)", 1, "");
    fan(L.n_nominal, "rgba(154,164,178,0.55)", 1, "Nenn");
    if (n > 0) fan(n, "#5bb6ff", 2.4, "");

    // Anlagenkennlinie
    const S = D.systems[sys];
    g.strokeStyle = "#ffb454"; g.lineWidth = 2; g.beginPath();
    for (let i = 0; i <= 60; i++) {
      const q = (qM * i) / 60;
      const dp = sysDp(q);
      if (i === 0) g.moveTo(X(q), Y(dp)); else g.lineTo(X(q), Y(Math.min(dp, dpM)));
    }
    g.stroke();
    g.fillStyle = "#ffb454";
    g.fillText(S.label, X(qM * 0.55), Y(Math.min(sysDp(qM * 0.55), dpM * 0.95)) - 8);

    // Messpunkte (CSV)
    for (const m of measured) {
      g.fillStyle = "#e6e6e6"; g.strokeStyle = "#11151a"; g.lineWidth = 1;
      g.beginPath(); g.arc(X(m.q), Y(m.dp), 3.5, 0, 2 * Math.PI); g.fill(); g.stroke();
    }

    // Betriebspunkt
    if (n > 0) {
      g.fillStyle = op.valid ? "#7dff9a" : "#ff6b6b";
      g.beginPath(); g.arc(X(op.q), Y(op.dp), 6, 0, 2 * Math.PI); g.fill();
      g.strokeStyle = "#11151a"; g.lineWidth = 2; g.stroke();
    }
  }

  // Anlagenkennlinie aus der Tabelle (quadratisch interpoliert ueber Q)
  function sysDp(q) {
    const S = D.systems[sys];
    const qs = S.q, dps = S.dp;
    if (q <= qs[0]) return dps[0] * (q / qs[0]) ** 2;
    for (let i = 1; i < qs.length; i++) {
      if (q <= qs[i]) {
        const f = (q - qs[i - 1]) / (qs[i] - qs[i - 1]);
        return dps[i - 1] + f * (dps[i] - dps[i - 1]);
      }
    }
    const last = qs.length - 1;
    return dps[last] * (q / qs[last]) ** 2;
  }

  /* ---------------- Kennwerte ---------------- */

  const fmt = (v, d = 0) => (Number.isFinite(v) ? v.toLocaleString("de-DE", { minimumFractionDigits: d, maximumFractionDigits: d }) : "–");

  function kpis(op) {
    const L = D.limits;
    const warnN = n > L.n_nominal + 1;
    const warnU = op.duty > D.motor.duty_max;
    const rows = [
      ["Volumenstrom", `${fmt(op.q, 3)} m³/s`, `${fmt(op.q * 1000, 0)} l/s`],
      ["Druck Δp_t", `${fmt(op.dp, 0)} Pa`, op.valid ? "im Gültigkeitsbereich" : "außerhalb Gültigkeit"],
      ["Messstrecke 100×100", `${fmt(op.v_test, 1)} m/s`, sys.startsWith("kanal") ? "mittlere Geschwindigkeit" : "nur mit Kanal"],
      ["Wellenleistung", `${fmt(op.pShaft, 0)} W`, `η_Stufe ${fmt(op.eta_s, 3)}, η_Vent ${fmt(op.etaVent, 3)}`],
      ["Elektr. Leistung DC", `${fmt(op.pDc, 0)} W`, `Netz ${fmt(op.pAc, 0)} W · η_DC ${fmt(op.etaDc, 3)}, η_AC ${fmt(op.etaAc, 3)}`],
      ["Strom Motor", `${fmt(op.i, 1)} A`, `Dauer ${D.motor.i_cont} A`],
      ["Klemmenspannung", `${fmt(op.u, 1)} V`, `Aussteuerung ${fmt(op.duty * 100, 0)} % (max ${fmt(D.motor.duty_max * 100, 0)} %)`, warnU],
      ["Blattspitze u", `${fmt(op.u_tip, 1)} m/s`, `n = ${fmt(n, 0)} 1/min`, warnN],
      ["Re Mittelschnitt", `${fmt(op.re_mid / 1000, 0)}·10³`, "W₁ · Sehne / ν"],
    ];
    $("simKpis").innerHTML = rows.map(([k, v, s, warn]) =>
      `<div class="kpi${warn ? " warn" : ""}"><span class="k">${k}</span><span class="v">${v}</span><span class="s">${s}</span></div>`).join("");
    const st = [];
    if (n > L.n_overspeed + 1) st.push("über 1,2-facher Nenndrehzahl");
    else if (n > L.n_nominal + 1) st.push("über Nenndrehzahl: nur im freigeschalteten Prüfmodus");
    if (warnU) st.push("Spannungsgrenze überschritten: Drehzahl ist mit 24 V nicht erreichbar");
    $("simState").textContent = st.join(" · ");
  }

  /* ---------------- Geschwindigkeitsdreiecke ---------------- */

  function drawTriangles(phi) {
    const cv = $("simTri");
    const { g, w, h } = setupCanvas(cv);
    const s = D.stations[station];
    const k = n / D.design.n;
    const U = s.U * k, ca1 = s.ca1 * phi * k, ca2 = s.ca2 * phi * k;
    const tanB2 = (s.U - s.dCu) / s.ca2;
    const cu2 = U - ca2 * tanB2;
    const b1 = Math.atan2(U, ca1) * 180 / Math.PI, b2 = Math.atan2(U - cu2, ca2) * 180 / Math.PI;
    const inc = b1 - s.beta1;
    const vmax = Math.max(s.U * Math.max(k, 0.2), 1) * 1.15;
    const sc = Math.min((w / 2 - 30) / vmax, (h - 40) / Math.max(ca1, ca2, 1));
    const arrow = (x0, y0, x1, y1, color, label, dash) => {
      g.strokeStyle = color; g.fillStyle = color; g.lineWidth = 2; g.setLineDash(dash ? [5, 4] : []);
      g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); g.setLineDash([]);
      const a = Math.atan2(y1 - y0, x1 - x0);
      g.beginPath(); g.moveTo(x1, y1);
      g.lineTo(x1 - 8 * Math.cos(a - 0.4), y1 - 8 * Math.sin(a - 0.4));
      g.lineTo(x1 - 8 * Math.cos(a + 0.4), y1 - 8 * Math.sin(a + 0.4)); g.closePath(); g.fill();
      if (label) g.fillText(label, (x0 + x1) / 2 + 4, (y0 + y1) / 2 - 4);
    };
    g.font = "11px system-ui, sans-serif";
    // Eintritt (links) und Austritt (rechts); Axialrichtung nach unten, Umfang nach rechts
    const tri = (ox, ca, cu, title, sub) => {
      const oy = 22;
      g.fillStyle = "#9aa4b2"; g.fillText(title, ox - 20, 12);
      arrow(ox, oy, ox + cu * sc, oy + ca * sc, "#ffb454", "C");            // absolut
      arrow(ox + U * sc, oy, ox + cu * sc, oy + ca * sc, "#5bb6ff", "W");   // relativ
      arrow(ox, oy, ox + U * sc, oy, "#9aa4b2", "U", true);                 // Umfang
      g.fillStyle = "#9aa4b2"; g.fillText(sub, ox - 20, h - 6);
    };
    tri(20, ca1, 0, "Eintritt", `β₁ ${fmt(b1, 1)}° · i ${inc >= 0 ? "+" : ""}${fmt(inc, 1)}°`);
    tri(w / 2 + 10, ca2, cu2, "Austritt", `β₂ ${fmt(b2, 1)}° · c_u2 ${fmt(cu2, 1)} m/s`);
    $("simTriInfo").textContent =
      `${s.name} r = ${fmt(s.r_mm, 1)} mm: U ${fmt(U, 1)} m/s, c_a1 ${fmt(ca1, 1)}, c_a2 ${fmt(ca2, 1)} m/s, ` +
      `W₂/W₁ ${fmt(Math.hypot(ca2, U - cu2) / Math.max(Math.hypot(ca1, U), 1e-9), 2)} (de Haller), ` +
      `Schaufelwinkel κ₁ ${fmt(s.kappa1, 1)}° / κ₂ ${fmt(s.kappa2, 1)}° (gegen die Achse)`;
  }

  /* ---------------- 3D: Laufrad und Partikel ---------------- */

  const N_P = 700;
  let points = null, pState = null;
  const CMAX = 40; // m/s, Farbskala 0..CMAX

  function colormap(t, out) {
    // blau -> cyan -> gruen -> gelb -> rot
    t = Math.min(Math.max(t, 0), 1);
    const stops = [[0.15, 0.25, 0.9], [0.1, 0.8, 0.95], [0.25, 0.85, 0.35], [0.98, 0.85, 0.2], [0.95, 0.25, 0.2]];
    const x = t * (stops.length - 1), i = Math.min(Math.floor(x), stops.length - 2), f = x - i;
    for (let c = 0; c < 3; c++) out[c] = stops[i][c] + f * (stops[i + 1][c] - stops[i][c]);
    return out;
  }

  function buildParticles() {
    const G = D.geometry;
    const pos = new Float32Array(N_P * 3), col = new Float32Array(N_P * 3);
    pState = [];
    for (let i = 0; i < N_P; i++) {
      pState.push({ s: Math.random(), th: Math.random() * 2 * Math.PI, z: G.z_inlet + Math.random() * (G.z_outlet - G.z_inlet) });
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    points = new THREE.Points(geo, new THREE.PointsMaterial({ size: 3.2, vertexColors: true, sizeAttenuation: true, depthWrite: false }));
    points.visible = false;
    points.renderOrder = 20;
    scene.add(points);
    const bar = $("simScale");
    bar.style.background = `linear-gradient(90deg, ${[0, 0.25, 0.5, 0.75, 1].map((t) => {
      const c = colormap(t, [0, 0, 0]); return `rgb(${c.map((v) => Math.round(v * 255)).join(",")})`;
    }).join(",")})`;
    $("simScaleMax").textContent = `${CMAX} m/s`;
  }

  // Nabenkontur (vereinfacht): Spinner waechst bis zur Nabe, Heckkegel laeuft aus
  function rInner(z) {
    const G = D.geometry, rh = G.r_hub_mm, [z0, z1] = G.z_hub;
    const sp = D.geometry.z_rotor - 25;           // Spinnerbasis etwa an der Nabenvorderkante
    if (z < z0 || z > z1) return 0;
    if (z < sp) return rh * Math.sqrt(Math.max(0, (z - z0) / (sp - z0)));
    const tail = z1 - 60;
    if (z > tail) return rh * Math.max(0, 1 - (z - tail) / 60);
    return rh;
  }

  function updateParticles(dt, phi) {
    const G = D.geometry, k = n / D.design.n, slow = D.view_slowdown;
    const R = G.r_duct_mm;
    const q = phi * D.design.q * k;
    const pos = points.geometry.attributes.position.array, col = points.geometry.attributes.color.array;
    const c = [0, 0, 0];
    const st = D.stations;
    for (let i = 0; i < N_P; i++) {
      const p = pState[i];
      const ri = rInner(p.z);
      const r = Math.sqrt(ri * ri + p.s * (R * R - ri * ri)) * 0.985;
      const area = Math.PI * (R * R - ri * ri) * 1e-6;
      const ca = q / area;                                  // m/s
      let cu = 0;
      if (p.z > G.z_rotor && p.z < G.z_stator) {
        const fr = Math.min(Math.max((r - st[0].r_mm) / (st[2].r_mm - st[0].r_mm), 0), 1);
        const pick = (key) => (fr < 0.5 ? st[0][key] + 2 * fr * (st[1][key] - st[0][key]) : st[1][key] + (2 * fr - 1) * (st[2][key] - st[1][key]));
        const tanB2 = (pick("U") - pick("dCu")) / pick("ca2");
        cu = pick("U") * k - pick("ca2") * phi * k * tanB2;
      }
      p.z += (ca * 1000 / slow) * dt;
      p.th += (cu * 1000 / slow) / Math.max(r, 1) * dt;
      if (p.z > G.z_outlet) { p.z = G.z_inlet; p.s = Math.random(); p.th = Math.random() * 2 * Math.PI; }
      pos[3 * i] = r * Math.cos(p.th); pos[3 * i + 1] = r * Math.sin(p.th); pos[3 * i + 2] = p.z;
      colormap(Math.hypot(ca, cu) / CMAX, c);
      col[3 * i] = c[0]; col[3 * i + 1] = c[1]; col[3 * i + 2] = c[2];
    }
    points.geometry.attributes.position.needsUpdate = true;
    points.geometry.attributes.color.needsUpdate = true;
  }

  function setHousingTransparent(on) {
    for (const p of getParts()) {
      if (!HOUSING.test(p.meta.id)) continue;
      for (const m of p.meshes) {
        m.material.transparent = on;
        m.material.opacity = on ? 0.22 : 1.0;
        m.material.depthWrite = !on;
        m.material.needsUpdate = true;
      }
    }
  }

  let last = performance.now();
  onFrame(() => {
    const now = performance.now();
    const dt = Math.min((now - last) / 1000, 0.1);
    last = now;
    if (!active) return;
    const showPolar = messShown();
    $("simPolar").hidden = !showPolar;
    if (showPolar && $("simPolarRun").checked) { polarT += dt; applyPolar(polarState(polarT)); }
    else resetPolar();
    if (!D) return;
    syncSystem(false);
    if (!sys) return;
    const phi = D.systems[sys].phi_op;
    if (spin && n > 0) {
      rotorAngle += (n / 60) * 2 * Math.PI / D.view_slowdown * dt;
      for (const p of getParts()) if (p.meta.rotating ?? ROTATING.test(p.meta.id)) p.group.rotation.z = rotorAngle;
    }
    if (particlesOn && points) updateParticles(dt, phi);
  });

  /* ---------------- CSV-Import ---------------- */

  function parseCsv(text) {
    const lines = text.split(/\r?\n/).map((l) => l.trim()).filter((l) => l && !l.startsWith("#"));
    if (!lines.length) return [];
    const sep = lines[0].includes(";") ? ";" : (lines[0].split(",").length >= 3 ? "," : /\s+/);
    const num = (s) => Number(String(s).replace(",", "."));
    let start = 0, idx = { n: 0, q: 1, dp: 2, p: 3 };
    const head = lines[0].split(sep).map((h) => h.toLowerCase());
    if (head.some((h) => Number.isNaN(num(h)))) {
      start = 1;
      const find = (re, d) => { const i = head.findIndex((h) => re.test(h)); return i >= 0 ? i : d; };
      idx = { n: find(/^n|drehz|rpm/, 0), q: find(/^q|volum|m3|l\/s/, 1), dp: find(/dp|druck|pa/, 2), p: find(/^p(?!a)|leist|w$/, 3) };
    }
    const lps = /l\/s/.test(lines[0].toLowerCase());
    const out = [];
    for (const l of lines.slice(start)) {
      const c = l.split(sep);
      const row = { n: num(c[idx.n]), q: num(c[idx.q]) / (lps ? 1000 : 1), dp: num(c[idx.dp]), p: num(c[idx.p]) };
      if ([row.n, row.q, row.dp].every(Number.isFinite) && row.n > 0) out.push(row);
    }
    return out;
  }

  function phiFor(nn, q) { return q / (D.design.q * nn / D.design.n); }

  function compareTable() {
    if (!measured.length) { $("simCsvOut").innerHTML = ""; return; }
    let html = "<table><tr><th>n</th><th>Q</th><th>Δp gem.</th><th>Δp ber.</th><th>Abw.</th><th>P gem.</th><th>P_DC ber.</th><th>Abw.</th></tr>";
    for (const m of measured) {
      const phi = phiFor(m.n, m.q);
      const k = m.n / D.design.n;
      const dpM = curveAt(phi, "dp") * k * k;
      const pM = shaftPower(phi, m.n) / (D.eta.motor * D.eta.regler);
      const dev = (a, b) => (Math.abs(b) > 1e-6 ? `${fmt(((a - b) / b) * 100, 1)} %` : "–");
      html += `<tr${validAt(phi) ? "" : ' class="out"'}><td>${fmt(m.n)}</td><td>${fmt(m.q, 3)}</td><td>${fmt(m.dp)}</td>` +
        `<td>${fmt(dpM)}</td><td>${dev(m.dp, dpM)}</td><td>${fmt(m.p)}</td><td>${fmt(pM)}</td><td>${Number.isFinite(m.p) ? dev(m.p, pM) : "–"}</td></tr>`;
    }
    html += "</table><p class=\"hint\">Abweichung = (gemessen − berechnet) / berechnet, je Punkt bei seiner eigenen Drehzahl. " +
      "Leistung gegen die elektrische DC-Leistung am Motor. Grau: außerhalb des Gültigkeitsbereichs.</p>";
    $("simCsvOut").innerHTML = html;
  }

  $("simCsv").addEventListener("change", async (ev) => {
    const f = ev.target.files[0];
    if (!f) return;
    measured = parseCsv(await f.text());
    $("simCsvInfo").textContent = measured.length ? `${measured.length} Messpunkte aus ${f.name}` : "Keine gültigen Zeilen gefunden.";
    update();
  });
  $("simCsvClear").addEventListener("click", () => { measured = []; $("simCsv").value = ""; $("simCsvInfo").textContent = ""; update(); });

  /* ---------------- Bedienung ---------------- */

  function update() {
    if (!D || !sys) return;
    const phi = D.systems[sys].phi_op;
    const op = point(n, phi);
    $("simNVal").textContent = `${fmt(n)} 1/min`;
    $("simNVal").classList.toggle("warn", n > D.limits.n_nominal + 1);
    drawChart(op);
    kpis(op);
    drawTriangles(phi);
    compareTable();
  }

  $("simN").addEventListener("input", () => { n = Number($("simN").value); update(); });
  document.querySelectorAll("#simStationGroup .seg").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll("#simStationGroup .seg").forEach((x) => x.classList.remove("active"));
    b.classList.add("active"); station = Number(b.dataset.st); update();
  }));
  $("simSpin").addEventListener("change", () => {
    spin = $("simSpin").checked;
    if (!spin) for (const p of getParts()) if (p.meta.rotating ?? ROTATING.test(p.meta.id)) p.group.rotation.z = 0;
  });
  $("simParticles").addEventListener("change", () => {
    particlesOn = $("simParticles").checked;
    if (points) points.visible = particlesOn && !!sys;
    setHousingTransparent(particlesOn);
    $("simLegend").hidden = !particlesOn;
  });
  window.addEventListener("resize", update);
  if (ctx.onViewChange) ctx.onViewChange(() => { if (D) syncSystem(true); });
  return {
    update,
    activate() { active = true; if (D) syncSystem(true); requestAnimationFrame(update); },
  };
}
