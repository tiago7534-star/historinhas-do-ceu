import json,sys,numpy as np,soundfile as sf
from roteiro import MUSICA,MULTIDAO,EFEITOS
import roteiro as _Q
SUAVE=getattr(_Q,'MUSICA_SUAVE',False)
LG=sys.argv[1]
from scipy.signal import lfilter,butter,sosfilt
TL=json.load(open("tl.json"))[LG];SR=48000;L=int(TL["total"]*SR);C=TL["cenas"];v=np.zeros(L);m=np.zeros((L+SR*8,2));fx=np.zeros((L+SR*8,2));r=np.random.RandomState(2)
for c in C:
    x,_=sf.read(f"voz_{LG}/{c['i']:02d}.wav");i=int(c["voz"]*SR);x=x[:L-i];v[i:i+len(x)]+=x
hz=lambda n:440*2**((n-69)/12); cache={}
def corda(n,d=2.0,br=.5):
    k=(n,d,br)
    if k not in cache:
        N=int(SR/hz(n));b=r.uniform(-1,1,N);b=lfilter([br],[1,br-1],b);b/=np.abs(b).max();M=int(d*SR);a=np.zeros(N+2);a[0]=1;a[N]=a[N+1]=-.4982;e=np.zeros(M);e[:N]=b;y=lfilter([1],a,e);cache[k]=y*np.minimum(1,(M-np.arange(M))/4800)
    return cache[k]
def sino(n,d=1.6):
    t=np.arange(int(d*SR))/SR;f=hz(n);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6)+.2*np.sin(2*np.pi*f*2*t))*np.exp(-t*3.6)*np.minimum(1,t/.004)
def pad(n,d):
    t=np.arange(int(d*SR))/SR;f=hz(n);e=np.minimum(1,t/1.)*np.minimum(1,np.maximum(0,d-t)/1.2);return [sum(np.sin(2*np.pi*f*k*(1+s*w)*t+k)*a for k,a,w in((1,1,.0013),(2,.3,.001),(3,.12,.0016)))*e for s in(1,-1)]
def put(B,t,y,g,p=.5):
    i=int(t*SR)
    if i<0 or i>=len(B): return
    y=y[:len(B)-i];B[i:i+len(y),0]+=y*g*(1-p)*1.4;B[i:i+len(y),1]+=y*g*p*1.4
mai=lambda b:[b,b+4,b+7,b+12,b+16];men=lambda b:[b,b+3,b+7,b+12,b+15]
A=dict(alegre=(104,[mai(48),mai(53),mai(55),mai(48),men(57-12),mai(53),mai(55),mai(48)],1.),triste=(66,[men(57-12),mai(53-12),mai(48),mai(55-12)],.8),corre=(132,[mai(50),mai(55),mai(57),mai(50),men(59-12),mai(55),mai(57),mai(50)],1.),
 terno=(76,[mai(53),mai(48),men(50),mai(58-12),mai(53),mai(48),mai(58-12),mai(48)],1.),festa=(116,[mai(55),mai(48),mai(50),mai(55),men(52),mai(48),mai(50),mai(55)],1.),calmo=(72,[mai(48),men(57-12),mai(53),mai(55)],.9))
NC=len(C);S=MUSICA+[(NC,None)]
T0=lambda i:C[i]['ini'] if i<NC else TL['total']
def piano(n,d=3.2,vel=.6):
    k=(n,round(d,2),round(vel,2))
    if k in cache: return cache[k]
    t=np.arange(int(d*SR))/SR;f=hz(n);y=np.zeros(len(t))
    for j in range(1,9):
        fj=j*f*np.sqrt(1+.0004*j*j)
        if fj>9000: break
        a=(vel**(.6+.25*j))/j**1.4;dec=(.55+.38*j)*(f/260)**.35
        y+=a*(np.sin(2*np.pi*fj*t)+.6*np.sin(2*np.pi*fj*1.0006*t+j))*np.exp(-t*dec)
    y*=np.minimum(1,t/.004)*np.minimum(1,(len(t)-np.arange(len(t)))/2400);y/=max(1e-9,np.abs(y).max());cache[k]=y*vel;return cache[k]
if SUAVE:
    for (a,n),(z,_) in zip(S,S[1:]):
        bpm,ac,g=A[n];B=60/min(92,max(84,bpm*.85));t=T0(a);fim=T0(z);k=0
        while t<fim-.3:
            c=ac[k%len(ac)]
            put(m,t,piano(c[0],4.0,.38),.45,.42)
            for j,q in enumerate([1,2,3,2]):
                tt=t+j*B+(.03*r.rand() if j else 0)
                if tt<fim-.2: put(m,tt,piano(c[q]+24 if q<3 else c[q]+12,2.6,.30+.06*(j==0)+.03*r.rand()),.5,.5+.12*(j%2))
            for j,q in enumerate([4,3,4] if k%2 else [3,4,3]):
                if t+(j+1.5)*B<fim-.3 and (k%4<2 or j!=1): put(m,t+(j+1.5)*B,piano(c[q]+24,2.2,.2),.38,.62)
            t+=4*B;k+=1
    ir=r.randn(int(1.8*SR))*np.exp(-np.arange(int(1.8*SR))/SR/.45);ir[:int(.012*SR)]=0;ir/=np.sqrt((ir**2).sum())
    from scipy.signal import fftconvolve
    for ch in(0,1): m[:,ch]=m[:,ch]+.35*fftconvolve(m[:,ch],np.roll(ir,ch*37))[:len(m)]
for (a,n),(z,_) in zip(S,S[1:]) if not SUAVE else []:
    if SUAVE: n={'corre':'terno','festa':'alegre','alegre':'calmo','triste':'triste','terno':'terno','calmo':'calmo'}[n]
    bpm,ac,g=A[n];B=60/bpm;t=T0(a);fim=T0(z);k=0
    while t<fim-.2:
        c=ac[k%len(ac)];dur=min(4*B,fim-t)
        for q in c[1:4]:
            p=pad(q,min(4*B+.8,fim-t+.9));i=int(t*SR)
            for ch in(0,1): y=p[ch][:len(m)-i];m[i:i+len(y),ch]+=y*(.020 if n in('terno','calmo','triste') else .012)*g
        pt={'alegre':[0,3,2,3,1,3,2,3],'corre':[0,2,3,2,4,2,3,2],'festa':[0,3,2,4,1,3,2,4],'terno':[0,2,3,4,3,2,1,2],'calmo':[0,2,3,4,3,2,3,2],'triste':[0,2,3,2,4,2,3,2]}[n]
        for j,q in enumerate(pt):
            tt=t+j*B/2
            if tt<fim-.1: put(m,tt,corda(c[q]+(12 if n in('corre','festa') else 0),1.1 if n in('corre','festa','alegre') else 2.4,.45),(.15 if j%4==0 else .10)*g,.35+.3*(j%2))
        if n in('corre','festa','alegre') and not SUAVE:
            for j in(0,2): 
                if t+j*B<fim-.1: put(m,t+j*B,corda(c[0]-12,.8,.25),.20*g)
            for j in range(8):
                if t+j*B/2<fim-.1: y=r.randn(1400)*np.exp(-np.arange(1400)/260);put(m,t+j*B/2,np.diff(y,append=0),.012 if j%2 else .02,.62)
        if k%2==1 and n!='triste':
            for j,q in enumerate([4,3,4]): 
                if t+(j+1)*B<fim-.1: put(m,t+(j+1)*B,sino(c[q]+12),.022*g,.7)
        t+=4*B;k+=1
# efeitos
def ruido(d,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),r.randn(int(d*SR)))
def murm(i,g):
    d=C[i]['len'];y=ruido(d,250,1100);e=np.interp(np.arange(len(y)),np.arange(0,len(y)+4800,4800),r.uniform(.4,1,len(np.arange(0,len(y)+4800,4800))));f=np.minimum(1,np.minimum(np.arange(len(y)),len(y)-np.arange(len(y)))/9600);put(fx,C[i]['ini'],y/np.abs(y).max()*e*f,g)
for i,g in MULTIDAO: murm(i,g)
exec(EFEITOS)
m=m[:L];fx=fx[:L];w=np.convolve(np.abs(v)[::48],np.ones(300)/300,'same');w=np.repeat(w,48)[:L];w=np.pad(w,(0,L-len(w)));d=1-.55*np.clip(w/.045,0,1)
f=np.ones(L);f[-int(1.5*SR):]=np.linspace(1,0,int(1.5*SR))
rm=np.sqrt((m**2).mean());m*=10**((-35 if SUAVE else -31)/20)/rm;o=(v[:,None]+m*d[:,None]*1.35+fx*.8)*f[:,None];pk=np.abs(o).max();o=np.tanh(o*1.0/ .98)*.95 if pk>.95 else o
sf.write(f"som_{LG}.wav",o,SR);print("pico",pk,"voz",20*np.log10(np.sqrt((v[np.abs(v)>1e-4]**2).mean())),"mus",20*np.log10(rm))
