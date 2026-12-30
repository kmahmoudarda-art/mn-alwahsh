"""Two-voice dialogue (Dad = low/grumpy, Girl = bright/cheeky) from gTTS Arabic, pitch-shifted with ffmpeg,
panned (dad right / girl left, matching the on-screen layout), mixed over audio.wav with sidechain ducking.
Usage: python make_voice.py <workdir>   (needs gTTS; text is sent to Google Translate TTS)"""
import subprocess, sys, json, os
from gtts import gTTS
WORK=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__))
# (id, speaker, start second, text) -- start times follow scene.html
LINES=[
 ("d1","dad",0.30,"أنا أعرف كل شي! ما راح تغلبيني!"),
 ("g1","girl",4.30,"أتحداك يا بابا... من الوحش؟"),
 ("d2","dad",7.00,"فخ؟! لا لا لا!"),
 ("g2","girl",9.50,"هههه! الحين أسرق السؤال منك!"),
 ("g3","girl",12.60,"فزت يا بابا!"),
 ("d3","dad",14.00,"مرة ثانية!"),
 ("g4","girl",17.20,"أكثر من مئة وخمسين ألف سؤال!"),
 ("g5","girl",19.80,"العبوا على آيفون، أندرويد، أو المتصفح!"),
 ("d4","dad",23.00,"والرابط في أول تعليق!")]
FX={"dad":"aresample=44100,asetrate=44100*0.80,aresample=44100,atempo=1.45,lowpass=f=5500,acompressor=threshold=0.1:ratio=3",
    "girl":"aresample=44100,asetrate=44100*1.12,aresample=44100,atempo=1.40,highpass=f=150,acompressor=threshold=0.1:ratio=3"}
PAN={"dad":"pan=stereo|c0=0.55*c0|c1=0.95*c0","girl":"pan=stereo|c0=0.95*c0|c1=0.55*c0"}
TRIM="silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,"
def dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]).decode())
info=[];inputs=[];filt=[]
for i,(lid,who,st,text) in enumerate(LINES):
    raw=os.path.join(WORK,lid+"_raw.mp3"); out=os.path.join(WORK,lid+".wav")
    if not os.path.exists(raw): gTTS(text,lang="ar").save(raw)
    subprocess.check_call(["ffmpeg","-y","-v","error","-i",raw,"-af",TRIM+FX[who],out])
    d=dur(out); info.append((lid,st,round(d,2),round(st+d,2)))
    inputs+=["-i",out]; ms=int(st*1000)
    filt.append(f"[{i+1}:a]aformat=sample_rates=44100:channel_layouts=mono,{PAN[who]},adelay={ms}|{ms}[v{i}]")
for a,b in zip(info,info[1:]): assert a[3]<b[1],("overlap",a,b)
json.dump(info,open(os.path.join(WORK,"timing.json"),"w"),ensure_ascii=False)
for r in info: print(r)
filt.append("".join(f"[v{i}]" for i in range(len(LINES)))+f"amix=inputs={len(LINES)}:normalize=0:dropout_transition=0,volume=2.4,alimiter=limit=0.95[vo]")
filt.append("[vo]asplit=2[vo1][vo2]")
filt.append("[0:a][vo1]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350:makeup=1[duck]")
filt.append("[duck][vo2]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[out]")
subprocess.check_call(["ffmpeg","-y","-v","error","-i",os.path.join(HERE,"audio.wav")]+inputs+["-filter_complex",";".join(filt),"-map","[out]","-ar","44100",os.path.join(HERE,"audio_vo.wav")])
print("mixed")
