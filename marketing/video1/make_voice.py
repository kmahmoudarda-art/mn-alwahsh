"""Generates the Arabic female voice-over (one clip per line, so each can be timed to its scene)
and mixes it over audio.wav -> audio_vo.wav, ducking the music under the voice.

Needs: pip install gTTS   (free Arabic female voice via Google Translate TTS; the script text is sent to that service)
Usage: python3 make_voice.py <workdir>
"""
import subprocess, sys, json, os
from gtts import gTTS

WORK = sys.argv[1]
TEMPO = 1.22   # speak a little faster for energy
HERE = os.path.dirname(os.path.abspath(__file__))

# (id, start second, text)  -- start times follow the scene timeline in scene.html
LINES = [
    ("l1", 0.25, "سؤال سريع! ما هي عاصمة أستراليا؟"),
    ("l3", 4.40, "قلتوا سيدني؟"),
    ("l4", 5.50, "فخّ!"),
    ("l5", 6.50, "كانبرا!"),
    ("l6", 8.80, "هذي لعبة كاملة!"),
    ("l7", 10.80, "من الوحش! أكثر من مئة وخمسين ألف سؤال!"),
    ("f2", 14.90, "كل فريق يختار ثلاث فئات"),
    ("f3", 17.80, "فخاخ ومفاجآت!"),
    ("f5", 19.90, "والأعلى نقاطاً... هو الوحش!"),
    ("p1", 22.50, "صراخ... ضحك... وتحدّي!"),
    ("e1", 26.90, "العبوا الحين على آيفون، وأندرويد، أو من المتصفح!"),
    ("e2", 31.80, "الرابط في أول تعليق!"),
]

def gen():
    for lid, _, text in LINES:
        raw = os.path.join(WORK, f"{lid}_raw.mp3"); out = os.path.join(WORK, f"{lid}.mp3")
        gTTS(text, lang="ar").save(raw)
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,atempo={TEMPO},highpass=f=90,acompressor=threshold=0.1:ratio=3", out])

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode().strip())

gen()
info = []
inputs = []; filt = []; labels = []
for i, (lid, st, text) in enumerate(LINES):
    p = os.path.join(WORK, f"{lid}.mp3")
    d = dur(p); info.append((lid, st, round(d, 2), round(st + d, 2)))
    inputs += ["-i", p]
    ms = int(st * 1000)
    filt.append(f"[{i+1}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]")
    labels.append(f"[v{i}]")
json.dump(info, open(os.path.join(WORK, "timing.json"), "w"), ensure_ascii=False, indent=1)
for r in info: print(r)

filt.append("".join(labels) + f"amix=inputs={len(LINES)}:normalize=0:dropout_transition=0,volume=2.2,alimiter=limit=0.95[vo]")
filt.append("[vo]asplit=2[vo1][vo2]")
filt.append("[0:a][vo1]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350:makeup=1[duck]")
filt.append("[duck][vo2]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[out]")
cmd = ["ffmpeg", "-y", "-v", "error", "-i", os.path.join(HERE, "audio.wav")] + inputs + \
      ["-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "44100", os.path.join(HERE, "audio_vo.wav")]
subprocess.check_call(cmd)
print("mixed ->", os.path.join(HERE, "audio_vo.wav"))
