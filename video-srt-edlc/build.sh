#!/usr/bin/env bash
# Génère les vidéos finales (carré 1:1 et 4:5) avec la bande-son.
# Usage : ./build.sh            (dépendances : node + playwright, python3 + numpy/scipy, ffmpeg)
set -euo pipefail
cd "$(dirname "$0")"
TMP="$(mktemp -d)"
for FMT in 1x1 4x5; do
  OUT="SRT-EDLC-sur-la-route-des-territoires-$FMT.mp4"
  FORMAT=$FMT node export.js 30 "$TMP/video-$FMT.mp4"
  FORMAT=$FMT CUES_OUT="$TMP/cues.json" node export.js --cues
  python3 audio.py "$TMP/cues.json" "$TMP/audio.wav"
  ffmpeg -loglevel error -y -i "$TMP/video-$FMT.mp4" -i "$TMP/audio.wav" \
    -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
  echo "→ $OUT"
done
rm -rf "$TMP"
