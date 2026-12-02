#!/usr/bin/env bash
# Two-pass x264 for footage-heavy films (keeps ~60 s ≤ ~3 MB). SPDX-License-Identifier: MIT
# Usage: encode.sh picture.mp4 final16.wav out.mp4 [video_kbps=300] [duration_s]
# For pure line animation, one pass is enough: -crf 28 -tune animation.
set -euo pipefail
PIC=$1; WAV=$2; OUT=$3; VB=${4:-300}; T=${5:-}
TT=(); [ -n "$T" ] && TT=(-t "$T")
LOG=$(mktemp -d)/x264
ffmpeg -v error -y -i "$PIC" "${TT[@]}" -c:v libx264 -preset slow -b:v ${VB}k -tune animation -pix_fmt yuv420p -r 30 -pass 1 -passlogfile "$LOG" -an -f mp4 /dev/null
ffmpeg -v error -y -i "$PIC" -i "$WAV" "${TT[@]}" -map 0:v -map 1:a -c:v libx264 -preset slow -b:v ${VB}k -tune animation -pix_fmt yuv420p -r 30 \
  -pass 2 -passlogfile "$LOG" -c:a aac -b:a 96k -ar 48000 -movflags +faststart "$OUT"
ls -l "$OUT"
