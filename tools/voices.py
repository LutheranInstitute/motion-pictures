#!/usr/bin/env python3
"""Cast pitch shift + trim (Yael 2026-11-30): wætz = M2 +2.0 st, Asimov = F2 −1.5 st (ffmpeg rubberband, formant shifted).
Then trims TTS padding (keeps 0.08 s lead, 0.10 s tail) with 10 ms fades.
Usage: voices.py FILM_DIR   (reads FILM_DIR/script.json and FILM_DIR/vo/raw-NN-SPK.wav, writes FILM_DIR/vo/NN-who.wav)
Needs: ffmpeg with rubberband, numpy, soundfile.  SPDX-License-Identifier: MIT"""
import json, subprocess, sys, tempfile, pathlib, numpy as np, soundfile as sf
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
CAST = json.load(open(pathlib.Path(__file__).resolve().parent.parent / "cast.json"))
ST = {c["id"]: (c["voice"]["base_speaker"], c["voice"]["pitch_shift_semitones"]) for c in CAST["entities"] if c.get("voice", {}).get("base_speaker")}
S = json.load(open(D / "script.json"))
lines = S["lines"] if isinstance(S, dict) else S
tmpd = pathlib.Path(tempfile.mkdtemp())
for l in lines:
    spk, st = ST[l["who"]]; assert spk == l["spk"], (l["n"], spk, l["spk"])
    src = D / f"vo/raw-{l['n']:02d}-{spk}.wav"; tmp = tmpd / f"sh-{l['n']:02d}.wav"; dst = D / f"vo/{l['n']:02d}-{l['who']}.wav"
    sr = sf.info(src).samplerate
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f"rubberband=pitch={2**(st/12):.6f}:formant=shifted:pitchq=quality",
                    "-ar", str(sr), "-c:a", "pcm_s16le", str(tmp)], check=True)
    a, sr = sf.read(tmp, dtype="float32"); a = a if a.ndim == 1 else a.mean(1)
    e = np.abs(a) > 0.02 * np.abs(a).max(); i = int(np.argmax(e)); j = len(a) - int(np.argmax(e[::-1]))
    a = a[max(0, i - int(0.08 * sr)):min(len(a), j + int(0.10 * sr))]
    n = int(0.01 * sr); a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    sf.write(dst, a, sr, subtype="PCM_16"); print(l["n"], l["who"], spk, st, round(len(a) / sr, 2))
