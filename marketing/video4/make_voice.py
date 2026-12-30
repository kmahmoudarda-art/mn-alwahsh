"""Game-show host voice-over (gTTS Arabic, pitched down + sped up + presence EQ + slap echo + compression).
Step 1: python make_voice.py gen <workdir>   -> per-line clips + timing.json (durations)
Step 2: python make_voice.py mix <workdir>   -> mixes over audio.wav (start times from LINES) -> audio_vo.wav"""
import subprocess, sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
MODE, WORK = sys.argv[1], sys.argv[2]
# (id, start second, text)  -- start times follow scene.html timeline
LINES = json.load(open(os.path.join(HERE, "lines.json")))

HOST = ("aresample=44100,asetrate=44100*0.93,aresample=44100,atempo=1.4,highpass=f=110,"
        "equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=220:t=q:w=1:g=2,"
        "acompressor=threshold=0.06:ratio=5:attack=5:release=120:makeup=3,"
        "aecho=0.8:0.5:70|140:0.22|0.12")
def dur(p):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]).decode().strip())

if MODE == "gen":
    from gtts import gTTS
    info = {}
    for L in LINES:
        raw = os.path.join(WORK, L["id"]+"_raw.mp3"); out = os.path.join(WORK, L["id"]+".wav")
        gTTS(L["text"], lang="ar").save(raw)
        subprocess.check_call(["ffmpeg","-y","-v","error","-i",raw,"-af",
          "silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=stop_periods=-1:stop_duration=0.22:stop_threshold=-40dB:stop_silence=0.1,"+HOST, out])
        info[L["id"]] = round(dur(out),2); print(L["id"], info[L["id"]], L["text"])
    json.dump(info, open(os.path.join(WORK,"timing.json"),"w"), indent=1)
else:
    inputs=[]; filt=[]; labels=[]; ends=[]
    for i,L in enumerate(LINES):
        p=os.path.join(WORK,L["id"]+".wav"); d=dur(p); ms=int(L["t"]*1000)
        ends.append((L["id"],L["t"],round(L["t"]+d,2)))
        inputs+=["-i",p]
        filt.append(f"[{i+1}:a]aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]"); labels.append(f"[v{i}]")
    for a,b in zip(ends,ends[1:]):
        assert a[2] <= b[1]-0.05, f"overlap {a} {b}"
    print(ends)
    filt.append("".join(labels)+f"amix=inputs={len(LINES)}:normalize=0:dropout_transition=0,volume=1.9,alimiter=limit=0.95[vo]")
    filt.append("[vo]apad=whole_dur=43.5,asplit=2[vo1][vo2]")
    filt.append("[0:a][vo1]sidechaincompress=threshold=0.02:ratio=9:attack=15:release=300:makeup=1[duck]")
    filt.append("[duck][vo2]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[out]")
    subprocess.check_call(["ffmpeg","-y","-v","error","-i",os.path.join(HERE,"audio.wav")]+inputs+["-filter_complex",";".join(filt),"-map","[out]","-ar","44100",os.path.join(HERE,"audio_vo.wav")])
    print("mixed")
