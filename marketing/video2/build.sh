#!/usr/bin/env bash
# Usage: ./build.sh <frames_dir> <out.mp4>
# Composites transparent frames over the dark candle video (darkened, red-tinted) + soundtrack.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
FR="$1"; OUT="$2"
BG="$HERE/../assets/bg_candles.mp4"
BGF="[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=brightness=-0.38:saturation=.55:contrast=1.15,colorbalance=rs=.18:gs=-.05:bs=-.1,gblur=sigma=4[bg]"
ffmpeg -y -v error -stream_loop -1 -i "$BG" -framerate 30 -i "$FR/f_%04d.png" -i "$HERE/audio_vo.wav" \
 -filter_complex "$BGF;[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v];[2:a]apad,atrim=0:25[a]" \
 -map "[v]" -map "[a]" -t 25 -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart "$OUT"
echo "done: $OUT"
