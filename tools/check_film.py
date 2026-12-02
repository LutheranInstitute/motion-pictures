#!/usr/bin/env python3
"""Spec check for one film MP4: 1080x1920, 30 fps, ~45–62 s, ≤ 3.1 MB, audio not silent, integrated loudness −16 ±1 LUFS, sha256.
Usage: check_film.py video.mp4 [captions.es.vtt captions.en.vtt]   exit 1 on any FAIL.  SPDX-License-Identifier: MIT"""
import sys, json, subprocess, hashlib, os, re
f = sys.argv[1]; ok = True
def rep(name, good, val):
    global ok; ok &= bool(good); print(("PASS " if good else "FAIL ") + name + ": " + str(val))
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", f], capture_output=True, text=True).stdout)
v = next(s for s in p["streams"] if s["codec_type"] == "video"); a = [s for s in p["streams"] if s["codec_type"] == "audio"]
num, den = map(int, v["r_frame_rate"].split("/"))
dur = float(p["format"]["duration"]); size = os.path.getsize(f)
rep("size", (v["width"], v["height"]) == (1080, 1920), f'{v["width"]}x{v["height"]}')
rep("fps", abs(num / den - 30) < 0.01, round(num / den, 3))
rep("duration", 45 <= dur <= 62, round(dur, 2))
rep("bytes", size <= 3_100_000, size)
rep("audio stream", bool(a), len(a))
eb = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", eb); lufs = float(I[-1]) if I else None
rep("loudness", lufs is not None and abs(lufs + 16) <= 1, lufs)
vd = subprocess.run(["ffmpeg", "-i", f, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
mx = re.findall(r"max_volume: (-?[\d.]+) dB", vd); rep("not silent", mx and float(mx[-1]) > -30, mx[-1] if mx else None)
for vtt in sys.argv[2:]:
    t = open(vtt, encoding="utf-8").read(); rep(os.path.basename(vtt), t.startswith("WEBVTT") and "-->" in t, f'{t.count("-->")} cues')
print("sha256", hashlib.sha256(open(f, "rb").read()).hexdigest())
sys.exit(0 if ok else 1)
