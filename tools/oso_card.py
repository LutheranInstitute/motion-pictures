#!/usr/bin/env python3
"""Final card, Biblia del Oso woodcut style (Yael, 2026-12-01): oso-marco.png frame (scaled to 1080 wide, TOP-anchored crop),
L:// emblem 640 px centred at (540,773), red rubric #TAG, LUTHERAN INSTITUTE in EB Garamond, æ://motion_pictures in italic.
Usage: oso_card.py '#tag' out.png        Env: AE_ASSETS (default: ../assets next to this file)
SPDX-License-Identifier: MIT"""
import os, sys, pathlib, json
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
A = pathlib.Path(os.environ.get("AE_ASSETS", HERE.parent / "assets"))
BR = json.load(open(HERE.parent / "brand.json"))
C = BR["oso_card"]
tag, out = sys.argv[1], sys.argv[2]
fr = Image.open(A / "oso-marco.png").convert("RGB")
fr = fr.resize((1080, round(fr.height * 1080 / fr.width)), Image.LANCZOS)
im = fr.crop((0, 0, 1080, 1920))  # top-anchored: a centre crop misaligns
em = Image.open(A / "L-emblema-negro.png").convert("RGBA")
em = em.resize((C["emblem_px"], round(em.height * C["emblem_px"] / em.width)), Image.LANCZOS)
cx, cy = C["emblem_center"]
im.paste(em, (cx - em.width // 2, cy - em.height // 2), em)
d = ImageDraw.Draw(im)
F = {k: str(A / "fonts" / v) for k, v in {"Italic": "f1.ttf", "Regular": "f2.ttf", "Bold": "f3.ttf"}.items()}
def fit(path, size, text, maxw):
    while ImageFont.truetype(path, size).getlength(text) > maxw: size -= 2
    return ImageFont.truetype(path, size)
RED, INK = tuple(C["rubric_rgb"]), tuple(C["ink_rgb"])
d.text((540, C["tag_y"]), tag, font=fit(F["Bold"], 62, tag, 960), fill=RED, anchor="mm")
d.text((540, C["institute_y"]), "LUTHERAN INSTITUTE", font=ImageFont.truetype(F["Regular"], 58), fill=INK, anchor="mm")
d.text((540, C["address_y"]), "æ://motion_pictures", font=ImageFont.truetype(F["Italic"], 46), fill=INK, anchor="mm")
im.save(out); print(out, im.size)
