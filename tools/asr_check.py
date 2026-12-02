#!/usr/bin/env python3
"""Speech-recognizer readback (faster-whisper small, CPU int8). Usage: asr_check.py [--lang es] file.wav|mp4 ...
Compare the printed text with the script by ear and eye; ASR errors are expected on names (wætz, æ).
Env: HF_HOME for the model cache.  SPDX-License-Identifier: MIT"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
args = sys.argv[1:]; lang = "es"
if args[:1] == ["--lang"]: lang, args = args[1], args[2:]
m = WhisperModel("small", device="cpu", compute_type="int8")
for f in args:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm, np.float32), language=lang, beam_size=1)
    print(f, "::", " ".join(s.text.strip() for s in segs))
