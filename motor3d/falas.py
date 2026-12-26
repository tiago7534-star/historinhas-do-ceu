# grava todas as falas em cada idioma: python3 falas.py [pt] [en]
import sherpa_onnx as so, numpy as np, soundfile as sf, os, json, subprocess, re, difflib, hashlib, shutil, sys
from roteiro import FALAS,VOZES,PRONUNCIA
import roteiro as _Q
KOK=getattr(_Q,'KOKORO',{})
if KOK:
    from kokoro_onnx import Kokoro
    _K=Kokoro(os.path.expanduser('~/kok/kokoro-v1.0.onnx'),os.path.expanduser('~/kok/voices-v1.0.bin'))
class _R: pass
def gera(LG,q,fala,g,v,te):
    k=KOK.get(LG,{}).get(q)
    if not k: return t.generate(fala,g)
    s,sr=_K.create(fala,voice=k[0],speed=k[1]*v/VOZES[q][1]*(1+.01*te),lang='pt-br' if LG=='pt' else 'en-us');o=_R();o.samples=s;o.sample_rate=sr;return o
R=[l.split("|") for l in FALAS.split("\n")]; assert all(len(l)==3 for l in R),[l for l in R if len(l)!=3]
d=os.path.expanduser("~/vz/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/")
t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=d+"duration_predictor.int8.onnx",text_encoder=d+"text_encoder.int8.onnx",vector_estimator=d+"vector_estimator.int8.onnx",vocoder=d+"vocoder.int8.onnx",tts_json=d+"tts.json",unicode_indexer=d+"unicode_indexer.bin",voice_style=d+"voice.bin"),num_threads=2)))
A=os.path.expanduser("~/vz/sherpa-onnx-whisper-small/small-"); lim=lambda s:re.sub(r"[^\w ]","",s.lower()).split(); SR=48000; os.makedirs("cache",exist_ok=True)
DUR=json.load(open("dur.json")) if os.path.exists("dur.json") else {}
for LG in sys.argv[1:] or ["pt","en"]:
    w=so.OfflineRecognizer.from_whisper(encoder=A+"encoder.int8.onnx",decoder=A+"decoder.int8.onnx",tokens=A+"tokens.txt",language=LG,num_threads=2); os.makedirs(f"voz_{LG}",exist_ok=True); D=[]
    for i,l in enumerate(R):
        q,tx=l[0],l[1 if LG=="pt" else 2]; sid,sp,tom=VOZES[q]; fala=tx
        for a,b in PRONUNCIA.get(LG,{}).items(): fala=fala.replace(a,b)
        alvo=DUR["pt"][i] if LG!="pt" and "pt" in DUR else None  # inglês acompanha o tempo do português
        h=hashlib.md5(repr((LG,fala,VOZES[q],alvo and round(alvo,2),KOK.get(LG,{}).get(q))).encode()).hexdigest()[:12]; out=f"voz_{LG}/{i:02d}.wav"
        if not os.path.exists(f"cache/{h}.wav"):
            best=None; v=sp
            for te in range(4):
                g=so.GenerationConfig(); g.sid=sid; g.speed=v/tom*(1+.01*te); g.num_steps=16; g.extra={"lang":LG}
                r=gera(LG,q,fala,g,v,te); s=np.array(r.samples,np.float32); k=np.where(np.abs(s)>.012)[0]; s=s[max(0,k[0]-900):k[-1]+2500]
                if te==0 and alvo:
                    z=len(s)/r.sample_rate/tom/alvo; v=sp*min(1.15,max(.90,z)); 
                    if not .94<z<1.05: continue
                st=w.create_stream(); st.accept_waveform(r.sample_rate,s); w.decode_stream(st); ou=st.result.text; sc=difflib.SequenceMatcher(None,lim(tx),lim(ou)).ratio()
                if best is None or sc>best[0]: best=(sc,s,ou,r.sample_rate)
                if sc>.9: break
            sc,s,ou,sr=best; sf.write("tmp.wav",s,int(sr*tom))
            subprocess.run(["ffmpeg","-y","-loglevel","error","-i","tmp.wav","-ar","48000","-ac","1","-af","highpass=f=75,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=120,equalizer=f=3500:t=q:w=1:g=1.5,loudnorm=I=-17:TP=-2",f"cache/{h}.wav"],check=True)
            if sc<.9: print("CONFERIR",LG,i,round(sc,2),tx,"=>",ou)
        shutil.copy(f"cache/{h}.wav",out); x,_=sf.read(out); D.append(len(x)/SR)
    DUR[LG]=D; json.dump(DUR,open("dur.json","w")); print(LG,"soma",round(sum(D),1))
