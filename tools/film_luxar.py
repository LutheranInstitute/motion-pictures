"""Luxar Lab · æ-space · luxar-ae-space-es (es-419) · 1080x1920 · 30 fps · Picasso line intelligence + real footage.
Yael's GitHub estate (measured 2026-11-30) as a Luxar scene with æ and time as real dimensions, sealed by an æ-Zarr chained receipt.
Footage: frame-exact Playwright capture of luxar-lab/index.html (capture.py). Line cards drawn from luxar-lab/lab_data.json.
Derived from tools/film_sala.py. Usage: film_luxar.py timeline | scene <i> [frames] | finale | audio
SPDX-License-Identifier: GPL-3.0-or-later"""
import sys, json, math, subprocess, functools, wave, pathlib, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os  # fork-safe: AE_WORK = carpeta de taller (ver tools/README.md)
WORK = os.environ.get("AE_WORK", str(pathlib.Path.home() / "ae-work"))

D = pathlib.Path(WORK + "/film/luxar-ae-space-es")
LAB = pathlib.Path(WORK + "/luxar-lab")
AE = pathlib.Path(WORK + "/ae-dude")
W, H, FPS = 1080, 1920, 30
CREAM, INK = (242, 237, 225), (17, 17, 17)
LINE = (243, 238, 227)          # #F3EEE3 cream line (on dark)
BLUE, YEL, GRN = (40, 100, 210), (240, 190, 40), (50, 160, 80)
GRID = (222, 222, 226)
COND = str(AE / "fonts/NimbusSansNarrow-Bold.otf")
MONO = WORK + "/fonts/JBM.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
@functools.lru_cache(None)
def F(p, s): return ImageFont.truetype(p, s)

S = json.load(open(D / "script.json"))
def vodur(n):
    return max(wave.open(str(f)).getnframes() / wave.open(str(f)).getframerate() for f in (D / "vo").glob(f"{n:02d}-[!r]*.wav"))

# ---------- timeline ----------
SCENE_LINES = [[1], [2], [3], [4], [5], [6], [7, 8], [9], [10], [11]]
LAST = 12
LEAD, GAP, TAIL = 0.25, 0.28, 0.32
PIC_SPEED = 1.8; PIC_DUR = 6.5 / PIC_SPEED; NEON_DUR = 4.3; XF = 0.35; L13_IN_NEON = 0.55; OSO_XF = 0.6; OSO_HOLD = 3.4
def timeline():
    t = 0.0; scenes = []; starts = {}
    for k, ls in enumerate(SCENE_LINES):
        s0 = t; c = t + (1.0 if k == 0 else LEAD)
        for j, n in enumerate(ls):
            starts[n] = round(c, 3); c += vodur(n) + (GAP if j < len(ls) - 1 else 0)
        t = c + ({0: 0.45, 3: 0.4, 4: 0.45, 6: 0.5, 8: 0.5, 9: 0.9}.get(k, TAIL)); scenes.append((round(s0, 3), round(t, 3)))
    fin0 = t; starts[LAST] = round(fin0 + PIC_DUR - XF + L13_IN_NEON, 3)
    total = fin0 + PIC_DUR - XF + NEON_DUR - OSO_XF + OSO_HOLD
    return scenes, starts, round(fin0, 3), round(total, 3)
SCENES, STARTS, FIN0, TOTAL = timeline()

# ---------- helpers ----------
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def fit(text, font, size, maxw, minsize=18):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    while size > minsize and d.textlength(text, font=F(font, size)) > maxw: size -= 2
    return F(font, size)
def wrap(text, font, maxw):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out

def resample(pts, step=3.0, seed=0, wob=1.6):
    """uniform spacing + static low-frequency wobble (hand-drawn, no frame jitter)"""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, int(L / step))
        for k in range(1, n + 1): out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    rng = random.Random(seed); ph = [rng.uniform(0, 6.28) for _ in range(4)]
    res = []
    for i, (x, y) in enumerate(out):
        u = i / 60.0
        res.append((x + wob * math.sin(u + ph[0]) + 0.6 * wob * math.sin(2.7 * u + ph[1]),
                    y + wob * math.sin(1.3 * u + ph[2]) + 0.6 * wob * math.sin(3.1 * u + ph[3])))
    return res
def arc(cx, cy, r, a0, a1, n=60, ry=None):
    ry = ry or r
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy - ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
def pen(d, path, frac, width=6, color=INK, tip=True):
    n = int(len(path) * min(1, max(0, frac)))
    if n > 1:
        d.line(path[:n], fill=color, width=width, joint="curve")
        if tip and frac < 1:
            x, y = path[n - 1]; d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=BLUE, width=3)

def aestack(d, x, y, s=22):
    for k, c in enumerate((YEL, BLUE, GRN)): d.rectangle((x, y + k * (s + 4), x + s, y + k * (s + 4) + s), fill=c)
    d.text((x + s + 12, y + s * 1.5 + 4), "æ", font=F(SANSB, int(s * 1.6)), fill=INK, anchor="lm")

@functools.lru_cache(None)
def paper():
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line((x, 0, x, H), fill=GRID, width=1)
    for y in range(0, H, 60): d.line((0, y, W, y), fill=GRID, width=1)
    for (x, y) in ((60, 140), (W - 60, 140), (60, H - 120), (W - 60, H - 120)):   # blueprint crosshairs
        d.line((x - 14, y, x + 14, y), fill=BLUE, width=2); d.line((x, y - 14, x, y + 14), fill=BLUE, width=2)
    return im


def header(d, kicker, title, a=1.0, size=300, y=150):
    d.text((60, y), kicker, font=fit(kicker, MONO, 30, W - 120), fill=BLUE)
    f = fit(title, COND, size, W - 120)
    d.text((54, y + 66), title, font=f, fill=INK)
    bb = d.textbbox((54, y + 66), title, font=f)
    d.line((60, bb[3] + 22, W - 60, bb[3] + 22), fill=INK, width=4)
    return bb[3] + 22

def label(d, x, y, text, bg, size=56, fg=INK, anchor="mm", font=COND, pad=18):
    f = F(font, size); bb = d.textbbox((x, y), text, font=f, anchor=anchor)
    d.rectangle((bb[0] - pad, bb[1] - pad * 0.7, bb[2] + pad, bb[3] + pad * 0.7), fill=bg, outline=INK, width=3)
    d.text((x, y), text, font=f, fill=fg, anchor=anchor)

def quote_card(img, text, who, a, y0=760, size=92):
    if a <= 0: return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    dd = ImageDraw.Draw(Image.new('L', (1, 1)))
    while size > 40 and max(dd.textlength(w, font=F(COND, size)) for w in text.split()) > W - 300: size -= 4
    f = F(COND, size); lines = wrap(text, f, W - 300)
    lh = int(size * 1.08); hh = 120 + lh * len(lines) + 90
    d.rectangle((80, y0, W - 80, y0 + hh), fill=CREAM + (255,), outline=INK + (255,), width=6)
    d.rectangle((80, y0, 104, y0 + hh), fill=YEL + (255,))
    for i, l in enumerate(lines): d.text((140, y0 + 70 + lh * i), l, font=f, fill=INK + (255,))
    d.text((140, y0 + 80 + lh * len(lines) + 20), who, font=F(MONO, 32), fill=BLUE + (255,))
    al = ov.getchannel("A").point(lambda v: int(v * a)); ov.putalpha(al); img.alpha_composite(ov)

def on(t, n, off=0.0): return t - (STARTS[n] + off)          # time since line n began (+offset)
NSC = len(SCENE_LINES)
GREY = (95, 95, 110)
RED = (196, 52, 40)
GREEN = (36, 140, 70)
PAPER2 = (252, 249, 240)
def chrome(d, k, source=None):
    aestack(d, 60, 50)
    d.text((W - 60, 66), ">_ æ://motion_pictures", font=F(MONO, 26), fill=INK, anchor="ra")
    d.text((60, H - 70), "#OPENSOURCEWARE", font=F(MONO, 26), fill=INK, anchor="ls")
    d.text((W - 60, H - 70), f"{k + 1:02d}/{NSC + 1:02d}", font=F(MONO, 26), fill=BLUE, anchor="rs")
    if source:
        f = fit(source, MONO, 22, W - 200, 14)
        if f.size >= 19: d.text((100, H - 112), source, font=f, fill=GREY, anchor="ls")
        else:
            for i, l in enumerate(wrap(source, F(MONO, 20), W - 200)[:3][::-1]):
                d.text((100, H - 112 - 28 * i), l, font=F(MONO, 20), fill=GREY, anchor="ls")
def pnt(t, k): return t - SCENES[k][0]
def base(k, src):
    im = paper().convert("RGBA"); d = ImageDraw.Draw(im); chrome(d, k, src); return im, d
def fade_in(v, dur=0.35): return ease(v / dur)
def verdict(d, x, y, ok, size=64, text=None):
    text = text or ("PASA" if ok else "FALLA")
    label(d, x, y, text, (214, 240, 220) if ok else (250, 214, 208), size, fg=GREEN if ok else RED)
def table(d, x0, y0, cols, rows, widths, rh=62, n=None, hl=None, size=30, head_bg=YEL):
    """spreadsheet-like table drawn in ink; n = number of body rows revealed; hl = {row: color}"""
    n = len(rows) if n is None else n
    xs = [x0]
    for w in widths: xs.append(xs[-1] + w)
    f = F(MONO, size); fb = F(MONO, size)
    d.rectangle((xs[0], y0, xs[-1], y0 + rh), fill=head_bg, outline=INK, width=3)
    for j, c in enumerate(cols): d.text((xs[j] + 14, y0 + rh / 2), c, font=fit(c, MONO, size, widths[j] - 20), fill=INK, anchor="lm")
    for i, r in enumerate(rows[:n]):
        y = y0 + rh * (i + 1)
        bg = (hl or {}).get(i, PAPER2)
        d.rectangle((xs[0], y, xs[-1], y + rh), fill=bg, outline=INK, width=2)
        for j, c in enumerate(r):
            col = INK
            if c in ("FAIL", "FALLA"): col = RED
            if c in ("PASS", "PASA"): col = GREEN
            d.text((xs[j] + 14, y + rh / 2), str(c), font=fit(str(c), MONO, size, widths[j] - 20), fill=col, anchor="lm")
    for x in xs[1:-1]: d.line((x, y0, x, y0 + rh * (n + 1)), fill=INK, width=2)
    return y0 + rh * (n + 1)



# ---------- Luxar Lab · æ-space · scenes ----------
LABD = json.load(open(LAB / "lab_data.json"))
OWN = LABD["owners"]; NODES = LABD["nodes"]
_own = {o[0] for o in OWN}
EDGES = [n for n in NODES if n.get("u") in _own]
# counted means listed (receipt measured 2026-11-30)
assert len(NODES) == 436 and len(OWN) == 283 and len(EDGES) == 380
assert [sum(1 for n in NODES if n["ae"] == k) for k in (0, 1, 2)] == [379, 37, 20]
assert max(n["t"] for n in NODES) + 1 == 172
RCPT = json.load(open(LAB / "lab/ae_zarr_receipt.json"))
assert RCPT["files"] == 42 == len(RCPT["chain"]) and RCPT["bytes"] == 67473
assert RCPT["root"].startswith("62903d88") and RCPT["root"].endswith("cd9f") and RCPT["chained_from"].startswith("6803e684")

AMBER = (214, 140, 20)
AECOL = {0: (110, 140, 110), 1: GREEN, 2: AMBER}
MEAS = "Medición GitHub 2026-11-30 · recibo æ-zarr/1 (luxar-lab/lab/ae_zarr_receipt.json)"
LUX = "Luxar · royerlab/luxar · BSD-3-Clause · Loïc A. Royer"

def big(d, x, y, text, size, color=INK, anchor="la", font=COND, maxw=W - 120):
    f = fit(text, font, size, maxw); d.text((x, y), text, font=f, fill=color, anchor=anchor); return d.textbbox((x, y), text, font=f, anchor=anchor)

def proj(x, y, z, yaw, pitch=0.35, s=1.45, cx=540, cy=1000):
    cyw, syw = math.cos(yaw), math.sin(yaw)
    x1, z1 = x * cyw - z * syw, x * syw + z * cyw
    cp, sp = math.cos(pitch), math.sin(pitch)
    y1, z2 = y * cp - z1 * sp, y * sp + z1 * cp
    return cx + s * x1, cy - s * y1, z2

def sphere_outline(cx, cy, r, seed=3):
    return resample(arc(cx, cy, r, 95, 455, 90), step=3, seed=seed, wob=2.2)

# ----- footage helpers -----
CAP = D / "cap"
@functools.lru_cache(maxsize=8)
def capframe(i): return Image.open(CAP / f"{int(i):05d}.jpg").convert("RGB")
def footage(i, tag, sub=None, k=0, src=None, ty=196):
    im = capframe(i).copy().convert("RGBA"); d = ImageDraw.Draw(im)
    f = F(MONO, 26); tw = d.textlength(tag, font=f)
    d.rectangle((40, ty, 40 + tw + 44, ty + 50), fill=CREAM, outline=INK, width=3)
    d.rectangle((40, ty, 52, ty + 50), fill=YEL)
    d.text((66, ty + 25), tag, font=f, fill=INK, anchor="lm")
    if sub: d.text((44, ty + 66), sub, font=F(MONO, 22), fill=LINE, anchor="la")
    if src: d.text((W - 44, ty + 66), src, font=F(MONO, 20), fill=(160, 200, 170), anchor="ra")
    return im, d
def span(t, a, b): return min(1, max(0, (t - a) / max(1e-6, b - a)))

# ----- 0 · title: LUXAR LAB · Æ-SPACE -----
def scene0(t):
    im, d = base(0, LUX + " · " + MEAS); v = on(t, 1, -0.6)
    d.text((60, 150), ">_ æ://motion_pictures/luxar-ae-space-es", font=fit(">_ æ://motion_pictures/luxar-ae-space-es", MONO, 30, W - 120), fill=BLUE)
    a = ease(pnt(t, 0) / 0.5)
    if a > 0:
        big(d, 54, 240, "LUXAR LAB", 230)
        big(d, 54, 470, "Æ-SPACE", 230, BLUE)
        d.line((60, 720, 60 + (W - 120) * a, 720), fill=INK, width=4)
    cx, cy, r = 540, 1180, 300
    k = ease(pnt(t, 0) / 1.6)
    pen(d, sphere_outline(cx, cy, r), k, 6)
    if k > 0.3:
        pen(d, resample(arc(cx, cy, r, 180, 360, 60, 70), step=3, seed=4, wob=1.2), ease((k - 0.3) / 0.7), 3, BLUE, tip=False)
    yaw = 0.6 + 0.25 * pnt(t, 0)
    n_on = int(len(OWN) * ease(pnt(t, 0) / 2.2))
    for o in OWN[:n_on]:
        x, y, z = proj(o[1], o[2], o[3], yaw, s=1.0, cx=cx, cy=cy)
        rr = 3 if z > 0 else 2
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=INK if z > 0 else GREY, width=1)
    if pnt(t, 0) > 1.0: d.text((540, 1540), "x · y · z · æ · tiempo", font=F(MONO, 40), fill=INK, anchor="mm")
    return im

# ----- 1 · footage: orbit of the estate -----
def scene1(t):
    k = 1; p = span(t, *SCENES[k]); i = 0 + p * 209
    im, d = footage(i, "METRAJE REAL · luxar-lab/index.html", "el GitHub de Yael · medido el 2026-11-30", k, "navegador · WebGL2")
    return im

# ----- 2 · 436 repos; æ is a real dimension -----
def scene2(t):
    im, d = base(2, MEAS); v = on(t, 3)
    header(d, "MEDIDO EL 2026-11-30", "436 REPOS", size=260)
    x0, y0, y1 = 200, 1500, 760
    if v > 1.5:
        k = ease((v - 1.5) / 0.7)
        pen(d, resample([(x0, y0), (x0, y0 - (y0 - y1) * 1.0)], step=3, seed=6, wob=0.8), k, 7)
        if k >= 1:
            d.polygon([(x0, y1 - 30), (x0 - 18, y1 + 4), (x0 + 18, y1 + 4)], fill=INK)
            d.text((x0, y1 - 80), "æ", font=F(SANSB, 90), fill=BLUE, anchor="mm")
    rows = [(0, "æ0", "fork"), (1, "æ1", "propio"), (2, "æ2", "con Pages")]
    for lv, code, word in rows:
        at = 2.3 + 0.4 * lv
        if v > at:
            y = y0 - 70 - 230 * lv
            d.line((x0 - 22, y, x0 + 22, y), fill=INK, width=5)
            d.ellipse((x0 + 60, y - 22, x0 + 104, y + 22), fill=AECOL[lv], outline=INK, width=3)
            d.text((x0 + 140, y), code, font=F(COND, 110), fill=INK, anchor="lm")
            d.text((x0 + 330, y + 6), word, font=F(COND, 84), fill=AECOL[lv] if lv else GREY, anchor="lm")
    if v > 3.4: label(d, W // 2, 1640, "UNA DIMENSIÓN REAL, NO UN FILTRO", YEL, 50)
    return im

# ----- 3 · footage: æ slider 0 → 1 → 2 -----
def scene3(t):
    k = 3; s0, s1 = SCENES[k]; v = on(t, 4)
    a1, a2 = STARTS[4] + 1.8, STARTS[4] + 3.35       # "37 propios", "20 con Pages"
    if t < a1: i = 210 + span(t, s0, a1) * 44
    elif t < a2: i = 255 + span(t, a1, a2) * 59
    else: i = 315 + span(t, a2, s1) * 74
    lv = 0 if i < 255 else (1 if i < 315 else 2)
    im, d = footage(i, "METRAJE REAL · deslizador æ ≥", None, k)
    y = 1120
    for j, (n, txt) in enumerate(((379, "æ0 · forks"), (37, "æ1 · propios"), (20, "æ2 · con Pages"))):
        if j <= lv:
            yy = y + 92 * j
            d.rectangle((40, yy, 560, yy + 76), fill=CREAM, outline=INK, width=3)
            d.ellipse((58, yy + 22, 90, yy + 54), fill=AECOL[j], outline=INK, width=2)
            d.text((110, yy + 38), f"{n}", font=F(COND, 64), fill=INK, anchor="lm")
            d.text((250, yy + 40), txt, font=F(MONO, 30), fill=INK, anchor="lm")
    return im

# ----- 4 · footage: time slider sweep (month of last push) -----
def scene4(t):
    k = 4; p = span(t, *SCENES[k]); q = p ** 0.55       # skim the empty early months, linger where the pushes are
    i = 390 + q * 209
    im, d = footage(i, "METRAJE REAL · deslizador tiempo", None, k)
    d.rectangle((40, 1120, 700, 1290), fill=CREAM, outline=INK, width=3)
    d.text((66, 1158), "tiempo = mes del último push", font=F(MONO, 30), fill=INK, anchor="lm")
    d.text((66, 1240), "172 MESES", font=F(COND, 84), fill=BLUE, anchor="lm")
    d.text((420, 1244), "0 → 171", font=F(MONO, 30), fill=GREY, anchor="lm")
    return im

# ----- 5 · line: 283 upstream owners on a sphere, 380 fork edges -----
def scene5(t):
    im, d = base(5, "lab_data.json: owners (esfera de Fibonacci, radio 300) + connectome (fork → upstream) · " + MEAS); v = on(t, 6)
    header(d, "CONECTOMA", "283 · 380", size=240)
    yaw = 0.5 + 0.18 * pnt(t, 5); cx, cy = 540, 1150
    pen(d, sphere_outline(cx, cy, 300 * 1.3 + 14, seed=9), ease(pnt(t, 5) / 1.0), 4, GREY, tip=False)
    no = int(len(OWN) * ease(v / 1.6))
    ownp = {}
    for o in OWN:
        ownp[o[0]] = proj(o[1], o[2], o[3], yaw, s=1.3, cx=cx, cy=cy)
    for o in OWN[:no]:
        x, y, z = ownp[o[0]]; rr = 4 if z > 0 else 3
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=BLUE if z > 0 else (150, 170, 220), width=2)
    ne = int(len(EDGES) * ease((v - 1.6) / 1.9))
    for n in EDGES[:ne]:
        a = proj(n["x"], n["y"], n["z"], yaw, s=1.3, cx=cx, cy=cy); b = ownp[n["u"]]
        d.line((a[0], a[1], b[0], b[1]), fill=(170, 190, 175), width=1)
    if v > 1.6:
        for n in NODES:
            x, y, _ = proj(n["x"], n["y"], n["z"], yaw, s=1.3, cx=cx, cy=cy)
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=AECOL[n["ae"]])
    if v > 0.3: d.text((60, 1660), f"{min(283, no)} dueños upstream", font=F(MONO, 34), fill=BLUE, anchor="ls")
    if v > 1.6: d.text((W - 60, 1660), f"{ne} aristas de fork", font=F(MONO, 34), fill=INK, anchor="rs")
    return im

# ----- 6 · Luxar's three ideas (the authors' claims) -----
def scene6(t):
    im, d = base(6, LUX + " · las tres ideas, según el README de sus autores"); v7, v8 = on(t, 7), on(t, 8)
    header(d, "EL COMPILADOR", "LUXAR", size=260)
    if v7 > 0.2:
        d.text((60, 540), "royerlab/luxar · BSD-3-Clause", font=F(MONO, 34), fill=INK)
        d.text((60, 590), "Loïc A. Royer", font=F(MONO, 34), fill=GREY)
    if v7 > 1.4: label(d, 60, 700, "SEGÚN SUS AUTORES", YEL, 46, anchor="lm")
    ideas = (("COMPILA,", "NO CARGUES."), ("N DIMENSIONES,", "DE PRIMERA CLASE."), ("REPRESENTA,", "NO RASTERICES."))
    marks = (0.0, 1.85, 3.85)
    for j, (l1, l2) in enumerate(ideas):
        if v8 > marks[j] - 0.1:
            y = 810 + 280 * j
            d.rectangle((60, y, 84, y + 220), fill=[YEL, BLUE, GRN][j])
            big(d, 120, y, l1, 110, maxw=W - 180); big(d, 120, y + 112, l2, 96, BLUE, maxw=W - 180)
    return im

# ----- 7 · 42 Zarr files, each with its sha256, chained -----
def scene7(t):
    im, d = base(7, "luxar-lab/lab/ae_zarr_receipt.json · enlace = sha256(previo + sha256 + ruta) · " + MEAS); v = on(t, 9)
    header(d, "Æ-ZARR · RECIBO", "42 ARCHIVOS", size=240)
    d.text((60, 540), "67,473 bytes · Zarr v3", font=F(MONO, 36), fill=INK)
    cols, bw, bh, gx, gy, x0, y0 = 6, 120, 80, 48, 52, 66, 640
    n = int(42 * ease((v + 0.2) / 3.4))
    pts = []
    for i in range(42):
        r, c = divmod(i, cols); c = c if r % 2 == 0 else cols - 1 - c      # boustrophedon: the chain snakes
        x, y = x0 + c * (bw + gx), y0 + r * (bh + gy); pts.append((x, y))
    for i in range(min(n, 42)):
        x, y = pts[i]
        if i:
            px, py = pts[i - 1]
            d.line((px + bw / 2, py + bh / 2, x + bw / 2, y + bh / 2), fill=BLUE, width=4)
    for i in range(min(n, 42)):
        x, y = pts[i]
        d.rectangle((x, y, x + bw, y + bh), fill=PAPER2, outline=INK, width=3)
        d.text((x + bw / 2, y + bh / 2), RCPT["chain"][i]["sha256"][:6], font=F(MONO, 22), fill=INK, anchor="mm")
    if v > 3.3:
        d.text((60, 1590), "← desde 6803e684", font=F(MONO, 34), fill=GREY, anchor="ls")
        label(d, W - 60, 1580, "RAÍZ 62903d88…cd9f", YEL, 44, anchor="rm", font=MONO)
    return im

# ----- 8 · footage: receipt panel + verifier OK -----
def scene8(t):
    k = 8; s0, s1 = SCENES[k]; v = on(t, 10)
    i = 600 + span(t, s0, s1) * 149
    im, d = footage(i, "METRAJE REAL · Recibo → Verificar datos", None, k, ty=1250)
    if v > 0.9:
        y = 1335
        d.rectangle((40, y, W - 40, y + 190), fill=(10, 16, 12), outline=LINE, width=3)
        d.text((70, y + 50), "$ python3 lab/verify_ae_zarr.py", font=F(MONO, 32), fill=LINE, anchor="lm")
        d.text((70, y + 120), "OK 42 archivos · raíz 62903d88…cd9f", font=fit("OK 42 archivos · raíz 62903d88…cd9f", MONO, 34, W - 140), fill=(90, 230, 140), anchor="lm")
    return im

# ----- 9 · motto + credits -----
def scene9(t):
    im, d = base(9, "Película CC BY 4.0 · código GPL-3.0-or-later · approved_by_principal: false"); v = on(t, 11)
    d.text((60, 160), ">_ HUMAN://ROOT", font=F(MONO, 30), fill=BLUE)
    if v > -0.1: big(d, 54, 240, "LUXAR COMPILA;", 150)
    if v > 1.1: big(d, 54, 420, "EL RECIBO", 190, BLUE)
    if v > 1.5: big(d, 54, 620, "ES NUESTRO.", 190, BLUE)
    if v > 1.6:
        k = ease((v - 1.6) / 0.8)
        pen(d, resample([(60, 860), (W - 60, 860)], step=3, seed=12, wob=1.0), k, 5, INK, tip=False)
    cr = [("compilador", "Luxar · royerlab · BSD-3-Clause"), ("", "Loïc A. Royer"),
          ("datos", "GitHub de Yael · medido 2026-11-30"), ("recibo", "æ-Zarr · raíz 62903d88…cd9f"),
          ("voces", "wætz M2 +2.0 · Asimov F2 −1.5"), ("", "tiny-voca-latam es-419"),
          ("película", "Yæl Méndez · CC BY 4.0")]
    for j, (a, b) in enumerate(cr):
        if v > 2.0 + 0.12 * j:
            y = 940 + 74 * j
            d.text((60, y), a, font=F(MONO, 30), fill=GREY)
            d.text((300, y), b, font=fit(b, MONO, 32, W - 360), fill=INK)
    return im

DRAW = [scene0, scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8, scene9]

def enc_args(out):
    return ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", str(out)]

def render_scene(k, frames=None):
    s0, s1 = SCENES[k]; n0, n1 = round(s0 * FPS), round(s1 * FPS)
    if frames:
        for fr in frames: DRAW[k]((n0 + fr) / FPS).convert("RGB").save(D / f"chk_{k}_{fr}.png")
        return
    p = subprocess.Popen(enc_args(D / f"seg{k}.mp4"), stdin=subprocess.PIPE)
    for i in range(n0, n1): p.stdin.write(DRAW[k](i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); print("seg", k, n1 - n0, "frames")

def card_png():
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W // 2, 110), "LUXAR LAB · Æ-SPACE", font=fit("LUXAR LAB · Æ-SPACE", COND, 140, W - 140), fill=LINE + (255,), anchor="mm")
    d.line((140, 200, W - 140, 200), fill=LINE + (255,), width=3)
    d.text((W // 2, 252), "compilado con Luxar (BSD-3-Clause, royerlab)", font=fit("compilado con Luxar (BSD-3-Clause, royerlab)", MONO, 36, W - 140), fill=LINE + (255,), anchor="mm")
    d.text((W // 2, 318), "el recibo æ-Zarr es nuestro · Yæl Méndez", font=fit("el recibo æ-Zarr es nuestro · Yæl Méndez", MONO, 30, W - 140), fill=(120, 170, 255, 255), anchor="mm")
    im.save(D / "card.png")

def finale():
    """æ dude Picasso draw → fade → neon (with hum) → crossfade → Biblia del Oso final card (L://, #opensourceware)."""
    card_png()
    subprocess.run(["python3", str(D / "oso_card.py"), "#opensourceware", str(D / "card_oso.png")], check=True)
    off2 = PIC_DUR - XF + NEON_DUR - OSO_XF
    fc = (f"[0:v]setpts=PTS/{PIC_SPEED},fps={FPS},format=yuv420p[p];"
          f"[1:v]trim=0:{NEON_DUR},setpts=PTS-STARTPTS,fps={FPS},format=yuv420p[n];"
          f"[2:v]format=rgba,fade=t=in:st=2.2:d=0.6:alpha=1[c];"
          f"[n][c]overlay=0:1505:enable='gte(t,2.0)'[nc];"
          f"[p][nc]xfade=transition=fade:duration={XF}:offset={PIC_DUR - XF:.3f}[pn];"
          f"[3:v]fps={FPS},format=yuv420p[o];"
          f"[pn][o]xfade=transition=fade:duration={OSO_XF}:offset={off2:.3f}[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(AE / "picasso/ae-logo-picasso-draw.mp4"), "-i", str(AE / "neon/ae-logo-neon-live.mp4"),
                    "-loop", "1", "-t", str(NEON_DUR), "-i", str(D / "card.png"),
                    "-loop", "1", "-t", str(OSO_HOLD + OSO_XF + 0.1), "-i", str(D / "card_oso.png"), "-filter_complex", fc, "-map", "[v]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-r", str(FPS), "-pix_fmt", "yuv420p", str(D / f"seg{NSC}.mp4")], check=True)
    print("finale", subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(D / f"seg{NSC}.mp4")], capture_output=True, text=True).stdout)

# ---------- audio ----------
SR = 48000
def score(dur):
    t = np.arange(int(SR * dur)) / SR; out = np.zeros_like(t)
    n = lambda m: 440 * 2 ** ((m - 69) / 12)
    # original procedural progression in E minor: Em C G D Em C Am B7sus, 76 bpm
    chords = [[40, 52, 55, 59], [36, 48, 52, 55], [43, 50, 55, 59], [38, 50, 54, 57], [40, 52, 55, 59], [36, 48, 52, 55], [45, 52, 57, 60], [47, 52, 54, 59]]
    seg = 60 / 76 * 4; st = 0.0; k = 0
    while st < dur:
        ch = chords[k % 8]; en = min(dur, st + seg)
        m = (t >= st) & (t < en + 0.8); tt = t[m] - st
        env = np.minimum(1, tt / 0.6) * np.clip((en + 0.8 - st - tt) / 0.9, 0, 1)
        sig = sum(np.sin(2 * np.pi * n(x) * tt) + 0.35 * np.sin(2 * np.pi * n(x) * 2 * tt) + 0.12 * np.sin(2 * np.pi * n(x) * 3.0 * tt) for x in ch) / 4
        out[m] += 0.22 * sig * env * (1 + 0.04 * np.sin(2 * np.pi * 5 * tt))
        # soft bell on each beat (top voice)
        for j in range(4):
            s0 = st + j * 60 / 76; mm = (t >= s0) & (t < s0 + 1.5); u = t[mm] - s0
            out[mm] += 0.05 * np.sin(2 * np.pi * n(ch[(j + 1) % 4] + 12) * u) * np.exp(-u * 3.5)
        st += seg; k += 1
    out *= np.clip((dur - t) / 2.0, 0, 1) * np.clip(t / 1.0, 0, 1)
    return out / np.max(np.abs(out)) * 0.5

def audio():
    import soundfile as sf, librosa
    N = int(TOTAL * SR) + SR; vo = np.zeros(N); act = np.zeros(N)
    for l in S:
      fs = sorted((D / "vo").glob(f"{l['n']:02d}-[!r]*.wav")); g = 1.0 if len(fs) == 1 else 0.72
      for fpath in fs:
        a, sr = sf.read(str(fpath), dtype="float32")
        if a.ndim > 1: a = a.mean(1)
        a = g * librosa.resample(a, orig_sr=sr, target_sr=SR); i = int(STARTS[l["n"]] * SR)
        vo[i:i + len(a)] += a; act[max(0, i - int(0.15 * SR)):i + len(a) + int(0.2 * SR)] = 1
    k = int(0.25 * SR); duck = np.convolve(act, np.ones(k) / k, "same")
    sc = score(TOTAL); sc = np.pad(sc, (0, N - len(sc)))
    gain = 0.30 * (1 - 0.72 * duck)
    # finale: score swells a bit while the line draws, neon hum after ignition
    fz = int(FIN0 * SR); gain[fz:] = np.maximum(gain[fz:], 0.20)
    na, nsr = sf.read("/tmp/neon.wav", dtype="float32")
    if na.ndim > 1: na = na.mean(1)
    i = int((FIN0 + PIC_DUR - XF) * SR); na = na[:int(NEON_DUR * SR)].copy(); fo = int(OSO_XF * SR); na[-fo:] *= np.linspace(1, 0, fo); vo[i:i + len(na)] += 0.5 * na[:max(0, min(len(na), N - i))]
    mix = vo + sc * gain; mix = mix[:int(TOTAL * SR)]
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
    sf.write(str(D / "premix.wav"), mix.astype("float32"), SR, subtype="PCM_16")
    print("audio", len(mix) / SR)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "timeline":
        print(json.dumps({"scenes": SCENES, "starts": STARTS, "fin0": FIN0, "total": TOTAL}, indent=1))
    elif cmd == "scene":
        k = int(sys.argv[2]); fr = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
        render_scene(k, fr)
    elif cmd == "finale": finale()
    elif cmd == "audio": audio()
