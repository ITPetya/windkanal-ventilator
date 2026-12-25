// SPDX-License-Identifier: MIT
/* =====================================================================
   Weboberflaeche der Ventilatorsteuerung

   Kein Framework, kein CDN - alles liegt im Flash des ESP32.

   Verbindung:
   * REST fuer Befehle und Einstellungen (/api/...)
   * WebSocket /ws fuer Messwerte (Standard 10 Hz) und Ereignisse
   * Lebenszeichen alle 500 ms ueber den WebSocket. Bleibt es laenger
     als 2 s aus, faehrt der Motor herunter - deshalb wird es auch
     gesendet, wenn die Seite im Hintergrund ist, und beim Verlassen
     der Seite bewusst NICHT mehr.
   ===================================================================== */
'use strict';

const $ = (id) => document.getElementById(id);
const api = (path) => path;
let variantNow = '';

let token = localStorage.getItem('wk_token') || '';
let ws = null;
let last = {};            // letzte Telemetrie
let blocked = [];         // Sperrbereiche
let limits = {};
let nMin = 1200, nMax = 6000, snapMargin = 25;
let heartbeatTimer = null;
let lastEventSeq = 0;
let resonanceData = null;
/// Was diese Ausbaustufe hat. Bis der Server antwortet: nichts
/// annehmen ausser der Gasvorgabe - die gibt es immer.
let features = {
  stage: 0, speed: false, power: false, vibration: false,
  temperature: false, speed_control: false, resonance: false,
  blade_order: false, simulate: false
};
let featuresApplied = '';

/* ---------------------------------------------------------------------
   Sprache

   Deutsch ist die Quellsprache und steht so im HTML. Englisch kommt aus
   i18n.js. Die Wahl haengt am Browser, nicht am Geraet: Zwei Leute
   koennen gleichzeitig dieselbe Anlage bedienen und verschiedene
   Sprachen lesen wollen. Das Geraet gibt nur die Vorgabe fuer einen
   Browser, der noch nichts gewaehlt hat.
   --------------------------------------------------------------------- */
let lang = localStorage.getItem('wk_lang') || '';

/// Steht das Anmeldepasswort noch auf dem Standardwert? Das Geraet
/// sagt es in /api/login, /api/status und /api/info; hier dient es nur
/// dem Hinweisstreifen in der Kopfzeile. Gesperrt wird nichts.
let passwordIsDefault = false;

/// Schluessel, unter dem sich das Wegklicken des Hinweises merkt.
/// Steht hier oben, nicht beim Hinweis selbst: Der Hinweis wird aus
/// einer asynchronen Funktion gezeigt, und eine Konstante, die erst
/// weiter unten in der Datei steht, waere dann noch nicht gueltig.
const PW_HINT_DISMISSED = 'wk_pwhint_dismissed';

/// Projektangaben und die freigegebene Gasgrenze, beide aus
/// /api/info. Die Oberflaeche rechnet nichts davon nach - sonst
/// stuenden hier und in der Firmware zwei Zahlen, die auseinanderlaufen
/// koennen, und die falsche waere die sichtbare.
let projectInfo = {};
let approved = {};

/// Traegt Projektname, Version und das BETA-Kennzeichen ein.
function applyProject(p) {
  projectInfo = p || {};
  const title = (lang === 'en' && p.name_en) ? p.name_en : p.name;
  if (title) {
    document.title = title;
    document.querySelectorAll('[data-i18n="windkanal_ventilator"]')
      .forEach((el) => { el.textContent = title; });
  }
  const badge = $('betaBadge');
  if (badge) {
    badge.hidden = !p.beta;
    badge.textContent = p.beta_tag || 'BETA';
    badge.title = (lang === 'en' ? p.beta_notice_en : p.beta_notice_de) || '';
  }
  const v = $('verText');
  if (v) {
    v.textContent = (p.version || '') +
      (p.license ? '  ·  ' + p.license : '');
  }
  const link = $('projLink');
  if (link && p.url) {
    link.href = p.url;
    link.textContent = p.url.replace(/^https?:\/\//, '');
    link.hidden = false;
  }
  const note = $('betaNote');
  if (note) {
    const text = (lang === 'en' ? p.beta_notice_en : p.beta_notice_de) || '';
    note.textContent = text;
    note.hidden = !p.beta || !text;
  }
}

/// Uebersetzt einen Schluessel aus I18N_DYN. Fehlt er, kommt der
/// Schluessel selbst zurueck - sichtbar falsch ist besser als leer.
function t(key) {
  const table = I18N_DYN[lang === 'en' ? 'en' : 'de'] || {};
  return table[key] !== undefined ? table[key] : key;
}

/// Uebersetzt eine Meldung der Firmware ueber ihre Kennung.
/// Ohne Eintrag bleibt der deutsche Text des Geraets stehen.
function tEvent(code, fallback) {
  if (lang !== 'en') return fallback;
  return I18N_EVENTS_EN[code] !== undefined ? I18N_EVENTS_EN[code] : fallback;
}

/// Setzt die Sprache und schreibt die ganze Oberflaeche um.
function setLang(next, remember) {
  lang = (next === 'en') ? 'en' : 'de';
  if (remember !== false) localStorage.setItem('wk_lang', lang);
  document.documentElement.lang = lang;
  const table = I18N[lang] || {};
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.getAttribute('data-i18n');
    if (table[key] !== undefined) el.textContent = table[key];
  });
  document.querySelectorAll('[data-i18n-title]').forEach((el) => {
    const key = el.getAttribute('data-i18n-title');
    if (table[key] !== undefined) el.title = table[key];
  });
  const btn = $('langBtn');
  // Die Schaltflaeche zeigt, wohin sie fuehrt, nicht wo man ist.
  if (btn) btn.textContent = (lang === 'de') ? 'EN' : 'DE';
  // Was aus Daten gebaut wird, muss neu gebaut werden.
  if (typeof renderValueList === 'function' && displayKeys.length) {
    renderValueList();
  }
  if (last && last.release) applyRelease(last);
  if (last && last.guards) showGuards(last.guards);
  if (typeof applyVariant === 'function') applyVariant(variantNow);
  if (projectInfo && projectInfo.name) applyProject(projectInfo);
  renderEvents();
}


/* ---------------------------------------------------------------------
   Neustarterkennung

   Eine abgelaufene Sitzung, eine abgerissene Verbindung und ein
   Neustart der Steuerung sehen in der Oberflaeche gleich aus: Es geht
   nichts mehr. Sie haben aber voellig verschiedene Ursachen, und die
   Meldung "Sitzung abgelaufen" hat beim ersten Motorlauf in die Irre
   gefuehrt - die Anmeldung gilt 12 Stunden, verschwand aber nach
   Sekunden. In Wahrheit startete der ESP32 neu, vermutlich wegen eines
   Spannungseinbruchs beim Motoranlauf.

   Unterschieden wird an drei Merkmalen:
   * boot_id aendert sich      -> Steuerung neu gestartet
   * uptime_s springt zurueck  -> dito (Rueckfall, falls boot_id fehlt)
   * Seite war im Hintergrund  -> Browser hat das Lebenszeichen
                                  gedrosselt, die Steuerung lief durch
   ------------------------------------------------------------------- */
/* ---------------------------------------------------------------------
   Totband und Kennlinie (gemessen 14.12.2026, ohne Laufrad)

   Der Regler laesst den Motor erst ab rund 11 % Gas anlaufen und haelt
   ihn bis 10 %. Dazwischen gibt es nichts einzustellen - der Schieber
   springt deshalb von 0 (Aus) direkt auf das Mindestgas.
   ------------------------------------------------------------------- */
let minRunPct = 10;       // limits.throttle_min_run_pct
let curvePts = [];        // Stuetzpunkte [{pct, rpm}, ...]

/** Drehzahl zu einer Gasstellung - aus der gemessenen Kennlinie, sonst
 *  aus KV und Versorgungsspannung. Gleiche Regel wie in der Firmware
 *  (Config::estimatedRpm), damit Anzeige und Gerät dasselbe sagen. */
function estimateRpm(pct) {
  const p = Number(pct) || 0;
  if (p < minRunPct) return 0;          // Totband: der Motor steht
  if (curvePts.length >= 2) {
    const pts = curvePts;
    let i = 0;
    while (i + 2 < pts.length && p > pts[i + 1].pct) i++;
    const a = pts[i], b = pts[i + 1];
    const span = b.pct - a.pct;
    if (!span) return a.rpm;
    // Ausserhalb wird mit der Steigung des Randabschnitts verlaengert -
    // genau wie in der Firmware.
    const v = a.rpm + (p - a.pct) * (b.rpm - a.rpm) / span;
    return v > 0 ? v : 0;
  }
  return (limits.motor_kv || 320) * (limits.supply_v || 24) * p / 100;
}

let bootId = 0;           // zuletzt gesehene Boot-Kennung
let lastUptime = 0;       // zuletzt gesehene Laufzeit in s
let hiddenSince = 0;      // seit wann die Seite im Hintergrund ist
let wasRunningWhenHidden = false;

/* ---------------------------------------------------------------------
   Kleine Helfer
   ------------------------------------------------------------------- */
function toast(message, kind) {
  const t = $('toast');
  t.textContent = message;
  t.className = 'toast' + (kind ? ' ' + kind : '');
  t.hidden = false;
  clearTimeout(toast._t);
  toast._t = setTimeout(() => { t.hidden = true; }, 4000);
}

function fmt(value, digits) {
  if (value === undefined || value === null || Number.isNaN(value)) return '–';
  return Number(value).toFixed(digits === undefined ? 0 : digits);
}

async function request(path, options) {
  const opt = Object.assign({ headers: {} }, options || {});
  opt.headers['Authorization'] = 'Bearer ' + token;
  if (opt.body) opt.headers['Content-Type'] = 'application/json';
  const response = await fetch(api(path), opt);
  if (response.status === 401) {
    // Nicht raten, nachsehen: /api/alive braucht keine Anmeldung und
    // sagt, ob die Steuerung durchgelaufen ist. "Sitzung abgelaufen"
    // ist nach Sekunden nie die richtige Erklaerung - die Anmeldung
    // gilt 12 Stunden.
    explainLostSession();
    throw new Error('unauthorized');
  }
  const text = await response.text();
  let data = {};
  try { data = text ? JSON.parse(text) : {}; } catch (e) { data = { raw: text }; }
  if (!response.ok) throw new Error(data.error || ('HTTP ' + response.status));
  return data;
}

async function command(cmd, extra) {
  try {
    await request('/api/command', {
      method: 'POST',
      body: JSON.stringify(Object.assign({ cmd }, extra || {}))
    });
    return true;
  } catch (e) {
    toast(e.message, 'bad');
    return false;
  }
}

/* ---------------------------------------------------------------------
   Anmeldung
   ------------------------------------------------------------------- */
function showLogin(message) {
  $('login').style.display = 'flex';
  if (message) { $('loginErr').textContent = message; $('loginErr').hidden = false; }
  if (ws) { try { ws.close(); } catch (e) {} ws = null; }
  stopHeartbeat();
}

/** Warum ist die Anmeldung weg? Holt /api/alive (ohne Token) und
 *  benennt die Ursache, statt pauschal "Sitzung abgelaufen" zu sagen. */
async function explainLostSession() {
  // Sofort die Anmeldemaske zeigen, die Erklaerung kommt gleich nach.
  showLogin('Verbindung verloren – wird geprüft …');
  try {
    const r = await fetch(api('/api/alive'), { cache: 'no-store' });
    if (!r.ok) throw new Error('alive ' + r.status);
    const a = await r.json();
    const restarted = noteBootState(a);
    if (restarted || (a.uptime_s !== undefined && a.uptime_s < 120)) {
      // Entweder die Kennung hat gewechselt, oder die Steuerung ist
      // erkennbar frisch hochgelaufen.
      const grund = a.cause_text || 'unbekannt';
      let msg = 'Steuerung wurde neu gestartet (Grund: ' + grund + ').';
      if ((a.restarts || 0) >= 2) {
        msg += ' Bereits ' + a.restarts + ' Neustarts seit dem Einschalten – ' +
               'das deutet auf ein Versorgungsproblem hin ' +
               '(Brownout beim Motoranlauf?).';
      }
      msg += ' Bitte neu anmelden.';
      $('loginErr').textContent = msg;
      banner(msg, 'bad');
    } else {
      // Die Steuerung laeuft durch, nur unsere Anmeldung gilt nicht
      // mehr. Das ist der seltene, echte Fall.
      $('loginErr').textContent =
        'Die Steuerung läuft seit ' + fmtDuration(a.uptime_s) +
        ' ohne Unterbrechung – die Anmeldung ist wirklich abgelaufen ' +
        'oder wurde von einem anderen Gerät beendet. Bitte neu anmelden.';
    }
  } catch (e) {
    // /api/alive nicht erreichbar: dann ist das Geraet weg (stromlos,
    // WLAN fort, Not-Aus gedrueckt) - auch das ist eine Aussage.
    $('loginErr').textContent =
      'Die Steuerung antwortet nicht. Möglich: Not-Aus gedrückt, ' +
      'Stromausfall oder WLAN weg. Sobald sie wieder antwortet, hier ' +
      'neu anmelden.';
  }
}

/** Sekunden als "3 h 12 min" / "45 s". */
function fmtDuration(seconds) {
  const s = Math.max(0, Math.round(seconds || 0));
  if (s < 90) return s + ' s';
  const m = Math.floor(s / 60);
  if (m < 90) return m + ' min';
  const h = Math.floor(m / 60);
  return h + ' h ' + (m % 60) + ' min';
}

$('loginForm').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  $('loginErr').hidden = true;
  try {
    const response = await fetch(api('/api/login'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password: $('pw').value })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Anmeldung fehlgeschlagen');
    token = data.token;
    localStorage.setItem('wk_token', token);
    $('pw').value = '';
    $('login').style.display = 'none';
    // Steht das Standardpasswort, gibt es einen Hinweis - und sonst
    // nichts. Vorher stand hier ein Dialog, der die Oberflaeche
    // verschloss, bis das Passwort geändert war.
    showPasswordHint(data.password_is_initial);
    await boot();
  } catch (e) {
    $('loginErr').textContent = e.message;
    $('loginErr').hidden = false;
  }
});

function notice(text) {
  const bar = $('noticeBar');
  if (!text) { bar.hidden = true; return; }
  bar.textContent = text;
  bar.hidden = false;
}

/* ---------------------------------------------------------------------
   WebSocket und Lebenszeichen
   ------------------------------------------------------------------- */
function connect() {
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  ws = new WebSocket(proto + '://' + location.host + '/ws');

  ws.onopen = () => {
    // Anmeldung als erste Nachricht - das Token steht damit nicht in
    // der Adresszeile.
    ws.send(JSON.stringify({ t: 'auth', token: token }));
  };
  ws.onmessage = (ev) => {
    let msg;
    try { msg = JSON.parse(ev.data); } catch (e) { return; }
    if (msg.t === 'auth') {
      if (msg.ok) { $('connDot').classList.add('on'); startHeartbeat(); }
      else { showLogin('Anmeldung abgelehnt'); }
      return;
    }
    if (msg.t === 'tel' || msg.t === 'status') {
      if (msg.blocked) { blocked = msg.blocked; renderBlocked(); }
      applyTelemetry(msg);
      return;
    }
    if (msg.t === 'ev') { addEvents(msg.items || []); return; }
    if (msg.t === 'ack' && !msg.ok) { toast(msg.error, 'bad'); }
  };
  ws.onclose = () => {
    $('connDot').classList.remove('on');
    stopHeartbeat();
    // Beim Wiederverbinden wird die erste Telemetrie zeigen, ob die
    // Steuerung durchgelaufen ist (noteBootState). Hier nur vermerken,
    // dass die Verbindung ab war - sonst wirkt ein stummer Neustart
    // wie ein WLAN-Aussetzer.
    setTimeout(() => { if (token) connect(); }, 1500);
  };
  ws.onerror = () => { $('connDot').classList.remove('on'); };
}

function startHeartbeat() {
  stopHeartbeat();
  // 500 ms: viermal innerhalb der Totmannfrist von 2 s, also robust
  // gegen einzelne verlorene Pakete im WLAN.
  heartbeatTimer = setInterval(() => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ t: 'hb' }));
    }
  }, 500);
}
function stopHeartbeat() {
  if (heartbeatTimer) { clearInterval(heartbeatTimer); heartbeatTimer = null; }
}

// Die Seite verlassen heisst: kein Lebenszeichen mehr. Der Motor faehrt
// dann nach 2 s von selbst herunter - das ist gewollt und wird hier
// nicht umgangen.
window.addEventListener('pagehide', () => { stopHeartbeat(); });

/* ---------------------------------------------------------------------
   Handy im Hintergrund

   Wird die Seite in den Hintergrund geschoben (anderer Tab, Bildschirm
   aus, Anruf), drosseln Browser setInterval auf bis zu einmal je
   Minute. Das Lebenszeichen bleibt dann aus, und die Steuerung faehrt
   nach 2 s herunter.

   Das ist die Totmann-Funktion und richtig so - wer nicht hinsieht,
   soll den Ventilator nicht laufen lassen. Nur sieht es fuer den
   Bedienenden aus wie ein Fehler ("er geht einfach aus"). Darum wird
   es hier ausdruecklich benannt, sobald die Seite zurueckkommt.
   ------------------------------------------------------------------- */
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    hiddenSince = Date.now();
    wasRunningWhenHidden = (last.state === 'running' ||
                            last.state === 'stopping');
    return;
  }
  const away = Date.now() - hiddenSince;
  hiddenSince = 0;
  if (away < 2500) return;        // kurz genug, nichts passiert

  if (wasRunningWhenHidden) {
    const text =
      'Diese Seite war ' + fmtDuration(away / 1000) + ' im Hintergrund. ' +
      'Dort sendet der Browser kein Lebenszeichen, deshalb hat die ' +
      'Steuerung den Motor heruntergefahren (Totmann-Funktion, 2 s). ' +
      'Das ist kein Fehler.';
    toast('Im Hintergrund – Motor heruntergefahren (Totmann)', 'warn');
    banner(text, 'warn');
    addEvents([{ seq: 0, level: 'warn', ms: 0, code: 'ui.hidden', text: text }]);
  }
  wasRunningWhenHidden = false;
});

/* ---------------------------------------------------------------------
   Ausbaustufe: ausblenden, was es nicht gibt

   Ein Messwertfeld mit 0,00 ist schlimmer als kein Feld - es sieht aus
   wie eine Messung. Deshalb wird in Stufe 1 alles entfernt, was keine
   Entsprechung in der Hardware hat, statt es auf null zu lassen.
   `data-need="x"` zeigt ein Element nur, wenn features.x gilt;
   `data-need="!x"` nur, wenn es nicht gilt.
   ------------------------------------------------------------------- */
function applyFeatures(f) {
  features = f;
  const key = JSON.stringify(f);
  if (key === featuresApplied) return;
  featuresApplied = key;

  document.querySelectorAll('[data-need]').forEach((el) => {
    const need = el.dataset.need;
    const want = need.startsWith('!') ? !f[need.slice(1)] : !!f[need];
    el.hidden = !want;
  });

  // Hauptbedienelement: Drehzahl oder Gas
  $('cardSpeed').hidden = !f.speed_control;
  $('cardThrottle').hidden = f.speed_control && last.mode !== 'throttle';
  $('modeButtons').hidden = !f.speed_control;

  $('stageBadge').textContent = 'Stufe ' + f.stage;
  $('stageBadge').title = f.speed_control
    ? 'Drehzahlregelung verfügbar'
    : 'ohne Drehzahlmessung – Gasvorgabe';

  // Ein ausgeblendeter Reiter darf nicht der aktive bleiben.
  const activeTab = document.querySelector('.tab.active');
  if (activeTab && activeTab.hidden) document.querySelector('.tab').click();
}

/* ---------------------------------------------------------------------
   Telemetrie anzeigen
   ------------------------------------------------------------------- */
const STATE_TEXT = {
  locked: 'gesperrt', arming: 'armiert', ready: 'bereit',
  running: 'läuft', stopping: 'fährt herunter', fault: 'störung'
};

/** Prueft eine Telemetrie oder /api/alive auf einen Neustart.
 *  Gibt true zurueck, wenn die Steuerung neu gestartet ist. */
function noteBootState(d) {
  const id = d.boot_id || 0;
  const up = d.uptime_s || 0;
  // Beim ersten Mal nur merken - es gibt nichts zu vergleichen.
  if (bootId === 0 && lastUptime === 0) {
    bootId = id;
    lastUptime = up;
    return false;
  }
  // Die Boot-Kennung ist das verlaessliche Merkmal. Die Laufzeit dient
  // als Rueckfall, falls eine aeltere Firmware sie nicht sendet: Eine
  // Laufzeit, die zurueckspringt, kann nur ein Neustart sein.
  const restarted = (id !== 0 && bootId !== 0 && id !== bootId) ||
                    (up + 2 < lastUptime);
  bootId = id || bootId;
  lastUptime = up;
  return restarted;
}

/** Meldet einen erkannten Neustart im Klartext. */
function reportRestart(info) {
  const grund = (info && (info.cause_text || info.text)) || 'unbekannt';
  const n = (info && info.restarts) || 0;
  let text = 'Steuerung wurde neu gestartet (Grund: ' + grund + ')';
  if (n >= 2) {
    text += ' – bereits ' + n + ' Neustarts seit dem Einschalten. ' +
            'Das deutet auf ein Versorgungsproblem hin.';
  }
  toast(text, 'bad');
  banner(text, n >= 2 ? 'bad' : 'warn');
  // Ins Ereignisprotokoll der Oberflaeche, damit es nicht nach vier
  // Sekunden mit dem Toast verschwindet.
  addEvents([{
    seq: 0, level: n >= 2 ? 'error' : 'warn', ms: 0,
    code: 'ui.restart', text: text
  }]);
}

/** Dauerhafter Hinweisstreifen oben (bleibt, bis er ersetzt oder
 *  geloescht wird) - anders als der Toast, der nach 4 s geht. */
/** Hinweisstreifen oben.
 *
 *  `owner` sagt, wer ihn beschriftet hat. Das ist noetig, weil zwei
 *  Quellen darauf schreiben: die Neustarterkennung (einmalig) und die
 *  Freigabewarnung (bei jedem Telemetriepaket, also zehnmal je
 *  Sekunde). Ohne Besitzer haette die haeufigere die seltenere nach
 *  100 ms ueberschrieben - und ausgerechnet die Meldung "Steuerung
 *  wurde neu gestartet" waere die gewesen, die verschwindet.
 *
 *  Regel: Ein Streifen wird nur von seinem eigenen Besitzer ersetzt
 *  oder von einem mit hoeherem Rang. Rang: restart (2) vor release (1).
 */
const BANNER_RANK = { release: 1, restart: 2 };

function banner(text, kind, owner) {
  const el = $('banner');
  if (!el) return;
  const who = owner || 'restart';
  if (!text) {
    // Nur der eigene Streifen darf geloescht werden.
    if (banner._owner && banner._owner !== who) return;
    el.hidden = true;
    banner._owner = '';
    banner._text = '';
    return;
  }
  if (banner._owner && banner._owner !== who &&
      (BANNER_RANK[banner._owner] || 0) > (BANNER_RANK[who] || 0)) {
    return;   // Wichtigeres steht schon da
  }
  if (banner._owner === who && banner._text === text) return;  // unveraendert
  el.textContent = text;
  el.className = 'banner' + (kind ? ' ' + kind : '');
  el.hidden = false;
  banner._owner = who;
  banner._text = text;
}

/* ---------------------------------------------------------------------
   Freigabe

   Mit Anzeige am Steuerkasten wird hier nur noch ANGEFORDERT.
   Bestaetigt wird am Geraet - von jemandem, der hinsieht, ob der Kanal
   frei ist. Diese Oberflaeche kann das nicht bezeugen, egal wer sie
   bedient; deshalb zeigt sie den Vorgang, statt ihn abzuschliessen.
   ------------------------------------------------------------------- */
let lastReleaseState = '';

function applyRelease(d) {
  const r = d.release || {};
  const btn = $('btnEnable');
  const hint = $('relHint');
  // Platzhalter {t} fuellen. Die Texte stehen in i18n.js, damit hier
  // keine deutschen Saetze im Quelltext kleben.
  const T = (key, val) => t(key).replace('{t}', val === undefined ? '' : val);

  if (!r.active) {
    // Programm ohne Anzeigenunterstuetzung: alles wie bisher.
    btn.textContent = d.enabled ? t('rel_btn_withdraw') : t('rel_btn_enable');
    btn.classList.toggle('warn', !!d.enabled);
    btn.disabled = false;
    hint.hidden = true;
    return;
  }

  const left = fmtDuration(Math.round((r.remaining_ms || 0) / 1000));

  switch (r.state) {
    case 'requested':
      btn.textContent = t('rel_btn_cancel_request');
      btn.classList.add('warn');
      btn.disabled = false;
      hint.hidden = false;
      hint.innerHTML = T('rel_hint_requested', left);
      break;
    case 'granted_idle':
      btn.textContent = t('rel_btn_withdraw');
      btn.classList.add('warn');
      btn.disabled = false;
      hint.hidden = false;
      hint.innerHTML = T('rel_hint_idle', left);
      break;
    case 'granted_running':
      btn.textContent = t('rel_btn_withdraw');
      btn.classList.add('warn');
      btn.disabled = false;
      hint.hidden = false;
      hint.textContent = T('rel_hint_running', left);
      break;
    case 'reconfirm':
      btn.textContent = t('rel_btn_withdraw');
      btn.classList.add('warn');
      btn.disabled = false;
      hint.hidden = false;
      hint.innerHTML = T('rel_hint_reconfirm', left);
      break;
    case 'lapsing':
      btn.textContent = t('rel_btn_lapsed');
      btn.classList.add('warn');
      btn.disabled = true;
      hint.hidden = false;
      hint.textContent = T('rel_hint_lapsing', r.last_end_text || '');
      break;
    default: {  // no_job
      btn.textContent = t('rel_btn_request');
      btn.classList.remove('warn');
      // Ohne Anzeige kann niemand bestaetigen, und bei offenen
      // Schutzeinrichtungen darf ohnehin nicht gefahren werden - dann
      // ist der Knopf nicht nur wirkungslos, sondern irrefuehrend.
      const guardsBlock = d.guards && d.guards.enabled && !d.guards.mounted;
      btn.disabled = !r.display || guardsBlock;
      if (guardsBlock) {
        hint.hidden = false;
        hint.innerHTML = t('rel_hint_guards');
      } else if (!r.display) {
        hint.hidden = false;
        hint.innerHTML = t('rel_hint_nodisplay');
      } else if (r.last_end_text && r.last_end !== 'none') {
        hint.hidden = false;
        hint.textContent = T('rel_hint_last', r.last_end_text);
      } else {
        hint.hidden = true;
      }
      break;
    }
  }

  // Zustandswechsel einmal melden, nicht bei jedem Telemetriepaket.
  if (r.state !== lastReleaseState) {
    if (lastReleaseState && r.state === 'reconfirm') {
      toast(t('rel_toast_reconfirm'), 'bad');
    } else if (lastReleaseState === 'reconfirm' && r.state === 'lapsing') {
      toast(t('rel_toast_lapsed'), 'bad');
    } else if (lastReleaseState === 'requested' && r.state === 'granted_idle') {
      toast(t('rel_toast_granted'), 'good');
    }
    lastReleaseState = r.state || '';
  }

  // Der Pruefbetrieb ohne Anzeige bleibt sichtbar, solange er laeuft -
  // wer ihn eingeschaltet hat, soll es nicht vergessen koennen.
  updateWebPrompt(r);
  if (r.no_display_ok) {
    banner('Übergangsbetrieb: Freigabe wird auch in der Oberfläche bestätigt. ' +
           'Nur bestätigen, wenn du den Ventilator siehst und niemand in der Rotorebene steht.',
           'bad', 'release');
  } else if (banner._owner === 'release') {
    banner('', '', 'release');
  }
}

/* ---------------------------------------------------------------------
   Einstellungen der Freigabe und der Anzeige
   ------------------------------------------------------------------- */
let relLimits = {};
let relValues = [];        // gewaehlte Kennungen, in Reihenfolge
let displayKeys = [];      // was das Gerät kennt: [{key, label}, ...]

function secs(ms) { return Math.round((Number(ms) || 0) / 1000); }

function applyReleaseConfig(r) {
  relLimits = r.limits || {};
  $('relRequest').value = secs(r.request_ms);
  $('relIdle').value = secs(r.idle_ms);
  $('relRunning').value = secs(r.running_ms);
  $('relReconfirm').value = secs(r.reconfirm_ms);
  // Die Obergrenze kommt vom Gerät (Limits::kBacklightMaxPct) - der
  // DC/DC-Wandler ist mit 1 A knapp bemessen, und die Beleuchtung ist
  // der größte einzelne Verbraucher am 5-V-Zweig. Stünde hier eine
  // feste 100, ließe sich im Feld mehr einstellen, als die Firmware
  // zulässt, und der Schieber zeigte etwas anderes als das Gerät tut.
  const blMax = r.backlight_max_pct !== undefined ? r.backlight_max_pct : 70;
  $('relBacklight').max = blMax;
  $('relBacklight').value =
      r.backlight_pct !== undefined ? r.backlight_pct : 60;
  const blNote = $('relBacklightNote');
  if (blNote) blNote.textContent = t('bl_max_note').replace('{m}', blMax);
  const sb = $('selftestBtn');
  if (sb) sb.textContent = t('selftest_run');
  const sh = $('selftestHint');
  if (sh) sh.textContent = t('selftest_hint');
  const tc = $('relTouchCal');
  if (tc) {
    tc.textContent = (r.touch_cal && r.touch_cal.length === 8)
                         ? t('touch_cal_yes')
                         : t('touch_cal_no');
  }
  $('relController').value = r.controller || 'auto';
  $('relNoDisplay').checked = !!r.allow_without_display;

  // Die erlaubten Bereiche kommen vom Gerät, nicht aus dieser Datei -
  // sonst stünden sie zweimal da und liefen auseinander.
  const L = relLimits;
  if (L.request_min !== undefined) {
    $('relRequest').min = secs(L.request_min);
    $('relRequest').max = secs(L.request_max);
    $('relIdle').min = secs(L.idle_min);
    $('relIdle').max = secs(L.idle_max);
    $('relRunning').min = secs(L.running_min);
    $('relRunning').max = secs(L.running_max);
    $('relReconfirm').min = secs(L.reconfirm_min);
    $('relReconfirm').max = secs(L.reconfirm_max);
    $('relRanges').innerHTML =
      'Erlaubt: Anforderung ' + secs(L.request_min) + '–' + secs(L.request_max) +
      ' s, Stillstand ' + secs(L.idle_min) + '–' + secs(L.idle_max) +
      ' s, Lauf ' + Math.round(secs(L.running_min) / 60) + '–' +
      Math.round(secs(L.running_max) / 60) + ' min, Countdown ' +
      secs(L.reconfirm_min) + '–' + secs(L.reconfirm_max) + ' s.';
  }

  relValues = Array.isArray(r.values) ? r.values.slice() : [];
  renderValueList();
}

/** Die Werteliste: gewählte zuerst in ihrer Reihenfolge, danach die
 *  übrigen zum Dazunehmen. */
function renderValueList() {
  const box = $('relValues');
  if (!box) return;
  box.innerHTML = '';
  const known = displayKeys.map((k) => k.key);
  // Leer heißt "eingebaute Reihenfolge" - das zeigen wir auch so.
  const chosen = relValues.length ? relValues : known.slice();
  const rest = known.filter((k) => chosen.indexOf(k) < 0);

  const labelOf = (key) => {
    const e = displayKeys.find((k) => k.key === key);
    return e ? e.label : key;
  };

  chosen.forEach((key, i) => {
    const row = document.createElement('div');
    row.className = 'valrow';
    // Nach acht Werten beginnt die nächste Seite - das gehört sichtbar
    // dorthin, wo es passiert.
    if (i > 0 && i % 8 === 0) {
      const sep = document.createElement('div');
      sep.className = 'valsep';
      sep.textContent = 'Seite ' + (i / 8 + 1);
      box.appendChild(sep);
    }
    row.innerHTML =
      '<button class="btn tiny" data-up="' + key + '">▲</button>' +
      '<button class="btn tiny" data-down="' + key + '">▼</button>' +
      '<span class="valname">' + labelOf(key) + '</span>' +
      '<button class="btn tiny warn" data-off="' + key + '">✕</button>';
    box.appendChild(row);
  });

  if (rest.length) {
    const sep = document.createElement('div');
    sep.className = 'valsep';
    sep.textContent = 'nicht angezeigt';
    box.appendChild(sep);
    rest.forEach((key) => {
      const row = document.createElement('div');
      row.className = 'valrow off';
      row.innerHTML = '<span class="valname">' + labelOf(key) + '</span>' +
        '<button class="btn tiny" data-on="' + key + '">Hinzufügen</button>';
      box.appendChild(row);
    });
  }

  box.querySelectorAll('[data-up]').forEach((b) => {
    b.onclick = () => moveValue(b.dataset.up, -1);
  });
  box.querySelectorAll('[data-down]').forEach((b) => {
    b.onclick = () => moveValue(b.dataset.down, 1);
  });
  box.querySelectorAll('[data-off]').forEach((b) => {
    b.onclick = () => {
      ensureExplicit();
      relValues = relValues.filter((k) => k !== b.dataset.off);
      renderValueList();
    };
  });
  box.querySelectorAll('[data-on]').forEach((b) => {
    b.onclick = () => {
      ensureExplicit();
      relValues.push(b.dataset.on);
      renderValueList();
    };
  });
}

/** Solange die Liste leer ist, gilt die eingebaute Reihenfolge. Wer
 *  etwas verschiebt, meint ab dann seine eigene - also wird sie beim
 *  ersten Eingriff festgeschrieben. */
function ensureExplicit() {
  if (!relValues.length) relValues = displayKeys.map((k) => k.key);
}

function moveValue(key, delta) {
  ensureExplicit();
  const i = relValues.indexOf(key);
  const j = i + delta;
  if (i < 0 || j < 0 || j >= relValues.length) return;
  relValues[i] = relValues[j];
  relValues[j] = key;
  renderValueList();
}

function applyTelemetry(d) {
  // Neustart erkennen, bevor irgendetwas angezeigt wird.
  if (noteBootState(d) && d.boot) reportRestart(d.boot);
  last = d;

  $('nAct').textContent = fmt(d.n_act);
  $('nSet').textContent = fmt(d.n_set);

  const badge = $('stateBadge');
  badge.textContent = STATE_TEXT[d.state] || d.state;
  badge.className = 'badge st-' + d.state;

  $('simBadge').hidden = !(d.warn & (1 << 9));
  $('testBadge').hidden = !d.test_mode;
  if (d.features) applyFeatures(d.features);

  // Störung
  const fb = $('faultBar');
  if (d.fault && d.fault !== 'none') {
    fb.hidden = false;
    fb.innerHTML = '<b>Störung:</b> ' + (d.fault_text || d.fault) +
      ' (Wert ' + fmt(d.fault_value, 2) + ', Grenze ' + fmt(d.fault_limit, 2) + ')' +
      ' &nbsp;<button class="btn small" id="btnClear">Quittieren</button>';
    const b = $('btnClear');
    if (b) b.onclick = () => command('clear_fault');
  } else {
    fb.hidden = true;
  }

  // Hinweise
  const hints = [];
  if (d.adj) hints.push('Sollwert lag in einem Sperrbereich und wurde auf ' +
                        fmt(d.n_set) + ' 1/min verschoben.');
  if (d.trav) hints.push('Sperrbereich wird durchfahren.');
  if (d.warn & (1 << 0)) hints.push('Vibration über der Warnschwelle.');
  if (d.warn & (1 << 1)) hints.push('Temperatur über der Warnschwelle.');
  if (d.warn & (1 << 2)) hints.push('Strom über der Warnschwelle.');
  if (d.warn & (1 << 5)) hints.push('Kein Vibrationssensor.');
  if (d.warn & (1 << 6)) hints.push('Keine Leistungsmessung.');
  if (d.warn & (1 << 7)) hints.push('Kein Temperaturfühler.');
  notice(hints.length ? hints.join(' ') : '');

  // Kacheln
  set('vN', fmt(d.n_act));
  set('vCmd', fmt(d.n_cmd));
  set('vThr', fmt(d.thr, 1));
  set('vUs', fmt(d.esc_us));
  set('vU', fmt(d.u, 2));
  set('vI', fmt(d.i, 2));
  set('vP', fmt(d.p, 1));
  set('vT', fmt(d.temp, 1));
  set('vVib', fmt(d.vib, 3));
  set('vO1', fmt(d.vib_o1, 3));
  set('vOb', fmt(d.vib_ob, 3));
  set('vTrip', fmt(d.n_trip));
  set('vThrLim', fmt(d.thr_limit, 1));
  // Die Schaufelordnung nur als Zahl zeigen, wenn sie gemessen wurde.
  set('vOb', d.vib_blade_valid ? fmt(d.vib_ob, 3) : '–');

  if (features.vibration) {
    tileLevel('vVib', d.vib, limits.vib_rms_warn_g, limits.vib_rms_trip_g);
  }
  if (features.temperature) {
    tileLevel('vT', d.temp, limits.temp_warn_c, limits.temp_trip_c);
  }
  if (features.power) {
    tileLevel('vI', d.i, limits.current_warn_a, limits.current_trip_a);
  }

  // Schaltflaechen
  const running = (d.state === 'running' || d.state === 'stopping');
  applyRelease(d);
  showGuards(d.guards);
  $('btnStart').disabled = (d.state !== 'ready');
  if (d.state === 'arming' && d.arm_ms > 0) {
    $('armHint').hidden = false;
    $('armHint').textContent = 'Regler armiert – Start in ' +
      (d.arm_ms / 1000).toFixed(1) + ' s möglich. Das Leerlaufsignal ' +
      'wird gehalten.';
  } else {
    $('armHint').hidden = true;
  }

  $('btnModeSpeed').classList.toggle('active', d.mode === 'speed');
  $('btnModeThr').classList.toggle('active', d.mode === 'throttle');
  $('cardThrottle').hidden = (d.mode !== 'throttle');
  $('cardSpeed').hidden = (d.mode !== 'speed');

  // Gasschieber an die gerechnete Grenze anpassen und den zugehoerigen
  // Drehzahlwert dazuschreiben - das ist die einzige Drehzahlangabe,
  // die es in Stufe 1 gibt, und sie ist gerechnet, nicht gemessen.
  if (d.thr_limit > 0 && Number(thrSlider.max) !== Math.round(d.thr_limit * 10) / 10) {
    thrSlider.max = Math.round(d.thr_limit * 10) / 10;
    $('thrScaleMax').textContent = fmt(d.thr_limit, 1);
  }
  // Der Schieber beginnt bei 0 (Aus) und springt dann auf das
  // Mindestgas: Dazwischen gibt es nichts zu stellen, dort steht der
  // Motor. Siehe setThrottleFromSlider().
  if (minRunPct > 0 && Number(thrSlider.min) !== 0) thrSlider.min = 0;
  if (!thrSlider._dragging) {
    thrSlider.value = d.thr_req;
    $('thrVal').textContent = fmt(d.thr_req, 1);
  }
  // Drehzahl zur eingestellten Gasstellung. Seit der Messung vom
  // 14.12.2026 aus der Kennlinie, nicht mehr aus KV - die Kennlinie
  // kennt auch das Totband.
  const n_calc = estimateRpm(d.thr_req);
  // Im Simulationsbetrieb geht nichts an den Regler hinaus. Das gehoert
  // dorthin, wo das Gas eingestellt wird - nicht nur oben ins Abzeichen.
  const simHint = features.simulate
    ? '<b>Simulationsbetrieb:</b> Der Reglerausgang bleibt im Leerlauf ' +
      '(1000 µs), ein angeschlossener Motor läuft nicht an. '
    : '';
  const quelle = curvePts.length >= 2
    ? 'aus Messung ohne Last'
    : 'aus KV ' + fmt(limits.motor_kv || 320) + ' gerechnet';
  $('thrHint').innerHTML = simHint + (features.speed
    ? 'Diagnosebetriebsart: Sperrbereiche werden hier nicht erzwungen. ' +
      'Drehzahlbegrenzung und alle Abschaltungen bleiben wirksam.'
    : 'Grenze <b>' + fmt(d.thr_limit, 1) + ' %</b> ≈ <b>' +
      fmt(estimateRpm(d.thr_limit)) + ' 1/min</b> (' + quelle + '; ' +
      'mit Laufrad wird es weniger). Aktuell etwa <b>' + fmt(n_calc) +
      ' 1/min</b>, <i>gerechnet, nicht gemessen</i>. ' +
      'Unter <b>' + fmt(minRunPct, 1) + ' %</b> steht der Motor ' +
      '(Totband des Reglers).');

  // Slider nachziehen, solange der Finger nicht darauf liegt
  if (!spSlider._dragging && d.n_req > 0) {
    $('spSlider').value = Math.round(d.n_req);
    $('spVal').textContent = fmt(d.n_req);
  }
  const max = d.test_mode ? d.n_limit : (limits.n_max_normal_rpm || d.n_limit);
  if (max && Number($('spSlider').max) !== Math.round(max)) {
    $('spSlider').max = Math.round(max);
    $('scaleMax').textContent = fmt(max);
    nMax = max;
    renderBandOverlay();
  }

  // Resonanzlauf
  const sw = d.sweep_state;
  if (sw) {
    $('resProgWrap').hidden = false;
    $('resProg').style.width = Math.round(sw.progress * 100) + '%';
    const PHASE = { approach: 'fährt an', settle: 'beruhigt', measure: 'misst',
                    done: 'fertig', aborted: 'abgebrochen', idle: '–' };
    $('resPhase').textContent = 'Stufe ' + (sw.step + 1) + ' von ' + sw.steps +
      ' bei ' + fmt(sw.n) + ' 1/min – ' + (PHASE[sw.phase] || sw.phase);
    if (sw.phase === 'done' || sw.phase === 'aborted') {
      if (!resonanceData || resonanceData._phase !== sw.phase) loadResonance();
    }
  } else {
    $('resProgWrap').hidden = true;
  }

  pushChart(d);
}

function set(id, text) { const e = $(id); if (e) e.textContent = text; }

function tileLevel(id, value, warn, trip) {
  const tile = $(id) && $(id).closest('.tile');
  if (!tile || value === undefined || warn === undefined) return;
  tile.classList.toggle('alarm', trip !== undefined && value >= trip);
  tile.classList.toggle('warnlevel',
    value >= warn && !(trip !== undefined && value >= trip));
}

/* ---------------------------------------------------------------------
   Sollwert und Sperrbereiche
   ------------------------------------------------------------------- */
const spSlider = $('spSlider');
spSlider._dragging = false;

function bandAt(n) {
  for (const b of blocked) if (n >= b.lo && n <= b.hi) return b;
  return null;
}

/** Naechste zulaessige Drehzahl - gleiche Regel wie in der Firmware. */
function snapOut(n) {
  if (!bandAt(n)) return n;
  let down = n, up = n, guard = 0;
  while (bandAt(down) && guard++ < 20) down = bandAt(down).lo - snapMargin;
  guard = 0;
  while (bandAt(up) && guard++ < 20) up = bandAt(up).hi + snapMargin;
  const downOk = down >= nMin, upOk = up <= nMax;
  if (downOk && upOk) return (up - n < n - down) ? up : down;
  if (downOk) return down;
  if (upOk) return up;
  return n;
}

function renderBandOverlay() {
  const wrap = $('bandOverlay');
  const lo = Number(spSlider.min), hi = Number(spSlider.max);
  wrap.innerHTML = '';
  for (const b of blocked) {
    const a = Math.max(b.lo, lo), z = Math.min(b.hi, hi);
    if (z <= a) continue;
    const el = document.createElement('i');
    // Der Daumen ist 34 px breit; seine Mitte wandert nur ueber
    // (Breite - 34 px). Die Marke wird genauso abgebildet, damit sie
    // zur Reglerstellung passt.
    const fa = (a - lo) / (hi - lo), fz = (z - lo) / (hi - lo);
    el.style.left = 'calc(17px + ' + (fa * 100) + '% - ' + (fa * 34) + 'px)';
    el.style.width = 'calc(' + ((fz - fa) * 100) + '% - ' +
                     ((fz - fa) * 34) + 'px)';
    el.title = fmt(b.lo) + '–' + fmt(b.hi) + ' 1/min';
    wrap.appendChild(el);
  }
}

spSlider.addEventListener('pointerdown', () => { spSlider._dragging = true; });
spSlider.addEventListener('pointerup', () => { spSlider._dragging = false; });
spSlider.addEventListener('input', () => {
  $('spVal').textContent = fmt(spSlider.value);
});
spSlider.addEventListener('change', () => {
  let n = Number(spSlider.value);
  const snapped = snapOut(n);
  if (snapped !== n) {
    toast(fmt(n) + ' 1/min liegt in einem Sperrbereich – ' + fmt(snapped) +
          ' 1/min gewählt', 'bad');
    n = snapped;
    spSlider.value = n;
    $('spVal').textContent = fmt(n);
  }
  command('setpoint', { value: n });
});

document.querySelectorAll('.btn.step').forEach((b) => {
  b.onclick = () => {
    const n = snapOut(Number(spSlider.value) + Number(b.dataset.step));
    spSlider.value = Math.min(Math.max(n, nMin), nMax);
    $('spVal').textContent = fmt(spSlider.value);
    command('setpoint', { value: Number(spSlider.value) });
  };
});
document.querySelectorAll('.btn.preset').forEach((b) => {
  b.onclick = () => {
    const n = snapOut(Number(b.dataset.n));
    spSlider.value = n;
    $('spVal').textContent = fmt(n);
    command('setpoint', { value: n });
  };
});

const thrSlider = $('thrSlider');

/** Bildet eine Schieberstellung auf einen fahrbaren Gaswert ab.
 *
 *  Zwischen 0 und dem Mindestgas gibt es keinen Betrieb - der Motor
 *  steht dort (Totband des Reglers, gemessen). Der Schieber kennt
 *  deshalb nur "Aus" und "ab Mindestgas". Welche der beiden Seiten
 *  gemeint ist, entscheidet die Mitte: Wer von 20 % herunterzieht,
 *  will ausschalten; wer von 0 hochzieht, will anfahren. */
function snapThrottle(raw) {
  const v = Number(raw) || 0;
  if (v <= 0) return 0;
  if (v >= minRunPct) return v;
  return (v < minRunPct / 2) ? 0 : minRunPct;
}

thrSlider._dragging = false;
thrSlider.addEventListener('pointerdown', () => { thrSlider._dragging = true; });
thrSlider.addEventListener('pointerup', () => { thrSlider._dragging = false; });
thrSlider.addEventListener('input', () => {
  const v = snapThrottle(thrSlider.value);
  if (Number(thrSlider.value) !== v) thrSlider.value = v;
  $('thrVal').textContent = v > 0 ? fmt(v, 1) : 'Aus';
});
thrSlider.addEventListener('change', () =>
  command('throttle', { value: snapThrottle(thrSlider.value) }));

// Schrittknoepfe: 1 % ist die Schrittweite, mit der die Inbetriebnahme
// ohne Laufrad hochtastet. Aus dem Stillstand fuehrt der erste Schritt
// direkt auf das Mindestgas - alles darunter bewirkt nichts.
document.querySelectorAll('.btn.thrstep').forEach((b) => {
  b.onclick = () => {
    const max = Number(thrSlider.max);
    const step = Number(b.dataset.step);
    const now = Number(thrSlider.value);
    let want;
    if (now <= 0 && step > 0) {
      want = minRunPct;                 // Aus -> anfahren
    } else {
      want = snapThrottle(now + step);
    }
    want = Math.min(Math.max(want, 0), max);
    thrSlider.value = want;
    $('thrVal').textContent = want > 0 ? fmt(want, 1) : 'Aus';
    command('throttle', { value: want });
  };
});

/* ---------------------------------------------------------------------
   Bedienknoepfe
   ------------------------------------------------------------------- */
$('btnRelSave').onclick = async () => {
  try {
    const data = await request('/api/config', {
      method: 'POST',
      body: JSON.stringify({ release: {
        request_ms: Number($('relRequest').value) * 1000,
        idle_ms: Number($('relIdle').value) * 1000,
        running_ms: Number($('relRunning').value) * 1000,
        reconfirm_ms: Number($('relReconfirm').value) * 1000,
        backlight_pct: Number($('relBacklight').value),
        controller: $('relController').value,
        allow_without_display: $('relNoDisplay').checked,
        values: relValues
      } })
    });
    // Was die Firmware begrenzt hat, wird angezeigt. Stillschweigend
    // etwas anderes zu speichern als eingetippt wurde, wäre die
    // schlechtere Auskunft.
    const notes = (data.notes && data.notes.length) ? data.notes : [];
    $('relNotes').innerHTML = notes.length
      ? '<b>Angepasst:</b> ' + notes.join('; ') : '';
    toast(notes.length ? 'Gespeichert, angepasst' : 'Gespeichert', 'good');
    loadConfig();
  } catch (e) { toast(e.message, 'bad'); }
};

$('btnEnable').onclick = () => {
  const r = last.release || {};
  if (!r.active) {
    // Programm ohne Anzeige: Freigabe wie bisher in der Oberflaeche -
    // die Berstgefahr wird aber genauso bestaetigt. Der Rotor weiss
    // nicht, welche Firmware ihn dreht.
    if (last.enabled) { command('disable'); return; }
    askHazard(() => command('enable'));
    return;
  }
  if (r.granted || r.state === 'requested') {
    command('disable');
  } else {
    askHazard(() => command('request_release', { hazard_ack: true }));
  }
};

/* ---------------------------------------------------------------------
   Berstgefahr

   Vor jeder Freigabe-Anforderung. Kein window.confirm(): Der Text ist
   zu lang dafuer, und ein Systemdialog laesst sich nicht so gestalten,
   dass man ihn liest.

   Das Haekchen muss gesetzt werden, und es ist bei jedem Oeffnen
   wieder leer. Eine Schaltflaeche allein klickt man nach dem dritten
   Mal weg, ohne hinzusehen; ein Haekchen, das man jedes Mal neu setzt,
   dauert eine Sekunde laenger - und genau diese Sekunde ist der Zweck.

   Die Firmware verlangt hazard_ack ohnehin. Dieser Dialog ist also
   nicht die Sperre, sondern ihre lesbare Seite.
   --------------------------------------------------------------------- */
let hazardThen = null;

function askHazard(then) {
  hazardThen = then;
  $('hazTitle').textContent = t('hazard_title');
  $('hazText').textContent = t('hazard_text');
  $('hazCheckText').textContent = t('hazard_check');
  $('hazGo').textContent = t('hazard_go');
  $('hazCancel').textContent = t('hazard_cancel');
  $('hazOk').checked = false;
  $('hazGo').disabled = true;
  $('hazErr').hidden = true;
  $('hazard').hidden = false;
  $('hazOk').focus();
}

function closeHazard() {
  $('hazard').hidden = true;
  hazardThen = null;
}

$('hazOk').addEventListener('change', () => {
  $('hazGo').disabled = !$('hazOk').checked;
  if ($('hazOk').checked) $('hazErr').hidden = true;
});

$('hazGo').onclick = () => {
  if (!$('hazOk').checked) {
    $('hazErr').textContent = t('hazard_need');
    $('hazErr').hidden = false;
    return;
  }
  const then = hazardThen;
  closeHazard();
  if (then) then();
};

$('hazCancel').onclick = closeHazard;

// Escape schliesst den Dialog - aber nur ihn, und ohne anzufordern.
$('hazard').addEventListener('keydown', (ev) => {
  if (ev.key === 'Escape') closeHazard();
});
$('btnStart').onclick = () => command('start');
$('btnStop').onclick = () => command('stop');
$('btnEstop').onclick = () => command('estop');
$('btnModeSpeed').onclick = () => command('mode', { value: 'speed' });
$('btnModeThr').onclick = () => command('mode', { value: 'throttle' });
$('btnTestOn').onclick = () =>
  command('test_mode', { value: true, confirm: $('tmConfirm').value.trim() })
    .then((ok) => { if (ok) { $('tmConfirm').value = ''; loadLimits(); } });
$('btnTestOff').onclick = () => command('test_mode', { value: false, confirm: '' });

$('btnSaveRamp').onclick = async () => {
  try {
    const data = await request('/api/config', {
      method: 'POST',
      body: JSON.stringify({ ramp: {
        up_rpm_s: Number($('rampUp').value),
        down_rpm_s: Number($('rampDown').value),
        traverse_rpm_s: Number($('rampTrav').value)
      } })
    });
    toast((data.notes && data.notes.length)
      ? 'Gespeichert, angepasst: ' + data.notes.join(', ')
      : 'Rampen gespeichert', 'good');
    loadConfig();
  } catch (e) { toast(e.message, 'bad'); }
};

/* ---------------------------------------------------------------------
   Reiter
   ------------------------------------------------------------------- */
document.querySelectorAll('.tab').forEach((t) => {
  t.onclick = () => {
    document.querySelectorAll('.tab').forEach((x) => x.classList.remove('active'));
    document.querySelectorAll('.tabpage').forEach((x) => x.classList.remove('active'));
    t.classList.add('active');
    $('tab-' + t.dataset.tab).classList.add('active');
    if (t.dataset.tab === 'log') loadEvents();
    if (t.dataset.tab === 'sys') loadInfo();
    if (t.dataset.tab === 'reso') loadResonance();
    if (t.dataset.tab === 'limits') loadLimits();
    setTimeout(drawAll, 30);
  };
});

/* ---------------------------------------------------------------------
   Sperrbereiche verwalten
   ------------------------------------------------------------------- */
function renderBlocked() {
  const body = $('blockTable').querySelector('tbody');
  body.innerHTML = '';
  blocked.forEach((b, i) => {
    const tr = document.createElement('tr');
    tr.innerHTML =
      '<td>' + fmt(b.lo) + '</td><td>' + fmt(b.hi) + '</td>' +
      '<td>' + (b.auto ? 'Resonanzlauf' : 'manuell') +
      (b.label ? '<br><span class="muted small">' + escapeHtml(b.label) + '</span>' : '') +
      '</td><td class="nowrap"><button class="btn small" data-del="' + i + '">Löschen</button></td>';
    body.appendChild(tr);
  });
  body.querySelectorAll('[data-del]').forEach((b) => {
    b.onclick = () => blockedAction('delete', { index: Number(b.dataset.del) });
  });
  renderBandOverlay();
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"]/g, (c) =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

async function blockedAction(action, extra) {
  try {
    const data = await request('/api/blocked', {
      method: 'POST',
      body: JSON.stringify(Object.assign({ action }, extra || {}))
    });
    blocked = data.ranges || [];
    nMin = data.n_min; nMax = data.n_max; snapMargin = data.snap_margin;
    renderBlocked();
    toast('Sperrbereiche gespeichert', 'good');
  } catch (e) { toast(e.message, 'bad'); }
}

$('btnAddBlock').onclick = () => blockedAction('add', {
  lo: Number($('newLo').value), hi: Number($('newHi').value),
  label: $('newLabel').value.trim()
});
$('btnClearAuto').onclick = () => blockedAction('clear_auto');
$('btnClearAll').onclick = () => {
  if (confirm('Wirklich alle Sperrbereiche löschen?')) blockedAction('clear_all');
};

async function loadBlocked() {
  const data = await request('/api/blocked');
  blocked = data.ranges || [];
  nMin = data.n_min; nMax = data.n_max; snapMargin = data.snap_margin;
  $('snapMargin').textContent = fmt(snapMargin);
  spSlider.min = Math.round(nMin);
  $('scaleMin').textContent = fmt(nMin);
  renderBlocked();
}

/* ---------------------------------------------------------------------
   Resonanzlauf
   ------------------------------------------------------------------- */
function resEstimate() {
  const from = Number($('resFrom').value), to = Number($('resTo').value);
  const step = Number($('resStep').value);
  const settle = Number($('resSettle').value), meas = Number($('resMeas').value);
  if (!(step > 0) || !(to > from)) { $('resEstimate').textContent = ''; return; }
  const steps = Math.floor((to - from) / step) + 1;
  // je Stufe: Anfahren (grob 2 s) + beruhigen + messen
  const seconds = steps * (2 + settle / 1000 + meas / 1000);
  $('resEstimate').textContent = steps + ' Stufen, Dauer etwa ' +
    Math.round(seconds / 60) + ' min. Nach dem Lauf werden die ' +
    'Vorschläge angezeigt und erst auf Bestätigung übernommen.';
}
['resFrom', 'resTo', 'resStep', 'resSettle', 'resMeas'].forEach((id) =>
  $(id).addEventListener('input', resEstimate));

$('btnResStart').onclick = async () => {
  try {
    await request('/api/config', {
      method: 'POST',
      body: JSON.stringify({ resonance: {
        n_from_rpm: Number($('resFrom').value),
        n_to_rpm: Number($('resTo').value),
        n_step_rpm: Number($('resStep').value),
        settle_ms: Number($('resSettle').value),
        measure_ms: Number($('resMeas').value)
      } })
    });
    await request('/api/resonance', {
      method: 'POST', body: JSON.stringify({ action: 'start' })
    });
    toast('Resonanzlauf gestartet', 'good');
  } catch (e) { toast(e.message, 'bad'); }
};
$('btnResAbort').onclick = async () => {
  try {
    await request('/api/resonance', {
      method: 'POST', body: JSON.stringify({ action: 'abort' })
    });
    toast('Abbruch angefordert');
  } catch (e) { toast(e.message, 'bad'); }
};
$('btnResApply').onclick = async () => {
  if (!confirm('Gefundene Bänder als Sperrbereiche übernehmen?')) return;
  try {
    await request('/api/resonance', {
      method: 'POST', body: JSON.stringify({ action: 'apply', replace: true })
    });
    toast('Übernommen', 'good');
    loadBlocked();
  } catch (e) { toast(e.message, 'bad'); }
};
$('btnResReload').onclick = () => loadResonance();

async function loadResonance() {
  try {
    const data = await request('/api/resonance');
    resonanceData = data;
    resonanceData._phase = data.phase;
    const steps = data.steps || [];
    const bands = data.bands || [];
    $('resSummary').textContent = steps.length
      ? steps.length + ' Stufen gemessen, Grundlinie ' +
        fmt(data.baseline_rms_g, 3) + ' g, ' + bands.length +
        ' auffällige Bereiche: ' +
        bands.map((b) => fmt(b.lo) + '–' + fmt(b.hi)).join(', ')
      : 'Noch kein Lauf durchgeführt.';
    $('btnResApply').disabled = (bands.length === 0);

    const body = $('resTable').querySelector('tbody');
    body.innerHTML = '';
    steps.forEach((s) => {
      const tr = document.createElement('tr');
      if (s.flag) tr.className = 'flag';
      tr.innerHTML = '<td>' + fmt(s.n_set) + '</td><td>' + fmt(s.rms, 3) +
        '</td><td>' + fmt(s.o1, 3) + '</td><td>' + fmt(s.ob, 3) +
        '</td><td>' + fmt(s.i, 2) + '</td><td>' + fmt(s.t, 1) +
        '</td><td class="muted small">' + escapeHtml(s.why || '') + '</td>';
      body.appendChild(tr);
    });
    drawResonance();
  } catch (e) { /* stillschweigend - Reiter kann offen sein ohne Lauf */ }
}

/* ---------------------------------------------------------------------
   Grenzwerte
   ------------------------------------------------------------------- */
const LIMIT_TEXT = {
  n_nominal_rpm: ['Nenndrehzahl', '1/min'],
  n_max_normal_rpm: ['Höchstdrehzahl Normalbetrieb', '1/min'],
  n_max_test_rpm: ['Höchstdrehzahl Prüfmodus', '1/min'],
  n_min_run_rpm: ['Mindestdrehzahl', '1/min'],
  n_trip_margin_pct: ['Abschaltzuschlag', '%'],
  vib_rms_warn_g: ['Vibration Warnung', 'g'],
  vib_rms_trip_g: ['Vibration Abschaltung', 'g'],
  vib_jump_g: ['Vibrationssprung', 'g'],
  vib_jump_window_ms: ['Sprungfenster', 'ms'],
  temp_warn_c: ['Temperatur Warnung', '°C'],
  temp_trip_c: ['Temperatur Abschaltung', '°C'],
  current_warn_a: ['Strom Warnung', 'A'],
  current_trip_a: ['Strom Abschaltung', 'A'],
  voltage_min_v: ['Spannung Minimum', 'V'],
  voltage_max_v: ['Spannung Maximum', 'V'],
  hall_timeout_ms: ['Drehzahlsignal fehlt ab', 'ms'],
  watchdog_ms: ['Totmann', 'ms'],
  arming_hold_ms: ['Arming-Haltezeit', 'ms'],
  sensor_timeout_ms: ['Sensorausfall ab', 'ms'],
  throttle_max_pct: ['Gas Obergrenze (hart)', '%'],
  throttle_min_pct: ['Gas Untergrenze', '%'],
  throttle_at_nominal_pct: ['Gas bei Nenndrehzahl (0 = gerechnet)', '%'],
  overspeed_factor: ['Überdrehzahlfaktor Prüfmodus', '']
};

async function loadLimits() {
  limits = await request('/api/limits');
  const body = $('limitTable').querySelector('tbody');
  body.innerHTML = '';
  for (const key of Object.keys(LIMIT_TEXT)) {
    if (limits[key] === undefined) continue;
    const [name, unit] = LIMIT_TEXT[key];
    const tr = document.createElement('tr');
    tr.innerHTML = '<td>' + name + '</td><td class="nowrap"><b>' +
      limits[key] + '</b> ' + unit + '</td>';
    body.appendChild(tr);
  }
  // Der Pruefmodus wirkt je Ausbaustufe verschieden: mit
  // Drehzahlregelung hebt er die Hoechstdrehzahl, ohne sie nur die
  // Gasgrenze. Beides steht hier im Klartext, damit niemand glaubt,
  // in Stufe 1 werde eine Drehzahl ueberwacht.
  const factor = limits.overspeed_factor || 1.2;
  $('tmText').innerHTML = features.speed_control
    ? 'Hebt die Höchstdrehzahl von <b>' + fmt(limits.n_max_normal_rpm) +
      '</b> auf <b>' + fmt(limits.n_max_test_rpm) + '</b> 1/min. ' +
      'Nur mit montiertem Containment und aus sicherer Entfernung fahren. ' +
      'Zur Bestätigung <code>UEBERDREHZAHL</code> eintippen.'
    : 'Ohne Drehzahlmessung hebt der Prüfmodus allein die Gasgrenze, von ' +
      '<b>' + fmt(limits.throttle_limit_pct || 0, 1) + ' %</b> auf <b>' +
      fmt(limits.throttle_limit_test_pct || 0, 1) + ' %</b> – rechnerisch ' +
      fmt(limits.n_nominal_rpm) + ' statt ' +
      fmt(limits.n_nominal_rpm * factor) + ' 1/min. ' +
      '<b>Es wird dabei keine Drehzahl überwacht.</b> ' +
      'Nur mit montiertem Containment und aus sicherer Entfernung fahren. ' +
      'Zur Bestätigung <code>UEBERDREHZAHL</code> eintippen.';
}

$('btnLimitEdit').onclick = () => {
  $('limitJson').value = JSON.stringify(limits, null, 2);
  $('limitEditBox').hidden = false;
};
$('btnLimitCancel').onclick = () => { $('limitEditBox').hidden = true; };
$('btnLimitSave').onclick = async () => {
  try {
    const parsed = JSON.parse($('limitJson').value);
    const data = await request('/api/config', {
      method: 'POST', body: JSON.stringify({ limits: parsed })
    });
    $('limitNotes').textContent = (data.notes && data.notes.length)
      ? 'Von der Firmware angepasst: ' + data.notes.join(', ')
      : 'Alle Werte übernommen.';
    await loadLimits();
    toast('Grenzwerte gespeichert', 'good');
  } catch (e) { toast(e.message, 'bad'); }
};

let pidInfo = {};

async function loadConfig() {
  const cfg = await request('/api/config');
  pidInfo = { blade_count: cfg.sensors.blade_count };
  limits.motor_kv = cfg.pid.motor_kv;
  limits.supply_v = cfg.pid.supply_v;
  limits.n_nominal_rpm = cfg.limits ? cfg.limits.n_nominal_rpm : limits.n_nominal_rpm;
  // Totband und Kennlinie aus der Konfiguration uebernehmen - die
  // Oberflaeche rechnet damit dasselbe wie das Geraet.
  if (cfg.limits && cfg.limits.throttle_min_run_pct !== undefined) {
    minRunPct = cfg.limits.throttle_min_run_pct;
  }
  curvePts = Array.isArray(cfg.curve) ? cfg.curve.slice() : [];
  // Sprachvorgabe des Geraets - aber nur fuer einen Browser, der noch
  // nichts gewaehlt hat. Wer umgeschaltet hat, soll nicht beim
  // naechsten Laden wieder umgestellt werden.
  if (!localStorage.getItem('wk_lang') && cfg.net && cfg.net.language) {
    setLang(cfg.net.language, false);
    applyProject(projectInfo);
  }
  applyReleaseConfig(cfg.release || {});
  applyGuards(cfg.guards || {});
  applyVariant(cfg.variant || '');
  $('rampUp').value = cfg.ramp.up_rpm_s;
  $('rampDown').value = cfg.ramp.down_rpm_s;
  $('rampTrav').value = cfg.ramp.traverse_rpm_s;
  $('resFrom').value = cfg.resonance.n_from_rpm;
  $('resTo').value = cfg.resonance.n_to_rpm;
  $('resStep').value = cfg.resonance.n_step_rpm;
  $('resSettle').value = cfg.resonance.settle_ms;
  $('resMeas').value = cfg.resonance.measure_ms;
  resEstimate();

  const body = $('pidTable').querySelector('tbody');
  body.innerHTML = '';
  const rows = [
    ['Kp', cfg.pid.kp, '%/(1/min)'],
    ['Ki', cfg.pid.ki, '%/(1/min·s)'],
    ['Kd', cfg.pid.kd, '%/((1/min)/s)'],
    ['D-Filter', cfg.pid.d_filter_tau_s, 's'],
    ['Vorsteuerung', cfg.pid.feed_forward ? 'ein' : 'aus', ''],
    ['Motor KV', cfg.pid.motor_kv, '1/min/V'],
    ['Versorgung', cfg.pid.supply_v, 'V'],
    ['Vorsteuerfaktor', cfg.pid.ff_scale, ''],
    ['Rampe hoch', cfg.ramp.up_rpm_s, '1/min/s'],
    ['Rampe runter', cfg.ramp.down_rpm_s, '1/min/s'],
    ['Durchfahren', cfg.ramp.traverse_rpm_s, '1/min/s'],
    ['Abtastrate Vibration', cfg.sensors.adxl_odr_hz, 'Hz'],
    ['Analysefenster', cfg.sensors.adxl_window, 'Werte'],
    ['Schaufelzahl', cfg.sensors.blade_count, ''],
    ['Grundlinienfenster', cfg.resonance.baseline_window_steps, 'Stufen'],
    ['I²C-Takt', cfg.sensors.i2c_hz / 1000, 'kHz'],
    ['Gas bei Nenndrehzahl',
     cfg.limits.throttle_at_nominal_pct > 0
       ? cfg.limits.throttle_at_nominal_pct + ' (gemessen)'
       : 'gerechnet', '%'],
    ['Gasgrenze hart', cfg.limits.throttle_max_pct, '%'],
    ['Überdrehzahlfaktor', cfg.limits.overspeed_factor, '']
  ];
  for (const [k, v, u] of rows) {
    const tr = document.createElement('tr');
    tr.innerHTML = '<td>' + k + '</td><td class="nowrap"><b>' + v + '</b> ' + u + '</td>';
    body.appendChild(tr);
  }
}

/* ---------------------------------------------------------------------
   Ereignisse
   ------------------------------------------------------------------- */
/// Alle bisher angezeigten Ereignisse, damit beim Sprachwechsel neu
/// gezeichnet werden kann, ohne sie vom Geraet nachzuladen.
let eventItems = [];

function addEvents(items) {
  for (const e of items) {
    if (e.seq <= lastEventSeq) continue;
    eventItems.push(e);
  }
  const maxSeq = items.reduce((m, e) => Math.max(m, e.seq), lastEventSeq);
  lastEventSeq = maxSeq;
  while (eventItems.length > 200) eventItems.shift();
  renderEvents();
}

function renderEvents() {
  const list = $('eventList');
  if (!list) return;
  list.innerHTML = '';
  const loc = (lang === 'en') ? 'en-GB' : 'de-DE';
  for (const e of eventItems) {
    const li = document.createElement('li');
    li.className = e.level;
    const when = e.epoch_ms
      ? new Date(e.epoch_ms).toLocaleTimeString(loc)
      : '+' + (e.uptime_ms / 1000).toFixed(1) + ' s';
    li.innerHTML = '<time>' + when + ' · ' + escapeHtml(e.code) + '</time>' +
                   escapeHtml(tEvent(e.code, e.text));
    list.insertBefore(li, list.firstChild);
  }
}

async function loadEvents() {
  const items = await request('/api/events');
  eventItems = [];
  lastEventSeq = 0;
  addEvents(items.slice().reverse());
}

/* ---------------------------------------------------------------------
   System
   ------------------------------------------------------------------- */
async function loadInfo() {
  const d = await request('/api/info');
  // Auch nach dem Neuladen der Seite: /api/info ist die einzige
  // Antwort, die die Oberfläche dann noch holt.
  showPasswordHint(d.password_is_initial);
  if (d.features) applyFeatures(d.features);
  if (d.project) applyProject(d.project);
  if (d.approved) approved = d.approved;
  // Die gerechneten Gasgrenzen stehen in /api/info, nicht in /api/limits
  // (sie sind abgeleitet, nicht eingestellt).
  limits.throttle_limit_pct = d.throttle_limit_pct;
  limits.throttle_limit_test_pct = d.throttle_limit_test_pct;
  // Welche Werte die Anzeige kennt, sagt das Gerät. Zwei Listen
  // liefen auseinander, und die falsche stünde dann zur Auswahl.
  if (Array.isArray(d.display_keys)) {
    displayKeys = d.display_keys.slice();
    renderValueList();
  }
  const body = $('infoTable').querySelector('tbody');
  body.innerHTML = '';
  const rows = [
    ['Firmware', d.firmware],
    ['Chip', d.chip + ', ' + d.cores + ' Kerne'],
    ['Flash', d.flash_kb + ' kB, Programm ' + d.sketch_kb + ' kB, frei ' +
      d.sketch_free_kb + ' kB'],
    ['PSRAM', d.psram_kb + ' kB'],
    ['Dateisystem', d.fs_used_kb + ' von ' + d.fs_total_kb + ' kB'],
    ['Netz', d.net.text],
    ['Clients', d.net.clients],
    ['Ausbaustufe', 'Stufe ' + d.stage + ' – ' +
      (d.features.speed_control ? 'Drehzahlregelung' : 'nur Gasvorgabe') +
      (d.build_env ? ' (' + d.build_env + ')' : '')],
    // Laufzeit und Startgrund stehen bewusst weit oben: Wer wegen
    // dauernder Neuanmeldungen hier nachsieht, soll nicht scrollen.
    ['Laufzeit', fmtDuration(d.boot ? d.boot.uptime_s : 0)],
    ['Letzter Start', d.boot
      ? d.boot.text + (d.boot.suspicious ? ' ⚠' : '')
      : '–'],
    ['Neustarts seit Einschalten', d.boot
      ? (d.boot.restarts + (d.boot.supply_suspect
          ? ' – Versorgung prüfen (DC/DC, Masse, Querschnitt)' : ''))
      : '–'],
    ['Gasgrenze', fmt(d.throttle_limit_pct, 1) + ' % normal, ' +
      fmt(d.throttle_limit_test_pct, 1) + ' % im Prüfmodus'],
    ['I²C', d.sensors.i2c_hz ? (d.sensors.i2c_hz / 1000) + ' kHz' : 'nicht benutzt'],
    // "nicht bestückt" heißt: Der Treiber ist nicht einmal
    // einkompiliert. Das ist keine Störung, sondern die Ausbaustufe.
    ['INA226', sensorState(d.sensors.ina_built, d.sensors.ina226,
      'erkannt, CAL ' + d.sensors.ina_cal)],
    ['ADXL345', sensorState(d.sensors.adxl_built, d.sensors.adxl345,
      'erkannt auf 0x' + (d.sensors.adxl_addr || 0).toString(16) + ', ' +
      d.sensors.adxl_odr_hz + ' Hz')],
    ['Schaufelordnung', !d.sensors.adxl_built ? 'nicht bestückt'
      : (d.sensors.blade_order_measurable
          ? 'messbar bis ' + fmt(d.sensors.adxl_aliasfree_rpm) + ' 1/min'
          : 'NICHT messbar (nur bis ' + fmt(d.sensors.adxl_aliasfree_rpm) +
            ' 1/min) – wird nicht ausgewertet')],
    ['DS18B20', sensorState(d.sensors.ds18b20_built, d.sensors.ds18b20,
      'erkannt, ' + d.sensors.ds18b20_rom)],
    ['Hall', !d.sensors.hall_built ? 'nicht bestückt'
      : (d.sensors.hall_pulses + ' Impulse, ' + d.sensors.hall_glitches +
         ' verworfen')],
    ['Vibrationsfenster', !d.sensors.adxl_built && !d.sensors.simulate
      ? '–'
      : d.sensors.vib_windows + ', ' + d.sensors.vib_overruns + ' FIFO-Überläufe'],
    ['Simulation', d.sensors.simulate
      ? 'EIN – alle Messgrößen kommen aus dem Modell' : 'aus'],
    ['Laufzeit', Math.floor(d.runtime.uptime_s / 60) + ' min'],
    ['Regeltakte', d.runtime.control_ticks + ', ' + d.runtime.control_overruns +
      ' Überschreitungen, max ' + d.runtime.max_tick_us + ' µs'],
    ['Heap', d.runtime.free_heap + ' B (min ' + d.runtime.min_free_heap + ')'],
    ['Messdaten', d.runtime.csv_rows + ' von ' + d.runtime.csv_capacity + ' Zeilen']
  ];
  for (const [k, v] of rows) {
    const tr = document.createElement('tr');
    tr.innerHTML = '<td>' + k + '</td><td>' + escapeHtml(String(v)) + '</td>';
    body.appendChild(tr);
  }
  $('csvRows').textContent = d.runtime.csv_rows;
  $('csvCap').textContent = d.runtime.csv_capacity;
}

function sensorState(built, present, detail) {
  if (!built) return 'nicht bestückt (Ausbaustufe)';
  return present ? detail : 'NICHT erkannt';
}

$('btnInfo').onclick = () => loadInfo();
$('btnSimOn').onclick = () =>
  command('simulate', { value: true }).then((ok) => { if (ok) reload(); });
$('btnSimOff').onclick = () =>
  command('simulate', { value: false }).then((ok) => { if (ok) reload(); });

// Passwort ändern: der einzige Weg, seit der Zwangsdialog weg ist.
// "bisher" ist Pflicht - das Gerät verlangt es, und raten lässt es
// sich hier nicht mehr, weil die Oberfläche kein Passwort mehr
// zwischenspeichert.
$('btnPw').onclick = async () => {
  const old = $('pwOld').value;
  const fresh = $('pwNew').value;
  if (!old) { toast(t('pw_old_needed'), 'bad'); $('pwOld').focus(); return; }
  if (fresh.length < 8) { toast(t('pw_too_short'), 'bad'); $('pwNew').focus(); return; }
  try {
    await request('/api/password', {
      method: 'POST',
      body: JSON.stringify({ old: old, new: fresh })
    });
    $('pwOld').value = ''; $('pwNew').value = '';
    localStorage.removeItem('wk_token');
    token = '';
    showLogin(t('pw_changed'));
  } catch (e) { toast(e.message, 'bad'); }
};

// Selbsttest der Anzeige. Derselbe Ablauf wie Taste 't' an der
// seriellen Konsole - die Touch-Rohwerte erscheinen allerdings nur
// dort; hier bleibt das Ergebnis im Ereignisprotokoll.
$('selftestBtn').onclick = async () => {
  try {
    await request('/api/display/selftest', { method: 'POST' });
    toast(t('selftest_started'));
    // Nach dem Ende das Protokoll nachladen - der Eintrag
    // display.selftest trägt das Ergebnis.
    setTimeout(() => { loadEvents().catch(() => {}); }, 21000);
  } catch (e) {
    toast(e.message || t('selftest_busy'), 'bad');
  }
};

$('btnRestart').onclick = async () => {
  if (!confirm('Gerät neu starten? Der Motor wird gesperrt.')) return;
  try { await request('/api/restart', { method: 'POST' }); } catch (e) {}
  toast('Neustart läuft …');
};

$('btnCsv').onclick = () => downloadWithToken('/api/data.csv', 'windkanal-messdaten.csv');
$('btnLogDl').onclick = (ev) => {
  ev.preventDefault();
  downloadWithToken('/api/events.log', 'windkanal-ereignisse.log');
};

/** Download mit Bearer-Token: ohne Token in der Adresszeile. */
async function downloadWithToken(path, filename) {
  try {
    toast('Datei wird erzeugt …');
    const response = await fetch(api(path), {
      headers: { 'Authorization': 'Bearer ' + token }
    });
    if (!response.ok) throw new Error('HTTP ' + response.status);
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = filename;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
    toast('Fertig: ' + filename, 'good');
  } catch (e) { toast('Download fehlgeschlagen: ' + e.message, 'bad'); }
}

/* --- OTA --- */
function otaUpload(input, path, what) {
  input.onchange = () => {
    const file = input.files[0];
    if (!file) return;
    if (!confirm(what + ' hochladen und Gerät neu starten?')) {
      input.value = ''; return;
    }
    const form = new FormData();
    form.append('file', file, file.name);
    const xhr = new XMLHttpRequest();
    xhr.open('POST', api(path));
    xhr.setRequestHeader('Authorization', 'Bearer ' + token);
    $('otaProgWrap').hidden = false;
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable) {
        $('otaProg').style.width = Math.round(e.loaded / e.total * 100) + '%';
      }
    };
    xhr.onload = () => {
      $('otaMsg').textContent = (xhr.status === 200)
        ? what + ' geschrieben – das Gerät startet neu. Seite in etwa ' +
          '20 Sekunden neu laden.'
        : 'Fehlgeschlagen: ' + xhr.responseText;
      input.value = '';
    };
    xhr.onerror = () => { $('otaMsg').textContent = 'Übertragung abgebrochen.'; };
    xhr.send(form);
  };
}
otaUpload($('otaFw'), '/api/ota', 'Firmware');
otaUpload($('otaFs'), '/api/ota/fs', 'Oberfläche');

/* ---------------------------------------------------------------------
   Diagramme (Canvas, ohne Bibliothek)
   ------------------------------------------------------------------- */
const HISTORY = 240;     // bei 10 Hz Telemetrie und 2 Hz Ablage: 2 min
const hist = { t: [], n: [], nset: [], thr: [], p: [], i: [], v: [], temp: [] };
let lastHistMs = 0;

function pushChart(d) {
  const now = d.ms || Date.now();
  if (now - lastHistMs < 500) return;     // 2 Hz reicht fuer die Kurven
  lastHistMs = now;
  hist.t.push(now / 1000);
  hist.n.push(d.n_act || 0);
  hist.nset.push(d.n_cmd || 0);
  hist.thr.push(d.thr || 0);
  hist.p.push(d.p || 0);
  hist.i.push(d.i || 0);
  hist.v.push(d.vib || 0);
  hist.temp.push(d.temp || 0);
  for (const k of Object.keys(hist)) {
    while (hist[k].length > HISTORY) hist[k].shift();
  }
  if ($('tab-meas').classList.contains('active')) drawAll();
}

function prepare(canvas) {
  const ratio = window.devicePixelRatio || 1;
  const width = canvas.clientWidth || 320;
  // Die Sollhoehe beim ersten Aufruf merken: canvas.height ueberschreibt
  // das height-Attribut. Wer es danach wieder liest, bekommt auf
  // Bildschirmen mit Skalierung (Faktor > 1) jedes Mal das Vielfache -
  // die Diagramme wuchsen mit jedem neuen Messwert ins Endlose.
  if (!canvas.dataset.h) canvas.dataset.h = canvas.getAttribute('height') || '150';
  const height = Number(canvas.dataset.h);
  canvas.style.height = height + 'px';
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  const ctx = canvas.getContext('2d');
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  ctx.clearRect(0, 0, width, height);
  return { ctx, width, height };
}

function drawSeries(canvas, series, opts) {
  const { ctx, width, height } = prepare(canvas);
  const pad = { l: 44, r: 8, t: 8, b: 18 };
  const w = width - pad.l - pad.r, h = height - pad.t - pad.b;

  let lo = opts && opts.min !== undefined ? opts.min : Infinity;
  let hi = opts && opts.max !== undefined ? opts.max : -Infinity;
  let count = 0;
  for (const s of series) {
    count = Math.max(count, s.data.length);
    for (const v of s.data) { if (v < lo) lo = v; if (v > hi) hi = v; }
  }
  if (!isFinite(lo) || !isFinite(hi) || count < 2) {
    ctx.fillStyle = '#93a4b4';
    ctx.font = '13px system-ui';
    ctx.fillText('noch keine Daten', pad.l, pad.t + h / 2);
    return;
  }
  if (hi - lo < 1e-6) { hi = lo + 1; }
  const span = hi - lo;
  const floor = (opts && opts.min !== undefined) ? opts.min : -Infinity;
  lo = Math.max(lo - span * 0.1, floor);
  hi += span * 0.1;

  const x = (i) => pad.l + (i / (count - 1)) * w;
  const y = (v) => pad.t + h - ((v - lo) / (hi - lo)) * h;

  // Raster und Achsenbeschriftung
  ctx.strokeStyle = '#2e3b47';
  ctx.fillStyle = '#93a4b4';
  ctx.font = '11px system-ui';
  ctx.lineWidth = 1;
  for (let g = 0; g <= 4; ++g) {
    const value = lo + (hi - lo) * g / 4;
    const yy = Math.round(y(value)) + 0.5;
    ctx.beginPath(); ctx.moveTo(pad.l, yy); ctx.lineTo(pad.l + w, yy); ctx.stroke();
    ctx.fillText(value.toFixed(opts && opts.digits !== undefined ? opts.digits : 0),
                 4, yy + 4);
  }

  // Grenzlinien
  if (opts && opts.marks) {
    for (const m of opts.marks) {
      if (m.value === undefined || m.value < lo || m.value > hi) continue;
      ctx.strokeStyle = m.color;
      ctx.setLineDash([5, 4]);
      const yy = Math.round(y(m.value)) + 0.5;
      ctx.beginPath(); ctx.moveTo(pad.l, yy); ctx.lineTo(pad.l + w, yy); ctx.stroke();
      ctx.setLineDash([]);
    }
  }

  for (const s of series) {
    if (s.data.length < 2) continue;
    ctx.strokeStyle = s.color;
    ctx.lineWidth = s.width || 2;
    if (s.dash) ctx.setLineDash(s.dash); else ctx.setLineDash([]);
    ctx.beginPath();
    const offset = count - s.data.length;
    s.data.forEach((v, i) => {
      const px = x(i + offset), py = y(v);
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();
    ctx.setLineDash([]);
  }

  // Legende
  if (opts && opts.legend !== false) {
    let lx = pad.l + 4;
    ctx.font = '11px system-ui';
    for (const s of series) {
      ctx.fillStyle = s.color;
      ctx.fillRect(lx, pad.t + 2, 10, 3);
      ctx.fillStyle = '#93a4b4';
      ctx.fillText(s.name, lx + 14, pad.t + 8);
      lx += 18 + ctx.measureText(s.name).width;
    }
  }
}

function drawAll() {
  // Nur zeichnen, was diese Ausbaustufe hat: Ein Diagramm aus Nullen
  // sieht aus wie eine Messung.
  if (!features.speed) {
    drawSeries($('chartG'), [
      { name: 'Gas %', data: hist.thr, color: '#3da9fc' }
    ], { digits: 0, min: 0, marks: [
      { value: last.thr_limit, color: '#ef4b4b' }
    ] });
  } else {
    drawSeries($('chartN'), [
    { name: 'Ist', data: hist.n, color: '#3da9fc' },
    { name: 'Führung', data: hist.nset, color: '#93a4b4', dash: [4, 3], width: 1.5 }
    ], { digits: 0, marks: [
      { value: limits.n_max_normal_rpm, color: '#f2a33c' },
      { value: last.n_trip, color: '#ef4b4b' }
    ] });
  }

  if (features.power) {
    drawSeries($('chartP'), [
      { name: 'Leistung W', data: hist.p, color: '#37c871' },
      { name: 'Strom A ×10', data: hist.i.map((v) => v * 10), color: '#f2a33c' }
    ], { digits: 0, min: 0 });
  }

  if (features.vibration) {
    drawSeries($('chartV'), [
      { name: 'RMS g', data: hist.v, color: '#d6b8ff' }
    ], { digits: 2, min: 0, marks: [
      { value: limits.vib_rms_warn_g, color: '#f2a33c' },
      { value: limits.vib_rms_trip_g, color: '#ef4b4b' }
    ] });
  }

  if (features.temperature) {
    drawSeries($('chartT'), [
      { name: '°C', data: hist.temp, color: '#ef8a4b' }
    ], { digits: 1, marks: [
      { value: limits.temp_warn_c, color: '#f2a33c' },
      { value: limits.temp_trip_c, color: '#ef4b4b' }
    ] });
  }

  if (features.resonance) drawResonance();
}

/** Resonanzlauf: Vibration ueber der Drehzahl, mit Baendern. */
function drawResonance() {
  const canvas = $('chartR');
  if (!canvas) return;
  const { ctx, width, height } = prepare(canvas);
  const steps = (resonanceData && resonanceData.steps) || [];
  if (steps.length < 2) {
    ctx.fillStyle = '#93a4b4'; ctx.font = '13px system-ui';
    ctx.fillText('noch kein Resonanzlauf', 44, height / 2);
    return;
  }
  const pad = { l: 48, r: 8, t: 8, b: 22 };
  const w = width - pad.l - pad.r, h = height - pad.t - pad.b;
  const nLo = steps[0].n_set, nHi = steps[steps.length - 1].n_set;
  let vHi = 0;
  for (const s of steps) vHi = Math.max(vHi, s.rms, s.o1 || 0, s.ob || 0);
  vHi = vHi * 1.15 || 1;

  const x = (n) => pad.l + ((n - nLo) / Math.max(nHi - nLo, 1)) * w;
  const y = (v) => pad.t + h - (v / vHi) * h;

  // gefundene Baender
  for (const b of (resonanceData.bands || [])) {
    ctx.fillStyle = '#ef4b4b33';
    const a = x(Math.max(b.lo, nLo)), z = x(Math.min(b.hi, nHi));
    ctx.fillRect(a, pad.t, Math.max(z - a, 2), h);
  }

  ctx.strokeStyle = '#2e3b47'; ctx.fillStyle = '#93a4b4'; ctx.font = '11px system-ui';
  for (let g = 0; g <= 4; ++g) {
    const value = vHi * g / 4;
    const yy = Math.round(y(value)) + 0.5;
    ctx.beginPath(); ctx.moveTo(pad.l, yy); ctx.lineTo(pad.l + w, yy); ctx.stroke();
    ctx.fillText(value.toFixed(2), 4, yy + 4);
  }
  ctx.fillText(fmt(nLo) + ' 1/min', pad.l, height - 6);
  ctx.fillText(fmt(nHi), pad.l + w - 30, height - 6);

  const line = (key, color, dash) => {
    ctx.strokeStyle = color; ctx.lineWidth = 2;
    if (dash) ctx.setLineDash(dash); else ctx.setLineDash([]);
    ctx.beginPath();
    steps.forEach((s, i) => {
      const px = x(s.n_set), py = y(s[key] || 0);
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke(); ctx.setLineDash([]);
  };
  line('base', '#93a4b4', [4, 3]);
  line('ob', '#37c871');
  line('o1', '#f2a33c');
  line('rms', '#3da9fc');

  let lx = pad.l + 4;
  const legend = [['RMS', '#3da9fc'], ['1. Ordnung', '#f2a33c'],
                  ['Schaufelordnung', '#37c871'], ['Grundlinie', '#93a4b4']];
  for (const [name, color] of legend) {
    ctx.fillStyle = color; ctx.fillRect(lx, pad.t + 2, 10, 3);
    ctx.fillStyle = '#93a4b4'; ctx.fillText(name, lx + 14, pad.t + 8);
    lx += 18 + ctx.measureText(name).width;
  }
}

/* --- Spektrum --- */
$('btnSpec').onclick = async () => {
  try {
    const d = await request('/api/spectrum');
    if (!d.ok) { toast(d.error || 'kein Spektrum', 'bad'); return; }
    const canvas = $('chartS');
    const { ctx, width, height } = prepare(canvas);
    const pad = { l: 44, r: 8, t: 8, b: 22 };
    const w = width - pad.l - pad.r, h = height - pad.t - pad.b;
    const amp = d.amp || [];
    let hi = 0;
    for (const v of amp) hi = Math.max(hi, v);
    hi = hi * 1.15 || 1;
    const fMax = amp.length * d.bin_hz;

    ctx.strokeStyle = '#2e3b47'; ctx.fillStyle = '#93a4b4'; ctx.font = '11px system-ui';
    for (let g = 0; g <= 4; ++g) {
      const yy = Math.round(pad.t + h - h * g / 4) + 0.5;
      ctx.beginPath(); ctx.moveTo(pad.l, yy); ctx.lineTo(pad.l + w, yy); ctx.stroke();
      ctx.fillText((hi * g / 4).toFixed(3), 4, yy + 4);
    }

    // Marken nur fuer Ordnungen, die unter Nyquist liegen - eine Marke
    // bei 825 Hz in einem Spektrum, das bis 400 Hz reicht, waere
    // irrefuehrend.
    const fRot = (last.n_act || 0) / 60;
    const nyquist = (d.fs_hz || 0) / 2;
    const blade = (features.blade_order && pidInfo.blade_count) || 0;
    const marks = [[1, '#f2a33c'], [2, '#3da9fc']];
    if (blade) marks.push([blade, '#37c871']);
    $('specNote').textContent =
      'Amplitudenspektrum, Hann-Fenster, Abtastrate ' + fmt(d.fs_hz) +
      ' Hz (Nyquist ' + fmt(nyquist) + ' Hz). Die Marken zeigen die ' +
      'Ordnungen der aktuellen Drehzahl' +
      (blade ? '.' : '. Die Schaufelordnung liegt über Nyquist und wird ' +
                     'nicht ausgewertet.');
    for (const [order, color] of marks) {
      const f = fRot * order;
      if (f <= 0 || f > fMax || f >= nyquist) continue;
      const px = pad.l + (f / fMax) * w;
      ctx.strokeStyle = color; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(px, pad.t); ctx.lineTo(px, pad.t + h); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = color;
      ctx.fillText(order + '. Ordn. ' + f.toFixed(0) + ' Hz', px + 3, pad.t + 12);
    }

    ctx.strokeStyle = '#d6b8ff'; ctx.lineWidth = 1.5;
    ctx.beginPath();
    amp.forEach((v, k) => {
      const px = pad.l + (k / Math.max(amp.length - 1, 1)) * w;
      const py = pad.t + h - (v / hi) * h;
      if (k === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();
    ctx.fillStyle = '#93a4b4';
    ctx.fillText('0 Hz', pad.l, height - 6);
    ctx.fillText(fMax.toFixed(0) + ' Hz', pad.l + w - 42, height - 6);
  } catch (e) { toast(e.message, 'bad'); }
};

window.addEventListener('resize', () => setTimeout(drawAll, 50));

/* ---------------------------------------------------------------------
   Start
   ------------------------------------------------------------------- */
/** Alle Stammdaten neu holen - ohne die WebSocket-Verbindung anzufassen. */
async function reload() {
  await loadLimits();
  await loadBlocked();
  await loadConfig();
  await loadInfo();
  await loadEvents();
  // Die Ausbaustufe kann sich geaendert haben (Simulation): Verlauf
  // verwerfen, damit keine gerechneten und gemessenen Werte in einer
  // Kurve stehen.
  for (const k of Object.keys(hist)) hist[k].length = 0;
}

async function boot() {
  try {
    await reload();
    connect();
  } catch (e) {
    if (e.message !== 'unauthorized') toast(e.message, 'bad');
  }
}

// Sprache noch vor allem anderen: Die Anmeldemaske ist das erste, was
// jemand sieht, und sie soll nicht erst auf Deutsch aufblitzen.
setLang(lang || 'de', lang !== '');

if (token) {
  $('login').style.display = 'none';
  boot();
} else {
  showLogin();
}


/* ---------------------------------------------------------------------
   Schutzeinrichtungen

   In Stufe 1 gibt es den Eingang nicht, und dann steht hier auch
   nichts. Erst wer ihn einschaltet, bekommt eine Zeile - sonst waere
   die Oberflaeche voller Angaben ueber Hardware, die niemand hat.
   --------------------------------------------------------------------- */
let guardsCfg = {};

function applyGuards(g) {
  guardsCfg = g || {};
  const row = $('guardRow');
  if (row) row.hidden = !guardsCfg.enabled;
}

/* ---------------------------------------------------------------------
   Variante der Stromversorgung

   Rein informativ: Die Elektronik dahinter ist in beiden Varianten
   dieselbe, und die Regelung kennt den Unterschied nicht. Was sich
   unterscheidet, sind die Hinweise - eingebautes Netzteil heisst
   Netzspannung im Kasten.

   Seit Rev. 9 gibt es beide Varianten auch konstruktiv. Die Firmware
   unterscheidet trotzdem nicht - dahinter liegt dieselbe Elektronik.
   Der Wert steuert nur, welcher Hinweis hier erscheint.
   --------------------------------------------------------------------- */
// variantNow steht oben bei den Zustandsvariablen: setLang() laeuft beim
// Start und ruft applyVariant() schon vor dieser Stelle auf (Fehler 16.12.).

function applyVariant(v) {
  variantNow = v || '';
  const el = $('variantState');
  if (!el) return;
  if (v === 'builtin') el.textContent = t('variant_builtin');
  else if (v === 'external') el.textContent = t('variant_external');
  else el.textContent = t('variant_unknown');
  const note = $('variantNote');
  if (note) {
    note.textContent = v === 'builtin' ? t('variant_note_builtin')
                     : v === 'external' ? t('variant_note_external')
                                        : t('variant_note_unknown');
  }
}

/// Wird aus der Telemetrie aufgerufen.
function showGuards(g) {
  const el = $('guardState');
  if (!el || !g) return;
  const row = $('guardRow');
  if (row) row.hidden = !g.enabled;
  if (!g.enabled) { el.textContent = t('guards_off'); el.className = 'muted'; return; }
  el.textContent = g.mounted ? t('guards_ok') : t('guards_open');
  el.className = g.mounted ? 'good' : 'err';
}

/* ---------------------------------------------------------------------
   Hinweis "Standardpasswort aktiv"

   Was hier stand: ein Zwangsdialog. Ein frisches Gerät hatte sein
   Anmeldepasswort gewürfelt, die Firmware lehnte jeden Befehl außer
   Stopp ab, und dieser Dialog war der einzige Weg weiter. Er ließ sich
   nicht wegklicken, weil es nichts zu bedienen gab.

   Warum er weg ist: Er ließ sich auch dann nicht wegklicken, wenn er
   nicht weiterführte - und das war der Normalfall. Das Aufspielen der
   Firmware löscht die Konfiguration, das Gerät würfelt ein neues
   Passwort und zeigt es nur auf der seriellen Konsole. Wer die nicht
   offen hatte, stand vor einem Fenster, das nach dem bisherigen
   Passwort fragte, das niemand kannte.

   Jetzt: ein Streifen in der Kopfzeile, wegklickbar, und das Ändern
   liegt im Reiter System, wo es hingehört.

   Das Wegklicken merkt sich sessionStorage, nicht localStorage: Beim
   nächsten Öffnen der Seite steht der Hinweis wieder da. Ein Hinweis,
   den man einmal wegklickt und nie wieder sieht, ist keiner.
   --------------------------------------------------------------------- */
function showPasswordHint(isDefault) {
  passwordIsDefault = !!isDefault;
  const bar = $('pwHint');
  if (!bar) return;
  const dismissed = sessionStorage.getItem(PW_HINT_DISMISSED) === '1';
  $('pwHintText').textContent = t('pw_default_active');
  $('pwHintClose').title = t('pw_hint_close');
  $('pwHintClose').setAttribute('aria-label', t('pw_hint_close'));
  bar.hidden = !passwordIsDefault || dismissed;
}

$('pwHintClose').onclick = () => {
  sessionStorage.setItem(PW_HINT_DISMISSED, '1');
  $('pwHint').hidden = true;
};

/* ---------------------------------------------------------------------
   Sprachumschalter
   --------------------------------------------------------------------- */
$('langBtn').onclick = () => {
  setLang(lang === 'de' ? 'en' : 'de');
  // Die Dialogtexte haengen nicht am HTML, sondern an t().
  if (!$('hazard').hidden) {
    $('hazTitle').textContent = t('hazard_title');
    $('hazText').textContent = t('hazard_text');
    $('hazCheckText').textContent = t('hazard_check');
    $('hazGo').textContent = t('hazard_go');
    $('hazCancel').textContent = t('hazard_cancel');
  }
  // Der Hinweisstreifen hängt ebenfalls an t() - ohne das stünde er
  // nach dem Umschalten weiter in der alten Sprache da.
  showPasswordHint(passwordIsDefault);
};


/* ---------------------------------------------------------------------
   Freigabe in der Oberflaeche bestaetigen (Uebergangsbetrieb)
   Die Firmware nimmt confirm_release/reject_release nur an, wenn
   "Freigabe auch in der Oberflaeche" eingeschaltet ist. Die Anzeige
   zeigt dieselbe Abfrage; was zuerst bestaetigt, gilt.
   ------------------------------------------------------------------- */
let wpBusy = false;
function updateWebPrompt(r) {
  const box = $('webPrompt');
  const p = r && r.no_display_ok ? r.prompt : null;
  if (!p) { box.hidden = true; $('wpErr').hidden = true; return; }
  const secs = Math.max(0, Math.ceil((p.remaining_ms || 0) / 1000));
  $('wpTitle').textContent = p.reconfirm ? 'Lauf weiter freigeben?' : 'Freigabe bestätigen';
  $('wpText').textContent = p.reconfirm
    ? 'Der Ventilator läuft seit 5 Minuten. Ohne Bestätigung fährt er herunter.'
    : 'Freigabe angefordert' + (p.who ? ' von ' + p.who : '') +
      '. Ventilator sichtbar, Schutzeinrichtungen montiert, niemand in der Rotorebene?';
  $('wpLeft').textContent = secs + ' s';
  if (box.hidden) { box.hidden = false; $('wpYes').focus(); }
}
async function webPromptAnswer(cmd) {
  if (wpBusy) return;
  wpBusy = true;
  $('wpYes').disabled = $('wpNo').disabled = true;
  try {
    const ok = await command(cmd);
    if (ok === false) throw new Error('abgelehnt');
    $('webPrompt').hidden = true;
  } catch (e) {
    $('wpErr').textContent = 'Nicht angenommen: ' + (e && e.message ? e.message : e);
    $('wpErr').hidden = false;
  } finally {
    wpBusy = false;
    $('wpYes').disabled = $('wpNo').disabled = false;
  }
}
$('wpYes').onclick = () => webPromptAnswer('confirm_release');
$('wpNo').onclick = () => webPromptAnswer('reject_release');
