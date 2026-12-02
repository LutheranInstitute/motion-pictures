#!/usr/bin/env python3
"""Contact sheet: N evenly spaced frames of an MP4 at 360x640, 5 per row, for eyeballing overflow, typos and accents (Ú Ñ Æ «»).
Usage: contact_sheet.py video.mp4 out.png [N=15]   SPDX-License-Identifier: MIT"""
import sys, subprocess, json, tempfile, pathlib
from PIL import Image
f, out = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 15
dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", f], capture_output=True, text=True).stdout)["format"]["duration"])
tmp = pathlib.Path(tempfile.mkdtemp()); ims = []
for i in range(n):
    p = tmp / f"{i:03d}.png"; t = dur * (i + 0.5) / n
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-s", "360x640", str(p)], check=True); ims.append(Image.open(p))
cols = 5; rows = (n + cols - 1) // cols
sh = Image.new("RGB", (360 * cols, 640 * rows), "white")
for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 360, (i // cols) * 640))
sh.save(out); print(out, sh.size)
