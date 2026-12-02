#!/usr/bin/env bash
# Bring a mix to −16 LUFS: gain + limiter (two-pass loudnorm often falls short on these mixes). SPDX-License-Identifier: MIT
# Usage: loudness.sh premix.wav final16.wav [gain_db]   (past films: +3.8 … +6.7 dB, alimiter 0.84). Prints the measured LUFS.
set -euo pipefail
IN=$1; OUT=$2; G=${3:-4.5}
ffmpeg -v error -y -i "$IN" -af "volume=${G}dB,alimiter=limit=0.84:level=false" -ar 48000 "$OUT"
ffmpeg -nostats -i "$OUT" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
