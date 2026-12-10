"""Browsertest des Viewers: alle Ansichten mit Explosion, Schnitt, Simulation; Handy 390 px."""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

URL = sys.argv[1]
OUT = pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
report = {"errors": [], "checks": []}


def chk(name, ok, detail=""):
    report["checks"].append(dict(name=name, ok=bool(ok), detail=detail))
    print(("OK  " if ok else "FAIL"), name, detail, flush=True)


def wait_ready(pg):
    pg.wait_for_selector("body[data-ready='1']", timeout=300000, state="attached")
    pg.wait_for_timeout(1500)


def set_slider(pg, sel, v):
    pg.evaluate("([s,v]) => { const e=document.querySelector(s); e.value=v; e.dispatchEvent(new Event('input')); }",
                [sel, v])


def sheet(pg, btn):
    pg.click(btn)
    pg.wait_for_timeout(400)


def close_sheets(pg):
    pg.evaluate("""() => { for (const id of ['infoCard','partsSheet','sectionSheet','explodeSheet','simSheet'])
        document.getElementById(id).hidden = true; document.body.classList.remove('sheet-open'); }""")


def layout(pg):
    return pg.evaluate("""() => {
      const kids = [...document.querySelectorAll('#topArea > *')]
        .filter(e => !e.hidden && getComputedStyle(e).display !== 'none');
      const bottom = Math.max(...kids.map(e => e.getBoundingClientRect().bottom));
      const sh = [...document.querySelectorAll('.sheet')].find(s => !s.hidden);
      const st = sh ? sh.getBoundingClientRect().top : 1e9;
      const bars = kids.map(e => { const r = e.getBoundingClientRect();
        return {id: e.id, l: Math.round(r.left), r: Math.round(r.right), sw: e.scrollWidth, cw: e.clientWidth}; });
      return {bottom, sheetTop: st, bars, vw: innerWidth};
    }""")


def run(pw, name, vp, mobile):
    b = pw.chromium.launch(args=ARGS)
    ctx = b.new_context(viewport=vp, device_scale_factor=1, is_mobile=mobile, has_touch=mobile)
    pg = ctx.new_page()
    pg.on("console", lambda m: report["errors"].append(f"[{name}] {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: report["errors"].append(f"[{name}] pageerror {e}"))
    pg.goto(URL)
    wait_ready(pg)
    for sysid in ("alle", "kanal", "mess", "turbine"):
        pg.click(f"#systemBar .sys-btn[data-sys='{sysid}']")
        pg.wait_for_timeout(800)
        close_sheets(pg)
        pg.screenshot(path=str(OUT / f"{name}_{sysid}_1_ansicht.png"))
        # Explosion
        sheet(pg, "#btnExplode")
        for v in (50, 100):
            set_slider(pg, "#explodeSlider", v)
            pg.click("#btnReset")
            pg.wait_for_timeout(700)
            stage = pg.inner_text("#explodeStage")
            pg.screenshot(path=str(OUT / f"{name}_{sysid}_2_explosion_{v}.png"))
            chk(f"{name} {sysid}: Explosion {v} % mit Stufenanzeige", stage and ("Stufe" in stage or "frei" in stage), stage)
        o = layout(pg)
        chk(f"{name} {sysid}: Ansichtswahl und Explosions-Panel ueberdecken sich nicht", o["bottom"] <= o["sheetTop"],
            f"Leiste bis {o['bottom']:.0f}, Panel ab {o['sheetTop']:.0f} px")
        set_slider(pg, "#explodeSlider", 0)
        pg.click("#btnReset")
        pg.wait_for_timeout(300)
        # Schnitt
        sheet(pg, "#btnSection")
        if not pg.is_checked("#sectionEnable"):
            pg.click("#sectionEnable")
        pg.wait_for_timeout(600)
        caps = pg.evaluate("() => window.__viewerCapsVisible ? window.__viewerCapsVisible() : -1")
        pg.screenshot(path=str(OUT / f"{name}_{sysid}_3_schnitt.png"))
        o = layout(pg)
        chk(f"{name} {sysid}: Schnitt aktiv, Fuellflaechen sichtbar, Panel ohne Ueberdeckung",
            o["bottom"] <= o["sheetTop"] and caps != 0, f"{caps} Fuellflaechen; {o['bottom']:.0f} / {o['sheetTop']:.0f}")
        pg.click("#sectionEnable")
        pg.wait_for_timeout(200)
        # Simulation
        sheet(pg, "#btnSim")
        pg.wait_for_timeout(2500)
        txt = pg.inner_text("#simVariant")
        no_t = pg.is_visible("#simNoTurbine")
        polar = pg.is_visible("#simPolar")
        alpha = pg.inner_text("#simAlpha") if polar else ""
        pg.screenshot(path=str(OUT / f"{name}_{sysid}_4_simulation.png"))
        exp_no = sysid in ("kanal", "mess")
        chk(f"{name} {sysid}: Simulation zeigt die gerechnete Variante", (no_t == exp_no) and len(txt) > 5,
            txt.replace("\n", " "))
        chk(f"{name} {sysid}: Polare nur mit Messeinrichtung", polar == (sysid in ("alle", "mess")), alpha)
        o = layout(pg)
        chk(f"{name} {sysid}: Simulations-Panel ohne Ueberdeckung", o["bottom"] <= o["sheetTop"],
            f"{o['bottom']:.0f} / {o['sheetTop']:.0f}")
        if polar:
            pg.wait_for_timeout(3000)
            a2 = pg.inner_text("#simAlpha")
            chk(f"{name} {sysid}: Anstellwinkel laeuft", a2 != alpha, f"{alpha} -> {a2}")
            close_sheets(pg)
            pg.screenshot(path=str(OUT / f"{name}_{sysid}_5_polare.png"))
        close_sheets(pg)
        if mobile:
            bars = layout(pg)["bars"]
            chk(f"{name} {sysid}: Leisten passen in die Breite", all(x["l"] >= 0 and x["r"] <= vp["width"] for x in bars),
                json.dumps(bars))
    # Varianten
    pg.click("#systemBar .sys-btn[data-sys='alle']")
    pg.wait_for_timeout(500)
    pg.click("#variantBar .sys-btn[data-variant='versuchskammer']")
    pg.wait_for_timeout(800)
    pg.screenshot(path=str(OUT / f"{name}_alle_versuchskammer.png"))
    sheet(pg, "#btnExplode")
    set_slider(pg, "#explodeSlider", 100)
    pg.click("#btnReset")
    pg.wait_for_timeout(700)
    pg.screenshot(path=str(OUT / f"{name}_alle_versuchskammer_explosion.png"))
    st = pg.inner_text("#explodeStage")
    chk(f"{name}: Versuchskammer in Alles mit eigener Explosion", "frei" in st, st)
    set_slider(pg, "#explodeSlider", 0)
    sheet(pg, "#btnSim")
    pg.wait_for_timeout(1500)
    chk(f"{name}: Versuchskammer - keine Polare", not pg.is_visible("#simPolar"))
    close_sheets(pg)
    pg.click("#systemBar .sys-btn[data-sys='kanal']")
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(OUT / f"{name}_kanal_versuchskammer.png"))
    pg.click("#variantBar .sys-btn[data-variant='messeinrichtung']")
    pg.wait_for_timeout(300)
    # Diffusor ausblenden -> Variante ohne Diffusor
    pg.click("#systemBar .sys-btn[data-sys='alle']")
    pg.wait_for_timeout(500)
    sheet(pg, "#btnSim")
    pg.wait_for_timeout(800)
    t1 = pg.inner_text("#simVariant")
    sheet(pg, "#btnParts")
    pg.evaluate("""() => { for (const li of document.querySelectorAll('#partsList li')) {
        if (/Austrittsdiffusor vorn/.test(li.textContent)) li.querySelector('input').click(); } }""")
    sheet(pg, "#btnSim")
    pg.wait_for_timeout(800)
    t2 = pg.inner_text("#simVariant")
    chk(f"{name}: Diffusor ausblenden rechnet ohne",
        "Austrittsdiffusor" in t1.splitlines()[0] and "Austrittsdiffusor" not in t2.splitlines()[0],
        f"{t1.splitlines()[0]} -> {t2.splitlines()[0]}")
    close_sheets(pg)
    # Schnittfarbe Einheitsfarbe + localStorage
    sheet(pg, "#btnSection")
    pg.click("#sectionEnable")
    pg.click("#capModeGroup .seg[data-cap='unit']")
    pg.evaluate("() => { const c=document.getElementById('capColor'); c.value='#22cc88'; c.dispatchEvent(new Event('input')); }")
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(OUT / f"{name}_schnitt_einheitsfarbe.png"))
    pg.reload()
    wait_ready(pg)
    mode = pg.evaluate("() => document.querySelector('#capModeGroup .seg.active').dataset.cap + ' ' + "
                       "document.getElementById('capColor').value")
    chk(f"{name}: Schnittfarbe bleibt nach Neuladen (localStorage)", mode == "unit #22cc88", mode)
    pg.evaluate("() => localStorage.clear()")
    b.close()


with sync_playwright() as pw:
    run(pw, "desktop", {"width": 1280, "height": 800}, False)
    run(pw, "handy390", {"width": 390, "height": 844}, True)
(OUT / "testbericht.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
print("Fehler in der Konsole:", len(report["errors"]))
for e in report["errors"][:20]:
    print("  ", e)
print("Pruefungen:", sum(c["ok"] for c in report["checks"]), "/", len(report["checks"]))
