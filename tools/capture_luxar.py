"""Frame-exact capture of the Luxar Lab æ-space page (local copy, served by python3 -m http.server) in headless Chromium.
The page's own code renders every frame; a virtual clock (performance.now + requestAnimationFrame) steps it,
so each screenshot is one frame at 30 fps. Inputs go through the page's own controls (range inputs + buttons).
Phases: orbit (auto-orbit, 5 rAF ticks per film frame), ae (æ slider 0→1→2), time (tiempo slider 0→171), receipt (🧾 Recibo + Verificar).
Usage: capture.py OUTDIR [URL]  -> OUTDIR/%05d.jpg + OUTDIR/log.json
SPDX-License-Identifier: GPL-3.0-or-later"""
import sys, os, json, time, pathlib
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
URL = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8765/index.html"
VW, VH, FPS, TICKS = 540, 960, 30, 5
INIT = """(()=>{let now=0;const q=[];
performance.now=()=>now;
window.requestAnimationFrame=cb=>{q.push(cb);return q.length};
window.__step=ms=>{now+=ms;const cbs=q.splice(0);for(const cb of cbs)cb(now);};
let s=20261201;Math.random=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296};})();"""
SET = """([id,v])=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));
return [document.getElementById('x-ae-o').textContent,document.getElementById('x-t-o').textContent,document.getElementById('x-vis').textContent]}"""
READ = "()=>[document.getElementById('x-ae-o').textContent,document.getElementById('x-t-o').textContent,document.getElementById('x-vis').textContent,document.getElementById('x-count').textContent]"

px = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
u = urlparse(px) if px else None
prox = {"server": f"{u.scheme}://{u.hostname}:{u.port}", "username": u.username or "", "password": u.password or "", "bypass": "localhost,127.0.0.1"} if u else None
log = []; t0 = time.time()
with sync_playwright() as p:
    b = p.chromium.launch(**({"proxy": prox} if prox else {}), args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    ctx = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=2, locale="es-419", is_mobile=True, has_touch=True)
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    r = pg.goto(URL, wait_until="load", timeout=60000); status = r.status if r else None
    pg.wait_for_timeout(1500)
    gl2 = pg.evaluate("(()=>{try{return !!document.createElement('canvas').getContext('webgl2')}catch(e){return false}})()")
    n = 0; dt = 1000 / FPS / TICKS
    def tick():
        for _ in range(TICKS): pg.evaluate(f"__step({dt})")
    def shot(phase, extra=None):
        global n
        pg.screenshot(path=str(OUT / f"{n:05d}.jpg"), type="jpeg", quality=92)
        st = pg.evaluate(READ)
        log.append({"f": n, "phase": phase, "ae": st[0], "t": st[1], "vis": st[2], **(extra or {})}); n += 1
        if n % 50 == 0: print(n, round(time.time() - t0), flush=True)
    for i in range(6): tick()                                   # settle
    for i in range(210): tick(); shot("orbit")                   # 7 s
    for i in range(180):                                         # 6 s: æ ≥ 0, 1, 2
        if i == 45: pg.evaluate(SET, ["x-ae", "1"])
        if i == 105: pg.evaluate(SET, ["x-ae", "2"])
        tick(); shot("ae")
    pg.evaluate(SET, ["x-ae", "0"]); pg.evaluate(SET, ["x-t", "0"])
    for i in range(210):                                         # 7 s: tiempo 0 → 171 over 5.7 s
        v = min(171, round(171 * max(0, i - 6) / 165))
        pg.evaluate(SET, ["x-t", str(v)]); tick(); shot("time")
    pg.click("[data-panel='x-rec']")
    for i in range(150):                                         # 5 s: receipt + verify
        if i == 30: pg.click("#x-verify"); pg.wait_for_timeout(300)
        tick(); shot("receipt")
    res = pg.evaluate("[document.getElementById('x-res').textContent, document.getElementById('x-got').textContent, document.getElementById('x-count').textContent]")
    b.close()
json.dump({"url": URL, "status": status, "webgl2": gl2, "viewport": [VW, VH, 2], "fps": FPS, "ticks_per_frame": TICKS, "frames": n,
           "verify": res, "secs": round(time.time() - t0, 1), "log": log}, open(OUT / "log.json", "w"), ensure_ascii=False)
print("done", n, status, gl2, res)
