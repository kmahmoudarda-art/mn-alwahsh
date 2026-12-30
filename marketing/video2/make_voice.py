"""Deep, slow, menacing 'monster' narrator for video2.
gTTS Arabic -> pitch down (asetrate 0.72) -> restore pace -> low shelf, chorus, light distortion, echo/reverb.
Then mixed over audio.wav with sidechain ducking -> audio_vo.wav.
Usage: python make_voice.py <workdir>   (needs gTTS; script text is sent to Google Translate TTS)"""
import subprocess, sys, json, os
from gtts import gTTS
WORK=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__))
PITCH=0.72; PACE=0.95   # resulting speed relative to normal speech (slow, dramatic); atempo = PACE/PITCH
# (id, start second, text)
LINES=[
 ("l1",0.95,"في كل عيلة..."),
 ("l2",2.75,"في وحش"),
 ("l3",4.15,"ومن الوحش؟"),
 ("l4",6.10,"من الوحش"),
 ("l5",8.15,"فخاخ... تخصم نقاطك"),
 ("l6",11.15,"اسرق السؤال من خصمك"),
 ("l7",14.35,"أكثر من مئة وخمسين ألف سؤال"),
 ("l8",17.1,"فريقين... فخاخ... ونقاط"),
 ("l9",19.35,"هو الوحش"),
 ("l10",21.4,"العبوا الحين على آيفون... أندرويد... أو المتصفح"),
]
TRIM="silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse"
FX=(f"asetrate=44100*{PITCH},aresample=44100,atempo={PACE/PITCH:.4f},"
    "atempo=1.0,highpass=f=50,equalizer=f=110:t=q:w=1.0:g=7,equalizer=f=3500:t=q:w=1:g=-5,"
    "chorus=0.6:0.9:55|70:0.4|0.32:0.25|0.4:2|1.3,acompressor=threshold=0.08:ratio=4,"
    "asoftclip=type=tanh:threshold=0.5,aecho=0.8:0.6:70|180|320:0.4|0.3|0.2,lowpass=f=6500,volume=2.0,areverse,silenceremove=start_periods=1:start_threshold=-36dB,areverse")
def dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]).decode().strip())
info=[]; inputs=[]; filt=[]; labels=[]
for i,(lid,st,text) in enumerate(LINES):
    raw=os.path.join(WORK,f"{lid}_raw.mp3"); out=os.path.join(WORK,f"{lid}.wav")
    if not os.path.exists(raw): gTTS(text,lang="ar").save(raw)
    subprocess.check_call(["ffmpeg","-y","-v","error","-i",raw,"-af",TRIM+","+FX,"-ar","44100",out])
    d=dur(out); info.append((lid,st,round(d,2),round(st+d,2)))
    inputs+=["-i",out]; ms=int(st*1000)
    filt.append(f"[{i+1}:a]aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]"); labels.append(f"[v{i}]")
json.dump(info,open(os.path.join(WORK,"timing.json"),"w"),ensure_ascii=False,indent=1)
for r in info: print(r)
for a,b in zip(info,info[1:]): assert a[3]<=b[1]-0.05, ("overlap",a,b)
assert info[-1][3]<24.9, "last line too late"
filt.append("".join(labels)+f"amix=inputs={len(LINES)}:normalize=0:dropout_transition=0,alimiter=limit=0.95[vo]")
filt.append("[vo]asplit=2[vo1][vo2]")
filt.append("[0:a][vo1]sidechaincompress=threshold=0.015:ratio=8:attack=20:release=500:makeup=1[duck]")
filt.append("[duck][vo2]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[out]")
subprocess.check_call(["ffmpeg","-y","-v","error","-i",os.path.join(HERE,"audio.wav")]+inputs+["-filter_complex",";".join(filt),"-map","[out]","-ar","44100",os.path.join(HERE,"audio_vo.wav")])
print("mixed ->",os.path.join(HERE,"audio_vo.wav"))
