#!/usr/bin/env bash
# Usage: ./build.sh <frames_dir> <out.mp4> [family_clip.mp4]
# Composites the transparent animation frames over the game's atmosphere video, adds the soundtrack.
# Optional family_clip: real footage of your family playing; it replaces the background during the
# "صراخ ضحك تحدّي" payoff scene (22.3s - 26.7s).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
FR="$1"; OUT="$2"; FAM="$3"
AUDIO="$HERE/audio_vo.wav"; [ -f "$AUDIO" ] || AUDIO="$HERE/audio.wav"
BG="$HERE/../assets/bg_candles.mp4"
BGF="[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=brightness=-0.28:saturation=1.1,gblur=sigma=3[bg]"
if [ -n "$FAM" ]; then
  ffmpeg -y -v error -stream_loop -1 -i "$BG" -framerate 30 -i "$FR/f_%04d.png" -i "$AUDIO" -itsoffset 22.3 -i "$FAM" \
   -filter_complex "$BGF;[3:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=brightness=-0.12[fam];[bg][fam]overlay=0:0:enable='between(t,22.3,26.7)'[b2];[b2][1:v]overlay=0:0:format=auto,format=yuv420p[v]" \
   -map "[v]" -map 2:a -t 34 -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart "$OUT"
else
  ffmpeg -y -v error -stream_loop -1 -i "$BG" -framerate 30 -i "$FR/f_%04d.png" -i "$AUDIO" \
   -filter_complex "$BGF;[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]" \
   -map "[v]" -map 2:a -t 34 -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart "$OUT"
fi
echo "done: $OUT"
