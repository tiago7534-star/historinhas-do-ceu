# linha do tempo comum aos idiomas -> tl.json
import json,numpy as np,soundfile as sf,re
import roteiro as Q
R=[l.split("|") for l in Q.FALAS.split("\n")];D=json.load(open("dur.json"));FPS=24;SR=48000;LGS=[l for l in("pt","en") if l in D];T=0;INI=[];LEN=[]
for i in range(len(R)):
    L=round((Q.PRE.get(i,.2)+max(D[l][i] for l in LGS)+.38+Q.EXTRA.get(i,0))*FPS)/FPS; INI.append(T);LEN.append(L);T+=L
def leg(t):
    out=[]
    for fr in re.findall(r"[^.!?…]+[.!?…]+",t):
        fr=fr.strip()
        while len(fr)>58:
            k=[m.end() for m in re.finditer(r"(?<!very)[,:] ",fr) if 14<m.end()<58] or [m.end() for m in re.finditer(r" (?=e |que |para |com |de |mas |na |no |and |that |to |with |of |but |in |at |who |for )",fr) if 18<m.end()<56] or [m.end() for m in re.finditer(" ",fr) if 18<m.end()<56]
            k=min(k,key=lambda x:abs(x-len(fr)/2)); out.append(fr[:k].strip()); fr=fr[k:]
        out.append(fr)
    j=[]
    for x in out:
        if j and len(j[-1])+len(x)<34: j[-1]+=" "+x
        else: j.append(x)
    return j
def onsets(x,g=.17):
    e=np.array([np.abs(x[k:k+960]).max()>.05 for k in range(0,len(x)-960,960)]);n=int(g/.02);return [0]+[k*.02 for k in range(1,len(e)) if k>n and e[k] and not e[k-n:k].any()]
TLS={}
for lg in LGS:
    col=1 if lg=="pt" else 2;C=[];X={}
    def quando(i,pal,_c=col,_l=lg):
        t=R[i][_c];p=t.find(pal);assert p>=0,(i,pal,_l);x=X.setdefault(i,sf.read(f"voz_{_l}/{i:02d}.wav")[0]);S=[m.span() for m in re.finditer(r"[^.!?…]+[.!?…]+\s*",t)];o=onsets(x);d=len(x)/SR
        for g in(.17,.12,.24,.3,.36):
            o=onsets(x,g)
            if len(o)==len(S): break
        else: return d*p/len(t)
        k=[a<=p<b for a,b in S].index(True);f=(o+[d])[k+1]-(.25 if k+1<len(o) else 0);return round(o[k]+(f-o[k])*(p-S[k][0])/(S[k][1]-S[k][0]),2)
    for i,l in enumerate(R):
        t=l[col];d=D[lg][i];v=INI[i]+Q.PRE.get(i,.2);S=leg(t);n=[len(s)+4 for s in S];a=0;SS=[]
        for s,k in zip(S,n): SS.append([round(v+d*a/sum(n),3),round(v+d*(a+k)/sum(n),3),s]);a+=k
        C.append(dict(i=i,q=l[0],ini=INI[i],len=LEN[i],voz=v,dur=d,leg=SS))
    N=round(T*FPS);bo=np.zeros((N,3))
    for c in C:
        x,_=sf.read(f"voz_{lg}/{c['i']:02d}.wav")
        for f in range(round(c['ini']*FPS),min(N,round((c['ini']+c['len'])*FPS))):
            k=int((f/FPS-c['voz'])*SR);w=x[max(0,k-800):max(0,k+800)]
            if len(w)<1600: continue
            rm=np.sqrt((w**2).mean());sp=np.abs(np.fft.rfft(w*np.hanning(1600)));fr=np.fft.rfftfreq(1600,1/SR);m=(fr>250)&(fr<3500);ce=(sp[m]*fr[m]).sum()/max(1e-9,sp[m].sum());a=min(1,rm/.11);bo[f]=[a,a*np.clip((ce-1100)/700,0,1),a*np.clip((900-ce)/450,0,1)]
    b=bo.copy();b[1:-1]=.2*bo[:-2]+.6*bo[1:-1]+.2*bo[2:]
    M=Q.marcas(quando,lg);TLS[lg]=dict(total=T,fps=FPS,cenas=C,boca=b.round(3).tolist(),marcas=M,txt=Q.TEXTOS_EN if lg=="en" else {});print(lg,"marcas",M)
json.dump(TLS,open("tl.json","w"));print("DURAÇÃO",round(T,1),"s =",f"{int(T//60)}:{int(T%60):02d}","quadros",N,"cenas",len(R))
