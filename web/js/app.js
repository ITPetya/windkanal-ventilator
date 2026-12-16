import * as THREE from "three";
import { GLTFLoader } from "../vendor/three/jsm/loaders/GLTFLoader.js";
import { OrbitControls } from "../vendor/three/jsm/controls/OrbitControls.js";
import { initSimulation } from "./sim.js";

/* ---------------------------------------------------------------------
 * Grundgeruest
 * ------------------------------------------------------------------- */

const canvas = document.getElementById("viewer");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.localClippingEnabled = true;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x11151a);

const camera = new THREE.PerspectiveCamera(42, 1, 1, 10000);
const assemblyGroup = new THREE.Group();
scene.add(assemblyGroup);

scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x1a1a1a, 1.1));
const keyLight = new THREE.DirectionalLight(0xffffff, 1.4);
keyLight.position.set(300, 420, 520);
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xaecbff, 0.55);
fillLight.position.set(-400, -200, -300);
scene.add(fillLight);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.12;
controls.touches = { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_PAN };
controls.mouseButtons = {
  LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN,
};
controls.screenSpacePanning = true;

function resize() {
  const w = window.innerWidth, h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
}
window.addEventListener("resize", resize);
resize();

const frameHooks = [];
(function animate() {
  requestAnimationFrame(animate);
  for (const f of frameHooks) f();
  controls.update();
  renderer.render(scene, camera);
})();

/* ---------------------------------------------------------------------
 * Material-Darstellung je Werkstoff (muss zu scripts/export_viewer_assets.py
 * passen; die GLBs tragen bereits PBR-Materialien, hier nur die
 * Schnittflaechen-Fuellfarbe je Werkstoff)
 * ------------------------------------------------------------------- */

// Schnittflaechen-Fuellfarbe: Standard je Bauteil (Bauteilfarbe etwas dunkler,
// damit die Schnittkante erkennbar bleibt), wahlweise eine Einheitsfarbe.
// Auswahl im localStorage (privater Modus: try/catch, dann nur fuer die Sitzung).
const CAP_STORE = "wkv.viewer.capColor.v1";
const CAP_DARKEN = 0.62;
let capMode = "part";
let capUnitColor = "#ff8a3d";
try {
  const saved = JSON.parse(localStorage.getItem(CAP_STORE) || "null");
  if (saved) {
    capMode = saved.mode === "unit" ? "unit" : "part";
    if (/^#[0-9a-f]{6}$/i.test(saved.color || "")) capUnitColor = saved.color;
  }
} catch (e) { /* kein localStorage */ }
function saveCapSettings() {
  try { localStorage.setItem(CAP_STORE, JSON.stringify({ mode: capMode, color: capUnitColor })); } catch (e) { /* egal */ }
}
function applyCapColors() {
  const unit = new THREE.Color(capUnitColor);
  for (const p of parts) for (const cap of p.caps) {
    cap.material.color.copy(capMode === "unit" ? unit : cap.userData.partColor);
  }
}

/* ---------------------------------------------------------------------
 * Schnittebene (gemeinsame Clipping-Plane-Liste fuer alle Materialien -
 * Inhalt wird mutiert, nicht neu zugewiesen, damit alle Referenzen aktuell
 * bleiben)
 * ------------------------------------------------------------------- */

const cutPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
const activeClipPlanes = [];
let sectionEnabled = false;
let sectionAxis = "long"; // "long" = Laengsschnitt, "cross" = Querschnitt
let sectionSide = 1; // +1 oder -1
let sectionPos = 50; // 0..100

let modelBounds = new THREE.Box3();

function updateCutPlane() {
  if (sectionAxis === "cross") {
    const zMin = modelBounds.min.z, zMax = modelBounds.max.z;
    const z0 = zMin + (zMax - zMin) * (sectionPos / 100);
    cutPlane.normal.set(0, 0, sectionSide);
    cutPlane.constant = -sectionSide * z0;
  } else {
    const az = (sectionPos / 100) * Math.PI; // 0..180 Grad um die Achse
    const nx = Math.cos(az) * sectionSide, ny = Math.sin(az) * sectionSide;
    cutPlane.normal.set(nx, ny, 0);
    cutPlane.constant = 0;
  }
}

function applySectionState() {
  updateCutPlane();
  activeClipPlanes.length = 0;
  if (sectionEnabled) activeClipPlanes.push(cutPlane);
  for (const p of parts) for (const cap of p.caps) cap.visible = sectionEnabled;
}
// Fuer den Browsertest (docs/viewer_test): Zahl der Fuellflaechen sichtbarer Teile
window.__viewerCapsVisible = () =>
  parts.filter((p) => p.group.visible).reduce((n, p) => n + p.caps.filter((c) => c.visible).length, 0);

/* ---------------------------------------------------------------------
 * Bauteile laden
 * ------------------------------------------------------------------- */

const parts = []; // { meta, group, meshes:[], capMesh, visible }
// Explosion (Rev. 4): je Bauteil Segmente aus assets/parts.json (berechnet in
// scripts/_explosion.py). Die Teile fahren in umgekehrter Montagereihenfolge
// nacheinander heraus; der Regler steuert den Gesamtablauf. Segment
// {t0, t1, v}: Verschiebung, {t0, t1, sxy}: Radiusfaktor (Containment-Blech
// wird zum Herausziehen enger gerollt).

const loader = new GLTFLoader();

function loadPart(meta) {
  return new Promise((resolve, reject) => {
    loader.load(meta.file, (gltf) => {
      const group = new THREE.Group();
      group.name = meta.id;

      const meshes = [];
      gltf.scene.traverse((obj) => {
        if (obj.isMesh) meshes.push(obj);
      });

      const caps = [];
      for (const mesh of meshes) {
        const clear = meta.placeholder || mesh.material.transparent || mesh.material.opacity < 1;
        if (clear) {
          // Durchsichtige Huellen (Platzhalter, PMMA) sollen nichts dahinter verdecken
          mesh.material.depthWrite = false;
          mesh.renderOrder = 5;
        }
        mesh.material.clippingPlanes = activeClipPlanes;
        mesh.material.clipShadows = false;
        group.add(mesh);
        if (clear) continue; // durchsichtige Teile ohne Fuellflaeche

        // Schnittflaechen-Fuellung: Rueckseiten-Kopie derselben Geometrie,
        // als Kind von `mesh` angehaengt, damit sie dessen Transform
        // (Position/Rotation) automatisch mit erbt.
        const cap = new THREE.Mesh(
          mesh.geometry,
          new THREE.MeshBasicMaterial({ side: THREE.BackSide, clippingPlanes: [cutPlane] })
        );
        cap.userData.partColor = mesh.material.color.clone().multiplyScalar(CAP_DARKEN);
        cap.material.color.copy(capMode === "unit" ? new THREE.Color(capUnitColor) : cap.userData.partColor);
        cap.visible = sectionEnabled;
        cap.renderOrder = 10;
        mesh.add(cap);
        caps.push(cap);
      }

      assemblyGroup.add(group);
      if (!meta.systems) meta.systems = ["turbine"];
      parts.push({ meta, group, meshes, caps, visible: true, expl: new THREE.Vector3(), pose: null });
      resolve();
    }, undefined, reject);
  });
}

// Explosionsablaeufe je Ansicht: "turbine" aus parts.json (scripts/_explosion.py),
// "mess", "kanal|<variante>", "alle|<variante>" aus systeme.json
// (scripts/export_viewer_systeme.py). Gleiches Segmentformat, gleiche Logik.
const tracks = {};
let kinematik = null;
let allOrdered = [];
let hasExtra = false;

async function loadAll(manifest, extra) {
  tracks.turbine = {
    stages: (manifest.explosion && manifest.explosion.stages) || [],
    seg: new Map(manifest.parts.map((m) => [m.id, m.explode_segments || []])),
  };
  for (const [key, t] of Object.entries((extra && extra.explosion) || {})) {
    tracks[key] = { stages: t.stages || [], seg: new Map(Object.entries(t.segments || {})) };
  }
  kinematik = (extra && extra.kinematik) || null;
  const ordered = [...manifest.parts].sort((a, b) => a.montage_order - b.montage_order);
  // Zusatzteile (Messeinrichtung, Windkanal) aus assets/systeme/systeme.json,
  // erzeugt von scripts/export_viewer_systeme.py; sie haben keine Montagenummer.
  const extraParts = (extra && extra.parts) || [];
  hasExtra = extraParts.length > 0;
  allOrdered = [...ordered, ...extraParts];
  await Promise.all(allOrdered.map((meta) => loadPart(meta).catch((e) => {
    console.error("Konnte Bauteil nicht laden:", meta.id, e);
  })));
  document.getElementById("systemBar").hidden = !hasExtra;
  applySystem(currentSystem);
  document.getElementById("loading").hidden = true;
  document.body.dataset.ready = "1";
}

/* ---------------------------------------------------------------------
 * Ansichtswahl: Alles / Windkanal / Messeinrichtung / Turbine
 * ------------------------------------------------------------------- */

let currentSystem = "alle";
let currentVariant = "messeinrichtung"; // Messstrecke: Messeinrichtung oder Versuchskammer
const SYSTEM_HINT = {
  kanal: "Durchsichtig: Platzhalter mit Konzeptmaßen, bis die Handkonstruktion als Volumenkörper im Repo liegt. Messstrecke: CAD-Referenz.",
  mess: "Messstrecke 101/102: CAD-Referenz für die Handzeichnung.",
};

function variantOk(p) {
  const v = p.meta.variant;
  if (!v || currentSystem === "turbine") return true;
  if (currentSystem === "mess") return v === "messeinrichtung";
  return v === currentVariant;
}

function inSystem(p) {
  return (currentSystem === "alle" || p.meta.systems.includes(currentSystem)) && variantOk(p);
}

function trackKey() {
  if (currentSystem === "turbine" || currentSystem === "mess") return currentSystem;
  return `${currentSystem}|${currentVariant}`;
}
function currentTrack() {
  return tracks[trackKey()] || tracks.turbine || { stages: [], seg: new Map() };
}

function applySystem(sys) {
  currentSystem = sys;
  document.querySelectorAll("#systemBar .sys-btn").forEach((b) =>
    b.classList.toggle("active", b.dataset.sys === sys));
  document.getElementById("variantBar").hidden = !hasExtra || !(sys === "alle" || sys === "kanal");
  document.querySelectorAll("#variantBar .sys-btn").forEach((b) =>
    b.classList.toggle("active", b.dataset.variant === currentVariant));
  for (const p of parts) p.group.visible = inSystem(p) && p.visible;
  const hint = document.getElementById("systemHint");
  const anyPlaceholder = parts.some((p) => inSystem(p) && p.meta.placeholder);
  hint.textContent = SYSTEM_HINT[sys] || (anyPlaceholder ? "Durchsichtige Teile sind Platzhalter." : "");
  hint.hidden = !hint.textContent;
  buildPartsList(allOrdered.filter((m) => {
    const p = parts.find((q) => q.meta.id === m.id);
    return p && inSystem(p);
  }));
  applySectionState();
  applyExplosion(Number(explodeSlider.value));
  updateExplodeUi();
  frameCamera();
  for (const f of viewHooks) f();
}
const viewHooks = [];

document.querySelectorAll("#systemBar .sys-btn").forEach((b) =>
  b.addEventListener("click", () => applySystem(b.dataset.sys)));
document.querySelectorAll("#variantBar .sys-btn").forEach((b) =>
  b.addEventListener("click", () => { currentVariant = b.dataset.variant; applySystem(currentSystem); }));

function visibleBounds() {
  const box = new THREE.Box3();
  for (const p of parts) if (p.group.visible) box.expandByObject(p.group);
  if (box.isEmpty()) box.setFromObject(assemblyGroup);
  return box;
}

function frameCamera() {
  modelBounds = visibleBounds();
  const sphere = new THREE.Sphere();
  modelBounds.getBoundingSphere(sphere);
  const center = sphere.center;
  const radius = sphere.radius;

  // Aspect-bewusste Einpassung: auf schmalen Hochkant-Handybildschirmen ist
  // das horizontale Sichtfeld viel enger als das vertikale - sonst wird die
  // Baugruppe links/rechts angeschnitten.
  const vFov = THREE.MathUtils.degToRad(camera.fov);
  const hFov = 2 * Math.atan(Math.tan(vFov / 2) * camera.aspect);
  const minFov = Math.min(vFov, hFov);
  const distance = (radius / Math.sin(minFov / 2)) * 1.08;

  controls.target.copy(center);
  // Seitlich-schraeger 3/4-Blick (Triebwerksprofil), nicht axial in die
  // Bohrung hinein, damit beim ersten Laden die ganze Baugruppe zu sehen ist.
  const dir = new THREE.Vector3(1.1, 0.6, 0.5).normalize();
  camera.position.copy(center).addScaledVector(dir, distance);
  camera.near = Math.max(radius * 0.01, 1);
  camera.far = radius * 40;
  camera.updateProjectionMatrix();
  controls.update();
}

/* ---------------------------------------------------------------------
 * Explosionsansicht
 * ------------------------------------------------------------------- */

function ease(p) {
  p = Math.min(Math.max(p, 0), 1);
  return p * p * (3 - 2 * p);
}

function applyExplosion(factorPercent) {
  const f = factorPercent / 100;
  const track = currentTrack();
  for (const p of parts) {
    const segs = track.seg.get(p.meta.id) || [];
    let x = 0, y = 0, z = 0, sxy = 1;
    for (const s of segs) {
      const q = ease((f - s.t0) / (s.t1 - s.t0));
      if (s.v) {
        x += s.v[0] * q; y += s.v[1] * q; z += s.v[2] * q;
      } else if (s.sxy && f >= s.t0) {
        sxy = f <= s.t1 ? s.sxy[0] + (s.sxy[1] - s.sxy[0]) * q : s.sxy[1];
      }
    }
    p.expl.set(x, y, z);
    p.group.scale.set(sxy, sxy, 1);
    updatePartTransform(p);
  }
}

// Lage eines Teils = Explosionsweg + (optional) Drehung um eine feste Achse
// (Polare der Messeinrichtung). Die Drehung des Laufrads setzt sim.js direkt
// an rotation.z; Teile ohne Pose behalten ihre Drehung.
const _tmpV = new THREE.Vector3();
function updatePartTransform(p) {
  if (p.pose) {
    _tmpV.copy(p.pose.pivot).applyQuaternion(p.pose.q);
    p.group.position.copy(p.expl).add(p.pose.pivot).sub(_tmpV);
    p.group.quaternion.copy(p.pose.q);
  } else {
    p.group.position.copy(p.expl);
  }
}
function setPose(id, pivot, axis, angle) {
  const p = parts.find((q) => q.meta.id === id);
  if (!p) return;
  if (!p.pose) p.pose = { pivot: new THREE.Vector3(), axis: new THREE.Vector3(), q: new THREE.Quaternion() };
  p.pose.pivot.fromArray(pivot);
  p.pose.axis.fromArray(axis).normalize();
  p.pose.q.setFromAxisAngle(p.pose.axis, angle);
  updatePartTransform(p);
}
function clearPose(id) {
  const p = parts.find((q) => q.meta.id === id);
  if (!p || !p.pose) return;
  p.pose = null;
  p.group.quaternion.identity();
  updatePartTransform(p);
}

/* ---------------------------------------------------------------------
 * Bauteilliste (UI)
 * ------------------------------------------------------------------- */

const MATERIAL_SWATCH = {
  PETG: "#9a9ea6", PA12: "#eeece4", TOUGH_RESIN: "#3a56c7",
  STAHLBLECH_VERZINKT: "#c3cad0", KAUFTEIL: "#2a2c30",
  TPU68D: "#2f6f8f", GUMMI: "#dbdbd1",
  ELEKTRONIK: "#1a7338",
  PLA: "#e6732a", ALU: "#c7ccd3", STAHL: "#b3b8bf", PMMA: "#bfe6ff",
  HAND: "#ccbd9e", PLATZHALTER: "#73ccf2",
};

function buildPartsList(ordered) {
  const ul = document.getElementById("partsList");
  ul.innerHTML = "";
  for (const meta of ordered) {
    const partObj = parts.find((p) => p.meta.id === meta.id);
    if (!partObj) continue;

    const li = document.createElement("li");
    if (meta.placeholder) li.classList.add("placeholder");

    const swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.style.background = MATERIAL_SWATCH[meta.material] || "#888";

    const label = document.createElement("span");
    label.className = "label";
    const ds = druckstand(meta);
    li.dataset.druck = ds.cat;
    label.innerHTML = `${meta.name.replace(/_/g, " ")}<small>${meta.process} · ${meta.material}${ds.cat === "kauf" && ds.text === "Kaufteil" ? "" : `<span class="druck-text"> · ${ds.text}</span>`}</small>`;
    label.addEventListener("click", () => showInfo(partObj));

    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.checked = partObj.visible;
    cb.addEventListener("change", () => {
      partObj.group.visible = cb.checked;
      partObj.visible = cb.checked;
    });

    li.append(swatch, label, cb);
    ul.appendChild(li);
  }
}

/* ---------------------------------------------------------------------
 * Druckstand (assets/status.json aus docs/Bauteilstatus.md, scripts/export_status.py):
 * gedruckte Teile schimmern gruen, noch nicht gedruckte rot, Kauf- und
 * bestellte Teile bleiben unveraendert.
 * ------------------------------------------------------------------- */
let STATUS = {};
let druckOn = false;
const DRUCK_FARBE = { gedruckt: new THREE.Color(0x22c55e), offen: new THREE.Color(0xef4444) };
function partNr(id) {
  let m = id.match(/^m(\d{3})_/);
  if (m) return m[1];
  m = id.match(/^(\d{2}[A-Z]?)_/);
  return m ? m[1] : null;
}
function druckstand(meta) {
  const id = meta.id;
  if (id.startsWith("k_")) return { cat: "offen", text: "Handkonstruktion, nicht gedruckt" };
  const nr = partNr(id);
  if (!nr || nr === "00" || /^2\d\d$/.test(nr)) return { cat: "kauf", text: "Kaufteil" };
  const s = STATUS[nr];
  if (s === "gedruckt") return { cat: "gedruckt", text: "gedruckt" };
  if (s === "bestellt") return { cat: "kauf", text: "bestellt" };
  return { cat: "offen", text: s ? s + ", nicht gedruckt" : "nicht gedruckt" };
}
function setDruck(on) {
  druckOn = on;
  document.body.classList.toggle("druck-on", on);
  for (const p of parts) {
    const farbe = on ? DRUCK_FARBE[druckstand(p.meta).cat] : null;
    p.druckFarbe = farbe || null;
    for (const m of p.meshes) {
      const mat = m.material;
      if (!mat.emissive) continue;
      if (!m.userData.em0) m.userData.em0 = { c: mat.emissive.clone(), i: mat.emissiveIntensity ?? 1 };
      if (!farbe) { mat.emissive.copy(m.userData.em0.c); mat.emissiveIntensity = m.userData.em0.i; }
    }
  }
}
frameHooks.push(() => {
  if (!druckOn) return;
  const k = 0.22 + 0.12 * Math.sin(performance.now() / 350);
  for (const p of parts) {
    if (!p.druckFarbe) continue;
    for (const m of p.meshes) if (m.material.emissive) { m.material.emissive.copy(p.druckFarbe); m.material.emissiveIntensity = k; }
  }
});
document.getElementById("druckToggle").addEventListener("change", (e) => setDruck(e.target.checked));

document.getElementById("partsShowAll").addEventListener("click", () => {
  for (const p of parts) if (inSystem(p)) { p.group.visible = true; p.visible = true; }
  document.querySelectorAll("#partsList input[type=checkbox]").forEach((c) => (c.checked = true));
});
document.getElementById("partsHideAll").addEventListener("click", () => {
  for (const p of parts) if (inSystem(p)) { p.group.visible = false; p.visible = false; }
  document.querySelectorAll("#partsList input[type=checkbox]").forEach((c) => (c.checked = false));
});

/* ---------------------------------------------------------------------
 * Info-Karte
 * ------------------------------------------------------------------- */

function showInfo(partObj) {
  const m = partObj.meta;
  document.getElementById("infoName").textContent = m.name.replace(/_/g, " ");
  document.getElementById("infoMaterial").textContent = m.material;
  document.getElementById("infoProcess").textContent = m.process;
  document.getElementById("infoBbox").textContent =
    `${m.bbox_mm.x} × ${m.bbox_mm.y} × ${m.bbox_mm.z} mm`;
  document.getElementById("infoOrder").textContent = m.montage_order != null ? `${m.montage_order}` : "—";
  const noteDt = document.getElementById("infoNoteDt"), noteDd = document.getElementById("infoNote");
  noteDd.textContent = m.note || "";
  noteDt.hidden = noteDd.hidden = !m.note;
  openSheet("infoCard");
}

/* ---------------------------------------------------------------------
 * Tap-Erkennung im 3D-View (Raycast), ohne die Orbit-Steuerung zu stoeren
 * ------------------------------------------------------------------- */

const raycaster = new THREE.Raycaster();
const pointerNdc = new THREE.Vector2();
let downInfo = null;

canvas.addEventListener("pointerdown", (ev) => {
  if (ev.isPrimary === false) { downInfo = null; return; }
  downInfo = { x: ev.clientX, y: ev.clientY, t: performance.now(), multi: false };
});
canvas.addEventListener("pointermove", (ev) => {
  if (downInfo && ev.buttons && !ev.isPrimary) downInfo.multi = true;
});
canvas.addEventListener("pointerup", (ev) => {
  if (!downInfo || downInfo.multi) { downInfo = null; return; }
  const dx = ev.clientX - downInfo.x, dy = ev.clientY - downInfo.y;
  const dt = performance.now() - downInfo.t;
  downInfo = null;
  if (Math.hypot(dx, dy) > 8 || dt > 500) return; // war ein Drag, kein Tap

  pointerNdc.x = (ev.clientX / window.innerWidth) * 2 - 1;
  pointerNdc.y = -(ev.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(pointerNdc, camera);
  const hits = raycaster.intersectObjects(assemblyGroup.children, true)
    .filter((h) => h.object.material?.side !== THREE.BackSide); // Schnittflaechen-Caps ausschliessen

  for (const hit of hits) {
    let obj = hit.object;
    while (obj.parent && obj.parent !== assemblyGroup) obj = obj.parent;
    const partObj = parts.find((p) => p.group === obj);
    if (partObj && partObj.group.visible) { // ausgeblendete Teile ignorieren
      showInfo(partObj);
      return;
    }
  }
});

/* ---------------------------------------------------------------------
 * Bottom-Sheets / Toolbar
 * ------------------------------------------------------------------- */

const SHEETS = ["infoCard", "partsSheet", "sectionSheet", "explodeSheet", "simSheet"];
function openSheet(id) {
  const target = document.getElementById(id);
  const wasOpen = target && !target.hidden;
  for (const s of SHEETS) document.getElementById(s).hidden = true;
  if (target) target.hidden = wasOpen; // war schon offen -> schliessen, sonst oeffnen
  syncToolbarActive();
}
function syncSheetOpen() {
  document.body.classList.toggle("sheet-open", SHEETS.some((s) => !document.getElementById(s).hidden));
}

function syncToolbarActive() {
  syncSheetOpen();
  document.getElementById("btnParts").classList.toggle("active", !document.getElementById("partsSheet").hidden);
  document.getElementById("btnSection").classList.toggle("active", !document.getElementById("sectionSheet").hidden);
  document.getElementById("btnExplode").classList.toggle("active", !document.getElementById("explodeSheet").hidden);
  document.getElementById("btnSim").classList.toggle("active", !document.getElementById("simSheet").hidden);
}

document.getElementById("btnParts").addEventListener("click", () => openSheet("partsSheet"));
document.getElementById("btnSection").addEventListener("click", () => openSheet("sectionSheet"));
document.getElementById("btnExplode").addEventListener("click", () => openSheet("explodeSheet"));
const sim = initSimulation({
  THREE, scene, getParts: () => parts, onFrame: (f) => frameHooks.push(f),
  getView: () => ({ system: currentSystem, variant: currentVariant }),
  isShown: (p) => p.group.visible && p.visible && inSystem(p),
  getKinematik: () => kinematik,
  setPose, clearPose,
  showAll: () => applySystem("alle"),
  onViewChange: (f) => viewHooks.push(f),
});
document.getElementById("btnSim").addEventListener("click", () => {
  openSheet("simSheet");
  if (!document.getElementById("simSheet").hidden) sim.activate();
});
document.getElementById("infoClose").addEventListener("click", () => { document.getElementById("infoCard").hidden = true; syncSheetOpen(); });

document.getElementById("btnReset").addEventListener("click", () => {
  frameCamera();
});

/* ---- Explosion ---- */
const explodeSlider = document.getElementById("explodeSlider");
const explodeValue = document.getElementById("explodeValue");
const explodeStage = document.getElementById("explodeStage");
const VIEW_NAME = { alle: "Alles", kanal: "Windkanal", mess: "Messeinrichtung", turbine: "Turbine" };
function updateExplodeUi() {
  const v = Number(explodeSlider.value);
  explodeValue.textContent = `${Math.round(v)} %`;
  const stages = currentTrack().stages;
  const n = stages.length;
  if (n && v > 0) {
    const k = Math.min(n - 1, Math.floor((v / 100) * n));
    explodeStage.textContent = v >= 100 ? `${VIEW_NAME[currentSystem]}: alle Teile frei`
      : `${VIEW_NAME[currentSystem]} – Stufe ${k + 1}/${n}: ${stages[k].name}`;
  } else {
    explodeStage.textContent = `${VIEW_NAME[currentSystem]}: ${n} Stufen. Teile fahren in umgekehrter Montagereihenfolge nacheinander heraus.`;
  }
}
explodeSlider.addEventListener("input", () => {
  applyExplosion(Number(explodeSlider.value));
  updateExplodeUi();
});

/* ---- Schnittansicht ---- */
const sectionEnable = document.getElementById("sectionEnable");
const sectionPosSlider = document.getElementById("sectionPos");
const sectionFlipBtn = document.getElementById("sectionFlip");
const sectionAxisBtns = document.querySelectorAll("#sectionAxisGroup .seg");

sectionEnable.addEventListener("change", () => {
  sectionEnabled = sectionEnable.checked;
  applySectionState();
});
sectionPosSlider.addEventListener("input", () => {
  sectionPos = Number(sectionPosSlider.value);
  applySectionState();
});
sectionFlipBtn.addEventListener("click", () => {
  sectionSide *= -1;
  applySectionState();
});
const capBtns = document.querySelectorAll("#capModeGroup .seg");
const capColorInput = document.getElementById("capColor");
function syncCapUi() {
  capBtns.forEach((b) => b.classList.toggle("active", b.dataset.cap === capMode));
  capColorInput.value = capUnitColor;
  capColorInput.disabled = capMode !== "unit";
}
capBtns.forEach((b) => b.addEventListener("click", () => {
  capMode = b.dataset.cap; syncCapUi(); applyCapColors(); saveCapSettings();
}));
capColorInput.addEventListener("input", () => {
  capUnitColor = capColorInput.value; applyCapColors(); saveCapSettings();
});
syncCapUi();
sectionAxisBtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    sectionAxisBtns.forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    sectionAxis = btn.dataset.axis;
    applySectionState();
  });
});

/* ---------------------------------------------------------------------
 * Start
 * ------------------------------------------------------------------- */

Promise.all([
  fetch("assets/parts.json").then((r) => r.json()),
  fetch("assets/systeme/systeme.json").then((r) => (r.ok ? r.json() : null)).catch(() => null),
  fetch("assets/status.json").then((r) => (r.ok ? r.json() : {})).catch(() => ({})),
])
  .then(([manifest, extra, status]) => { STATUS = status || {}; return loadAll(manifest, extra); })
  .catch((e) => {
    console.error(e);
    document.getElementById("loading").textContent = "Fehler beim Laden der Baugruppe.";
  });
