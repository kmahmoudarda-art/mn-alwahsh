#!/usr/bin/env bash
# Usage: ./build.sh <frames_dir> <out.mp4>
# Reproduce: python3 make_audio.py audio.wav ; python make_voice.py gen <work> ; python make_voice.py mix <work>
#            node render.js <frames_dir> all ; ./build.sh <frames_dir> out.mp4
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
FR="$1"; OUT="$2"
ffmpeg -y -v error -stream_loop -1 -i "$HERE/../assets/bg_candles.mp4" -framerate 30 -i "$FR/f_%04d.png" -i "$HERE/audio_vo.wav" \
 -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=brightness=-0.28:saturation=1.1,gblur=sigma=3[bg];[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]" \
 -map "[v]" -map 2:a -t 43.5 -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart "$OUT"
echo "done: $OUT"
