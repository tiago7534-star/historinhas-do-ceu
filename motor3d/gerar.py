# Gera pessoas realistas (malha CC0 do MakeHuman) -> gente_<nome>.bin/json
import sys, os
from base import *
import scipy.sparse as sp
from scipy.spatial import cKDTree
V0,VT,F=load(); N=len(V0)
rig=json.load(open(D+"rigs/default.mhskel")); W=json.load(open(D+"rigs/"+rig["weights_file"]))["weights"]
S=0.115; SAI=''
def smooth01(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def norm(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def apply(V,n,w):
    if w==0: return
    I,X=tgt(n); V[I]+=X*w
def delta(n):
    d=np.zeros((N,3)); I,X=tgt(n); d[I]=X; return d
def mag(*n):
    m=sum(np.linalg.norm(delta(x),axis=1) for x in n); return m/m.max()
# ---------- subdivisão Catmull-Clark como matriz esparsa
def cc(faces,n):
    E={};ef=[]
    nf=len(faces); rows=[];cols=[];vals=[]
    ring=[[] for _ in range(n)]
    for fi,f in enumerate(faces):
        for a,b in zip(f,f[1:]+f[:1]):
            k=(min(a,b),max(a,b))
            if k not in E: E[k]=len(E); ef.append([])
            ef[E[k]].append(fi)
    ek=list(E); ne=len(ek)
    Fm=sp.lil_matrix((nf,n))
    for fi,f in enumerate(faces):
        for a in f: Fm[fi,a]+=1/len(f)
    Fm=Fm.tocsr()
    Mid=sp.csr_matrix((np.full(2*ne,.5),(np.repeat(np.arange(ne),2),np.array(ek).ravel())),shape=(ne,n))
    bd=np.array([len(x)!=2 for x in ef])
    r=[];c=[]
    for i,x in enumerate(ef):
        if len(x)==2: r+=[i,i]; c+=x
    EF=sp.csr_matrix((np.full(len(r),.5),(r,c)),shape=(ne,nf))
    Ep=sp.diags(np.where(bd,1,.5))@Mid+sp.diags(np.where(bd,0,.5))@EF@Fm
    # vértices
    vf=sp.csr_matrix((np.ones(sum(map(len,faces))),([a for f in faces for a in f],[i for i,f in enumerate(faces) for a in f])),shape=(n,nf))
    val=np.asarray(vf.sum(1)).ravel(); val1=np.maximum(val,1)
    ve=sp.csr_matrix((np.ones(2*ne),(np.array(ek).ravel(),np.repeat(np.arange(ne),2))),shape=(n,ne)); vd=np.maximum(np.asarray(ve.sum(1)).ravel(),1)
    isb=np.zeros(n,bool); 
    for k,b in zip(ek,bd):
        if b: isb[k[0]]=isb[k[1]]=True
    vb=ve@sp.diags(bd.astype(float)); nb=np.maximum(np.asarray(vb.sum(1)).ravel(),1)
    inn=sp.diags(1/val1)@(sp.diags(1/val1)@vf@Fm)+sp.diags(2/val1)@(sp.diags(1/vd)@ve@Mid)+sp.diags((val1-3)/val1)
    bou=sp.diags(np.full(n,.5))+sp.diags(.5/nb)@vb@Mid
    Vp=sp.diags((~isb).astype(float))@inn+sp.diags(isb.astype(float))@bou
    Vp=Vp+sp.diags((val==0).astype(float))
    M=sp.vstack([Vp,Ep,Fm]).tocsr()
    out=[]
    for fi,f in enumerate(faces):
        m=len(f)
        for i in range(m):
            a=f[i];b=f[(i+1)%m];p=f[i-1]
            out.append([a,n+E[(min(a,b),max(a,b))],n+ne+fi,n+E[(min(a,p),max(a,p))]])
    return M,out
def compact(faces,extra):
    u=np.unique([a for f in faces for a in f]); m=-np.ones(extra,int); m[u]=np.arange(len(u))
    return u,[[int(m[a]) for a in f] for f in faces]
def tris(q): 
    q=np.array(q); return np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]])
def normals(P,T):
    n=np.zeros_like(P); fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for i in range(3): np.add.at(n,T[:,i],fn)
    return norm(n)
# ---------- ossos (junta os da face na cabeça)
def alvo(b):
    if b in('jaw',) or b.split('0')[0].split('.')[0] in('oculi','orbicularis','levator','oris','risorius','temporalis','tongue','special','eye'): return 'head'
    if b.startswith('toe'): return 'foot'+b[-2:]
    if b.startswith('breast'): return 'spine02'
    if b.startswith('metacarpal'): return 'wrist'+b[-2:]
    return b
BON=[b for b in rig["bones"] if alvo(b)==b]
def ordem(b):
    d=0
    while rig["bones"][b]["parent"]: b=rig["bones"][b]["parent"]; d+=1
    return d
BON.sort(key=ordem); BI={b:i for i,b in enumerate(BON)}
WM=np.zeros((N,len(BON)))
for b,l in W.items():
    for v,w in l: WM[v,BI[alvo(b)]]+=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-9)
def parente(b):
    p=rig["bones"][b]["parent"]
    return None if p is None else BI[alvo(p)]
def top4(w):
    i=np.argsort(-w,1)[:,:4]; x=np.take_along_axis(w,i,1); x/=x.sum(1,keepdims=True); return i,x

G={}
for g,f in F: G.setdefault(g if not g.startswith('helper-') or 'lash' not in g else g[:17],[]).append([a for a,_ in f])

def cc2(f,n,lod):
    m1,q1=cc(f,n)
    if lod: return m1,q1
    m2,q2=cc(q1,m1.shape[0]); return m2@m1,q2
LUP=[[a for a,_ in f] for g,f in F if 'eyelashes-2' in g]
_l=np.maximum(mag('mouth/mouth-upperlip-volume-incr'),mag('mouth/mouth-lowerlip-volume-incr'))
_ad={}
for f in G['body']:
    for a in f: _ad.setdefault(a,set()).update(f)
_b=[a for f in G['body'] for a in f]; _s=min(set(_b),key=lambda a:np.linalg.norm(V0[a]-[0,6.97,1.04]))
_d={_s:0}; _q=[_s]
for a in _q:
    for c in _ad[a]:
        if c not in _d: _d[c]=_d[a]+1; _q.append(c)
BOLSA={a for a in _d if _d[a]<=8}
def pessoa(nome,o):
    V=V0.copy(); R=o['raca']; gen=o['gen']
    for a,wa in o['idade'].items():
        for r,wr in R.items(): apply(V,f"macrodetails/{r}-{gen}-{a}",wr*wa)
        apply(V,f"macrodetails/universal-{gen}-{a}-averagemuscle-{o.get('peso','averageweight')}",wa)
    for n,w in o.get('extra',{}).items():
        if n.startswith('LR:'): 
            for s in 'lr': apply(V,n[3:].replace('/','/'+s+'-',1),w)
        else: apply(V,n,w)
    hv=np.array(sorted({a for f in G['body'] for a in f if WM[a,BI['head']]>.6}))
    esc=np.ptp(V[hv,0])/np.ptp(V0[hv,0])   # tamanho da cabeça p/ escalar expressões
    J=lambda n: V[rig["joints"][rig["bones"][n]["head"]]].mean(0)
    joints=np.array([J(b) for b in BON])
    chao=V[[a for f in G['body'] for a in f],1].min()
    # ---- expressões
    ex=lambda **k: sum(w*sum(wr*delta(f"expression/units/{r}/{n.replace('_','-')}") for r,wr in R.items()) for n,w in k.items())*esc
    MO={'pisca':ex(eye_left_closure=1,eye_right_closure=1),
        'sorriso':ex(mouth_corner_puller=1.0,mouth_retraction=.35,eye_left_slit=.25,eye_right_slit=.25,mouth_elevation=.12),
        'abre':ex(mouth_open=.8),'largo':ex(mouth_retraction=.6,mouth_parling=.25),'bico':ex(mouth_pursing=.7,mouth_protusion=.3),
        'sobe':ex(eyebrows_left_up=1,eyebrows_right_up=1,eye_left_opened_up=.5,eye_right_opened_up=.5),
        'triste':ex(eyebrows_left_inner_up=1,eyebrows_right_inner_up=1,mouth_depression=.5)}
    MK=list(MO)
    parts=[]
    def add(tipo,P,T,w,col=None,mor=None,nrm=None,extra=None):
        i,x=top4(w); parts.append(dict(tipo=tipo,P=P,T=T,N=normals(P,T) if nrm is None else nrm,i=i,x=x,c=col,m=mor,e=extra))
    # ================= PELE
    vis=WM[:,[BI[b] for b in BON if b in('head','neck01','neck02','neck03','spine01','spine02','clavicle.L','clavicle.R','shoulder01.L','shoulder01.R') or b.startswith(('finger','wrist','lowerarm','foot','lowerleg'))]].sum(1)>.35
    fs=[f for f in G['body'] if all(vis[a] for a in f) and (not any(a in BOLSA for a in f))]
    u,ff=compact(fs,N)
    LOD=o.get('lod'); M1,q=(sp.identity(len(u)).tocsr(),ff) if LOD else cc(ff,len(u)); OP=M1
    ehead=WM[u][:,BI['head']]
    P=OP@V[u]; T=tris(q); nr=normals(P,T); w=OP@WM[u]
    hc=(V[hv].min(0)+V[hv].max(0))/2; top=V[hv,1].max()
    eL=V[list({a for f in G['helper-l-eye'] for a in f})]; eR=V[list({a for f in G['helper-r-eye'] for a in f})]
    cL,cR=[(e.min(0)+e.max(0))/2 for e in(eL,eR)]; eyeY=(cL[1]+cR[1])/2; hw=np.ptp(V[hv,0])/2; hh=top-eyeY
    pel=np.array(o['pele']); col=np.tile(pel,(len(P),1))
    def mix(c,k): 
        k=np.clip(k,0,1)[:,None]; col[:]=col*(1-k)+np.array(c)*k
    A=lambda m: np.asarray(OP@m[u]).ravel()
    lip=np.clip(A(mag('mouth/mouth-upperlip-volume-incr'))*2.2,0,1)
    lip2=np.clip(A(mag('mouth/mouth-lowerlip-volume-incr'))*2.2,0,1)
    ch=A(mag('cheek/l-cheek-volume-incr','cheek/r-cheek-volume-incr')); bag=A(mag('eyes/l-eye-bag-incr','eyes/r-eye-bag-incr'))
    blush=pel*np.array([1.06,.72,.66]); mix(blush,ch*o.get('blush',.45))
    nz=np.exp(-((P[:,0]/(.17*esc))**2+((P[:,1]-(eyeY-.42*esc))/(.16*esc))**2))*(P[:,2]>cL[2]); mix(blush,nz*.35)
    mix(pel*np.array([.80,.66,.62]),bag*.35)
    lc=np.array(o['labio']); mix(lc,smooth01(np.maximum(lip,lip2)*1.25-.15)*.85)
    ear=(np.abs(P[:,0])>hw*.86)&(np.abs(P[:,1]-eyeY)<.6); mix(blush,ear*.3)
    r=np.random.RandomState(4); mm=r.randn(len(P)); 
    Adj=sp.csr_matrix((np.ones(len(T)*3),(T.ravel(),T[:,[1,2,0]].ravel())),shape=(len(P),)*2); Adj=Adj+Adj.T; Adj=sp.diags(1/np.maximum(np.asarray(Adj.sum(1)).ravel(),1))@Adj
    for _ in range(3): mm=Adj@mm
    col*=1+.06*(mm/mm.std())[:,None]*.35
    # ================= CABELO / BARBA (fios em fitas)
    hd=w[:,BI['head']]>.55
    rel=(P-np.array([0,eyeY,hc[2]]))/np.array([hw,hh,hw])
    fr=rel[:,2]  # frente
    linha=o.get('linha',.60)  # altura da linha do cabelo na testa
    lat=np.abs(rel[:,0])
    ln=np.where(fr>.0, linha*smooth01((fr+.02)/.45)-.02+ -.10*smooth01((lat-.55)/.3)*(fr>0), -.75+ .7*smooth01((fr+.28)/.28))
    couro=hd&(rel[:,1]>ln)&~((np.abs(P[:,0])>hw*.9)&(rel[:,1]<.12))
    ck=couro.astype(float)
    for _ in range(2): ck=Adj@ck
    cab=np.array(o['cabelo']); mix(cab*.55,smooth01(ck*1.6-.1)*.99)
    inte=nr; kd=cKDTree(P[hd]); Ph=P[hd]; Nh=nr[hd]
    def fora(X,d):
        _,i=kd.query(X,k=4); n=norm(Nh[i].mean(1)); p=Ph[i].mean(1); s=((X-p)*n).sum(1); return X+n*np.maximum(d-s,0)[:,None]
    Tc=T
    def raizes(mask_v,n,seed):
        rr=np.random.RandomState(seed); m=mask_v[T].min(1); Tm=T[m>0]; ar=np.linalg.norm(np.cross(P[Tm[:,1]]-P[Tm[:,0]],P[Tm[:,2]]-P[Tm[:,0]]),axis=1)*m[m>0]
        k=rr.choice(len(Tm),n,p=ar/ar.sum()); b=rr.dirichlet([1,1,1],n); t=Tm[k]
        g=lambda A: (A[t]*b[...,None]).sum(1)
        return g(P),norm(g(nr)),t,b,rr
    MS={k:OP@m[u] for k,m in MO.items()}
    def fitas(tipo,X,larg,cor,rr,t,b,peso,mor=True,side=None):
        n,s,_=X.shape; tg=norm(np.gradient(X,axis=1))
        cen=np.array([0,eyeY-.1,hc[2]]); out=norm(X-cen); 
        if side is None: side=norm(np.cross(tg,out))
        tw=rr.uniform(-.35,.35,(n,1,1)); side=norm(side+np.cross(tg,side)*tw); nn=norm(np.cross(side,tg)); nn*=np.sign((nn*out).sum(-1,keepdims=True)+1e-9)
        wd=larg*np.array([1]*(s-3)+[.85,.55,.12])[None,:,None]*rr.uniform(.7,1.3,(n,1,1))
        PP=np.stack([X-side*wd/2,X+side*wd/2],2).reshape(-1,3); NN=np.stack([norm(nn-side*.5),norm(nn+side*.5)],2).reshape(-1,3)
        base=(np.arange(n)[:,None]*s+np.arange(s-1)[None])*2; a=base.ravel(); TT=np.vstack([np.c_[a,a+1,a+3],np.c_[a,a+3,a+2]])
        cc_=np.array(cor)[None,None,None]*rr.uniform(.72,1.28,(n,1,1,1)); prof=np.linspace(.72,1.12,s)[None,:,None,None]; cc_=np.broadcast_to(cc_*prof,(n,s,2,3)).reshape(-1,3)
        wv=np.repeat(peso.reshape(n,s,-1) if peso.ndim==3 else np.repeat(peso[:,None],s,1),2,axis=1).reshape(n*s*2,-1)
        mo=None
        if mor:
            mo={k:np.repeat((m[t]*b[...,None]).sum(1),s*2,0) for k,m in MS.items()}
        add(tipo,PP,TT,wv,cc_,mo,NN)
    ut=np.array(sorted({a for f in G['helper-tights'] for a in f})); uu_,ft_=compact(G['helper-tights'],N); Ptr=V[uu_]; Ntr=normals(Ptr,tris(ft_)); ktr=cKDTree(Ptr)
    # cabelo
    if o.get('compr',0)>0:
        n=o.get('fios',5200); X0,n0,t,b,rr=raizes(ck*(ck>.45),n,1); st=o.get('passos',15); L=o['compr']*rr.uniform(.8,1.12,n)*(1-(.30 if o['estilo']=='longo' else 0)*smooth01((hc[2]+.1*hw-X0[:,2])/(hw*.7)))
        X=[X0-n0*.01]; d=n0.copy(); lado=np.sign(X0[:,0]-o.get('risca',0.)+rr.randn(n)*.035); lado[lado==0]=1
        ry=(X0[:,1]-eyeY)/hh; alt=.03+.13*rr.rand(n)*o.get('vol',1)+.07*smooth01(ry)*o.get('vol',1)
        for i in range(1,st):
            h=L/(st-1); k=i/(st-1); p=X[-1]
            frente=smooth01((X0[:,2]-hc[2])/hw)
            if o['estilo']=='longo':
                tras=smooth01((hc[2]+.1*hw-X0[:,2])/(hw*.7)); comb=np.c_[lado*(1.0-.85*tras),np.full(n,-.35-1.2*k)-.8*tras,-.95*frente-.25]
                comb[:]=norm(comb); g=np.array([0,-1,0])*smooth01((k-.15)*2.2)*1.6
                dn=comb*(1-smooth01((k-.25)*2))+g+np.c_[lado*.05,np.zeros(n),np.full(n,-.12)]
            elif o['estilo']=='preso':
                al=np.c_[lado*hw*1.0,np.full(n,eyeY-.28*hh),np.full(n,hc[2]-.28*hw)]; to=al-p; di=np.linalg.norm(to,axis=1); h=np.maximum(di/(st-i),0); d=norm(to); dn=d
            else:
                comb=np.c_[lado*.55+rr.uniform(-.25,.25,n),np.full(n,-.25),frente*o.get('franja',.5)-.45*(1-frente)]
                dn=norm(comb)+n0*.35*(1-k)+np.array([0,-1,0])*k*.7
            d=norm(to) if o['estilo']=='preso' else norm(d*.45+norm(dn)*.75)
            on=o.get('onda',0); wv_=np.c_[np.sin(k*on*6+X0[:,0]*7+X0[:,2]*3+rr.rand(n)*.6),np.zeros(n),np.cos(k*on*6+X0[:,2]*7+rr.rand(n)*.6)]*.034*(on>0)*smooth01(k*2)
            q_=fora(p+d*h[:,None]+wv_,alt*(.45+.55*min(1,k*3)))
            if o['estilo']=='longo': # não cobre o rosto
                rz=(q_[:,2]-hc[2])/hw; ab=(q_[:,1]<eyeY+hh*.45); f_=ab&(rz>.12); q_[f_,2]-=(rz[f_]-.12)*hw*.75; ab2=ab&(np.abs(q_[:,0])<hw*1.02)&(rz>-.35); q_[ab2,0]=np.sign(q_[ab2,0])*hw*1.02+(q_[ab2,0]-np.sign(q_[ab2,0])*hw*1.02)*.4
                pes=q_[:,1]<eyeY-.75*hh
                # sobre os ombros: empurra para fora do tronco
                _,ii=ktr.query(q_); s_=((q_-Ptr[ii])*Ntr[ii]).sum(1); q_[pes]+= (Ntr[ii]*np.maximum(.30-s_,0)[:,None])[pes]
            if o['estilo']=='longo':
                lm=hw*(1.13+.10*rr.rand(n)*0+.16*smooth01((eyeY-.7*hh-q_[:,1])/1.2)); ax_=np.abs(q_[:,0]); ov=ax_>lm; q_[ov,0]=np.sign(q_[ov,0])*(lm+(ax_-lm)*.35)[ov]
            elif o['estilo']=='curto':
                _,i_=kd.query(q_,k=4); s2=((q_-Ph[i_].mean(1))*norm(Nh[i_].mean(1))).sum(1); mx=.13+.10*alt/alt.max(); q_-=norm(Nh[i_].mean(1))*np.maximum(s2-mx,0)[:,None]*.8
            elif o['estilo']=='preso':
                pass
            X.append(q_)
        X=np.stack(X,1)
        for _ in range(2): X[:,1:-1]=X[:,1:-1]*.5+(X[:,:-2]+X[:,2:])*.25
        # pesos: cabeça -> pescoço/coluna nas pontas
        y0=V[hv,1].min(); k=smooth01((y0+.25-X[...,1])/.9)*.75
        pw=np.zeros((n,st,len(BON))); pw[...,BI['head']]=1-k; pw[...,BI['spine01']]=k
        fitas('cabelo',X,o.get('largura',.05),o['cabelo'],rr,t,b,pw,mor=False)
    if o.get('tranca'):  # duas tranças com laço
        for s in(1,-1):
            rr=np.random.RandomState(9); m=17; k=np.linspace(0,1,m); base=np.array([s*hw*1.0,eyeY-.28*hh,hc[2]-.28*hw])
            C=base+np.c_[s*(.10+.16*np.sin(k*2.2)),-k*1.75*esc,-.02+.30*k]
            _,ii=ktr.query(C); sd=((C-Ptr[ii])*Ntr[ii]).sum(1); C+=Ntr[ii]*np.maximum(.22-sd,0)[:,None]
            cor=[]; XX=[]
            for j in range(3):
                ph=j*2*np.pi/3; kk=np.linspace(0,1,40); Cc=np.stack([np.interp(kk,k,C[:,q0]) for q0 in range(3)],1); a=kk*22+ph
                amp=.085*(1-.45*kk); eixo=Cc+np.c_[np.sin(a)*amp,np.zeros(40),np.sin(2*a)*amp*.55]
                for _ in range(46): 
                    an=rr.rand()*6.28; ra=.085*np.sqrt(rr.rand())*(1-.4*kk); XX.append(eixo+np.c_[np.cos(an)*ra,np.zeros(40),np.sin(an)*ra])
            XX=np.array(XX); n=len(XX); pw=np.zeros((n,40,len(BON))); kk2=smooth01(np.linspace(0,1,40))*.6; pw[...,BI['head']]=1-kk2; pw[...,BI['spine01']]=kk2
            ce=C.mean(0); fitas('cabelo',XX,.035,o['cabelo'],rr,None,None,pw,mor=False)
            # laço
            lp=C[-1]-[0,.0,0]; th=np.linspace(0,2*np.pi,13)[:-1]; ring=[];q2=[]
            for a in range(5):
                f_=[.6,1,1.05,1,.6][a]; ring.append(lp+np.c_[np.cos(th)*.12*f_,np.full(12,.10-.05*a),np.sin(th)*.12*f_])
            ring=np.vstack(ring); 
            for a in range(4):
                for j in range(12): q2.append([a*12+j,(a+1)*12+j,(a+1)*12+(j+1)%12,a*12+(j+1)%12])
            pw=np.zeros((len(ring),len(BON))); pw[:,BI['head']]=.4; pw[:,BI['spine01']]=.6
            add('laco',ring,tris([x[::-1] for x in q2]),pw,np.tile(o['laco'],(len(ring),1)))
    # barba e bigode
    if o.get('barba'):
        bx=np.abs(P[:,0])/hw; by=(P[:,1]-eyeY)/esc; mz=P[:,2]
        boca=P[(np.maximum(lip,lip2)>.6)]; bc=(boca.min(0)+boca.max(0))/2; bw=np.ptp(boca[:,0])/2
        jaw=smooth01((-(by)-.52-.50*np.clip(.72-bx,0,1)*0)/.12)  # abaixo da maçã do rosto
        lim=-.92+.62*smooth01((bx-.42)/.42)
        jm=(by<lim)&~((bx>.80)&(by>-.62))&hd&(P[:,1]>V[hv,1].min()+.02)&(fr>-.02)
        big=(np.abs(P[:,0])<bw*1.25)&(P[:,1]>bc[1]+.05)&(P[:,1]<bc[1]+.24*esc)&(fr>.3)
        cav=(np.abs(P[:,0])<bw*1.0)&(np.abs(P[:,1]-bc[1])<.13*esc)
        m=((jm|big)&~(np.maximum(lip,lip2)>.35)&~(cav&~big)).astype(float); 
        for _ in range(2): m=Adj@m*(np.maximum(lip,lip2)<.4)
        mix(cab*.8,smooth01(m)*.62)
        n=o.get('nbarba',6500); X0,n0,t,b,rr=raizes(m*(m>.3),n,2); st=o.get('sbarba',6); mu=X0[:,1]>bc[1]+.03
        dens=smooth01((-(X0[:,1]-eyeY)/esc-.35)/.6); L=np.where(mu&(np.abs(X0[:,0])<bw*1.3),.085,.12+.30*dens)*o['barba']*rr.uniform(.7,1.2,n)
        X=[X0-n0*.01]; d=n0.copy()
        for i in range(1,st):
            k=i/(st-1); dn=np.where((mu&(np.abs(X0[:,0])<bw*1.3))[:,None],np.c_[np.sign(X0[:,0])*.9,np.full(n,-.65),np.zeros(n)],np.c_[-X0[:,0]*.35,np.full(n,-1.),np.full(n,.12)])+n0*.22+rr.uniform(-.22,.22,(n,3))
            d=norm(d*.35+norm(dn)); X.append(X[-1]+d*(L/(st-1))[:,None])
        X=np.stack(X,1); pw=np.zeros((n,len(BON))); pw[:,BI['head']]=1
        fitas('barba',X,o.get('lbarba',.022),np.array(o['cabelo'])*1.05,rr,t,b,pw)
    # sobrancelhas
    kdv=cKDTree(P[:,:2][nr[:,2]>.1]); Pz=P[nr[:,2]>.1]; idz=np.where(nr[:,2]>.1)[0]
    XX=[];II=[];rr=np.random.RandomState(6)
    for s,c in((1,cL),(-1,cR)):
        n=o.get('sob',420); a=rr.rand(n); esp=.036*esc*(1-.65*a)*o.get('sobl',1); 
        x=c[0]+s*(-.15+.385*a)*esc; y=c[1]+(.185+.055*np.sin(np.clip(a*1.25,0,1)*np.pi*.62)-.055*smooth01((a-.65)/.35)+o.get('soby',0))*esc+rr.uniform(-1,1,n)*esp
        dirx=np.c_[s*(.35+.75*a),np.where(a<.75,.75-.9*a,-.45)+rr.uniform(-.15,.15,n)]; ln_=.055*esc*rr.uniform(.7,1.15,n)
        pts=[]
        for i in range(5):
            k=i/4; xy=np.c_[x,y]+dirx*(ln_*k)[:,None]; dd,ii=kdv.query(xy,k=3); wq=1/(dd+1e-3); wq/=wq.sum(1,keepdims=True); z=(Pz[ii,2]*wq).sum(1); nn_=norm((nr[idz[ii]]*wq[...,None]).sum(1)); pts.append(np.c_[xy,z]+nn_*(.012+.014*np.sin(k*np.pi*.6))[...,None] if False else np.c_[xy,z]+nn_*(.012+.014*np.sin(k*np.pi*.6)))
            if i==0: II.append((idz[ii],wq))
        XX.append(np.stack(pts,1))
    X=np.vstack(XX); t=np.vstack([a for a,_ in II]); b=np.vstack([a for _,a in II]); pw=np.zeros((len(X),len(BON))); pw[:,BI['head']]=1
    fitas('barba',X,.0085,np.array(o['cabelo'])*1.25,rr,t,b,pw,side=norm(np.cross(norm(np.gradient(X,axis=1)),np.array([0,0,1.]))))
    # cílios: fios nas bordas das cartelas de cílios do MakeHuman
    add('pele',P,T,w,col,MS)
    for g,sup in(('helper-l-eyelashes',1),('helper-r-eyelashes',1)):
        f=[x for x in LUP if (V0[x,0].mean()>0)==(g[7]=='l')]
        uu,f2=compact(f,N); q3=np.array(f2); add('cilio',V[uu],tris(q3),WM[uu],np.tile(np.array(o['cabelo'])*.25,(len(uu),1)),{k:m[uu] for k,m in MO.items()})
    lv=np.where(_l>.3)[0]; lc_=(V[lv].min(0)+V[lv].max(0))/2; nu,nv_=24,16
    a_,b_=np.meshgrid(np.linspace(0,2*np.pi,nu,endpoint=False),np.linspace(.05,np.pi-.05,nv_)); el=np.stack([np.sin(b_)*np.cos(a_)*.27,np.cos(b_)*.26,np.sin(b_)*np.sin(a_)*.40],-1).reshape(-1,3)*esc+lc_+np.array([0,-.02,-.60])*esc
    qe=[[i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j] for i in range(nv_-1) for j in range(nu)]
    te=tris(qe); n_=normals(el,te); te=te[:,::-1] if ((el-el.mean(0))*n_).sum()>0 else te
    wb=np.zeros((len(el),len(BON))); wb[:,BI['head']]=1; ld=lv[V[lv,1]<lc_[1]]; k_=smooth01((lc_[1]-el[:,1])/(.2*esc))[:,None]
    add('boca',el,te,wb,np.tile([.10,.018,.016],(len(el),1)),{k:k_*m[ld].mean(0)[None]*.9 for k,m in MO.items()})
    uu_t,vv_t=np.meshgrid(np.linspace(-1,1,97),np.linspace(0,1,7)); zl=V[lv,2].max(); ph=np.abs(((uu_t*4)%1)-.5)*2
    ty=lc_[1]+(.115-.155*vv_t-.012*ph**4*vv_t)*esc; tz=zl-(.095+.17*uu_t**2+.012*ph**6)*esc; TP=np.c_[(uu_t*.215*esc).ravel(),ty.ravel(),tz.ravel()]
    qt=[[i*97+j,(i+1)*97+j,(i+1)*97+j+1,i*97+j+1] for i in range(6) for j in range(96)]; wb=np.zeros((len(TP),len(BON))); wb[:,BI['head']]=1; lu=lv[V[lv,1]>lc_[1]]
    add('dente',TP,tris(qt),wb,np.array([.84,.80,.72])*(1-.45*(ph.ravel()**10))[:,None]*(1-.35*np.abs(uu_t.ravel())**3)[:,None],{k:np.tile(m[lu].mean(0)*(.35 if k!='abre' else 0),(len(TP),1)) for k,m in MO.items()})
    # ================= ROUPA
    tun=np.array(o['tunica'])
    cin=J('spine04')[1] if 'spine04' in BI else 1.6
    ysk=V[[a for f in G['helper-skirt'] for a in f],1].max()
    ft=[f for f in G['helper-tights'] if V[f,1].min()>ysk-.62*esc and np.abs(V[f,0]).max()<np.abs(J('wrist.L')[0])-.05*esc]
    neckb=J('neck01'); gola=o.get('gola',.62)*esc
    gc=neckb+np.array([0,-.05,.45])*esc; ft=[f for f in ft if np.linalg.norm((V[f].mean(0)-gc)*[1,.72,.70])>gola]
    uu,f2=compact(ft,N); MM,q2=cc2(f2,len(uu),LOD)
    Pq=MM@V[uu]; Tq=tris(q2); wq=MM@WM[uu]; nq=normals(Pq,Tq)
    sh,el,wr_=J('upperarm01.L'),J('lowerarm01.L'),J('wrist.L'); ax=norm((wr_-sh)[None])[0]; La=np.linalg.norm(wr_-sh)
    arm=wq[:,[i for b,i in BI.items() if b.startswith(('upperarm','lowerarm','wrist'))]].sum(1)
    sA=np.abs(Pq[:,0]); mir=np.c_[sA,Pq[:,1:]]; tt=np.clip(((mir-sh)@ax)/La,0,1.1)
    off=.10+arm*(.05+.26*tt**1.5)*o.get('manga',1); Pc=Pq+nq*off[:,None]
    ce_=sh+ax*(tt*La)[:,None]; ce_[:,0]*=np.sign(Pq[:,0]); rv=norm(Pc-ce_); ang=np.arctan2(rv[:,2],rv[:,1])
    Pc[:,1]-=arm*smooth01((tt-.25)/.75)*(.5-.5*rv[:,1])*.10*o.get('manga',1)*esc   # tecido caindo
    Pc+=rv*(arm*smooth01(tt*1.6)*(.030*np.sin(ang*6+tt*5)+.012*np.sin(tt*30+ang*2)*(1-tt)))[:,None]
    Aq=sp.csr_matrix((np.ones(len(Tq)*3),(Tq.ravel(),Tq[:,[1,2,0]].ravel())),shape=(len(Pc),)*2); Aq=((Aq+Aq.T)>0).astype(float); Aq=sp.diags(1/np.asarray(Aq.sum(1)).ravel())@Aq
    tor=(1-np.clip(arm*2,0,1))
    cnt=np.asarray(Aq.astype(bool).sum(1)).ravel(); ecount={}
    for f in q2:
        for a,b in zip(f,f[1:]+f[:1]): ecount[(min(a,b),max(a,b))]=ecount.get((min(a,b),max(a,b)),0)+1
    be=np.array([k_ for k_,v in ecount.items() if v==1]); BA=sp.csr_matrix((np.ones(2*len(be)),(be.ravel(),be[:,::-1].ravel())),shape=(len(Pc),)*2); dg=np.asarray(BA.sum(1)).ravel(); bor=dg>0; BA=sp.diags(1/np.maximum(dg,1))@BA
    for _ in range(45 if LOD else 160): Pc[bor]=(.5*Pc+.5*(BA@Pc))[bor]
    for _ in range(14 if LOD else 40): 
        Q=Aq@Pc; k=(np.where(bor,0,np.maximum(tor*.6,np.where((_<(5 if LOD else 14))|(np.linalg.norm(Pq-neckb,axis=1)<1.9*esc),.35,0))))[:,None]; Pc=Pc*(1-k)+Q*k
    Pc+=nq*(tor*.07)[:,None]
    yy=Pc[:,1]; angT=np.arctan2(Pc[:,0],Pc[:,2]); fk=tor*smooth01((sh[1]-yy)/1.8*1.2)
    Pc+=nq*(fk*(.030*np.sin(angT*16+np.sin(yy*2)*1.2)+.022*np.sin(angT*27+yy*1.5)))[:,None]
    add('roupa',Pc,Tq,wq,np.tile(tun,(len(Pc),1)),None,None,None)
    # referência do tronco p/ cabelo é feita antes (ver abaixo)
    uu,f2=compact(G['helper-skirt'],N); MM,q2=cc2(f2,len(uu),LOD)
    Ps=MM@V[uu]; Ts=tris(q2); ns=normals(Ps,Ts); ws=MM@WM[uu]
    ytop,ybot=Ps[:,1].max(),Ps[:,1].min(); k=(ytop-Ps[:,1])/(ytop-ybot); eixo=np.array([0,J('spine05')[2]])
    an=np.arctan2(Ps[:,0]-eixo[0],Ps[:,2]-eixo[1]); rd=norm(np.c_[Ps[:,0]-eixo[0],np.zeros(len(Ps)),Ps[:,2]-eixo[1]])
    # silhueta mais reta (túnica) e barra na altura do tornozelo
    r_=np.hypot(Ps[:,0],Ps[:,2]-eixo[1]); 
    larg=(1.0+.62*k)*esc*o.get('saia',1.0); alvo_r=np.maximum(r_*.0,larg*np.where(True,1/np.sqrt((np.sin(an)/1.12)**2+(np.cos(an)/.86)**2),1))
    corp=np.maximum(alvo_r,0); mis=smooth01(k*3.2); rf=r_*(1-mis)+corp*mis+.10
    dob=smooth01(k*2.0+.06); rf+=dob*(.055*np.sin(an*13+np.sin(k*5)*1.1)+.045*np.sin(an*21+1.3+k*3)+.03*np.sin(an*34+k*2))*(.55+.8*k)*esc
    barra=chao+o.get('barra',.55)*esc; Ps[:,1]=ytop-(ytop-barra)*k; Ps[:,0]=eixo[0]+rd[:,0]*rf; Ps[:,2]=eixo[1]+rd[:,2]*rf
    As=sp.csr_matrix((np.ones(len(Ts)*3),(Ts.ravel(),Ts[:,[1,2,0]].ravel())),shape=(len(Ps),)*2); As=((As+As.T)>0).astype(float); As=sp.diags(1/np.asarray(As.sum(1)).ravel())@As
    for _ in range(20 if LOD else 60): ws=As@ws
    ws=ws*(1-.5*o.get('presa',1)*(1-.45*k))[:,None]; ws[:,BI['spine05']]+=1-ws.sum(1)
    add('roupa',Ps,Ts,ws,np.tile(tun,(len(Ps),1)))
    # cinto
    yb=ytop-.18*esc; nC=72; th=np.linspace(0,2*np.pi,nC+1)[:-1]; near=np.abs(Pc[:,1]-yb)<.35; near&=tor>.9; aP=np.arctan2(Pc[near,0],Pc[near,2]-eixo[1]); rP=np.hypot(Pc[near,0],Pc[near,2]-eixo[1]); near2=np.abs(Ps[:,1]-yb)<.35; aP=np.r_[aP,np.arctan2(Ps[near2,0],Ps[near2,2]-eixo[1])]; rP=np.r_[rP,np.hypot(Ps[near2,0],Ps[near2,2]-eixo[1])]
    rb=np.array([rP[np.abs((aP-a+np.pi)%(2*np.pi)-np.pi)<.22].max() for a in th]); 
    for _ in range(4): rb=(np.roll(rb,1)+rb+np.roll(rb,-1))/3
    rings=[];nr_=9
    for j in range(nr_):
        s=j/(nr_-1); e=.045*np.sin(s*np.pi)**.5+.02+.012*np.sin(th*5+j*2); rings.append(np.c_[np.sin(th)*(rb+e),np.full(nC,yb+(.5-s)*.34*esc)+.02*np.sin(th*2),np.cos(th)*(rb+e)+eixo[1]])
    PB=np.vstack(rings); qb=[[j*nC+i,(j+1)*nC+i,(j+1)*nC+(i+1)%nC,j*nC+(i+1)%nC] for j in range(nr_-1) for i in range(nC)]
    _,ii=cKDTree(Pc).query(PB); add('faixa',PB,tris(qb),wq[ii],np.tile(o['faixa'],(len(PB),1)))
    if o.get('diagonal'): # manto sobre o ombro esquerdo até a cintura direita
        a0=sh*[1,1,1]+[-.80,0,0]; a1=np.array([-1.05,yb,0]); dv=norm((a1-a0)[None,:2])[0]; nv=np.array([-dv[1],dv[0]]); dist=(Pc[:,:2]-a0[:2])@nv
        nrc=normals(Pc,Tq); PP=Pc+nrc*(.075+.03*np.sin(dist*22)[:,None]*1.0+.0)
        keep=(np.abs(dist[Tq]).min(1)<.7)&(Pc[Tq,1].min(1)>yb-.1)&(np.abs(Pc[Tq,0]).max(1)<sh[0]+.35)
        add('manto',PP,Tq[keep],wq,np.tile(o['faixa'],(len(PP),1)),None,None,dist/.46)
    # ---------- grava
    buf=bytearray(); meta=dict(nome=nome,ossos=[dict(n=b,p=parente(b),x=((joints[i]-[0,chao,0])*S).round(5).tolist()) for i,b in enumerate(BON)],morfos=MK,partes=[],
        olhos=[((c-[0,chao,0])*S).tolist() for c in(cL,cR)],raio=float(np.ptp(eL[:,0])/2*S),esc=float(esc),altura=float((top-chao)*S),iris=o['iris'])
    def put(a):
        while len(buf)%4: buf.append(0)
        off=len(buf); buf.extend(a.tobytes()); return off
    for p in parts:
        us=np.unique(p['T']); m=np.zeros(len(p['P']),int); m[us]=np.arange(len(us))
        e=dict(tipo=p['tipo'],n=len(us),t=int(p['T'].size),P=put(((p['P'][us]-[0,chao,0])*S).astype('f4')),N=put(p['N'][us].astype('f4')),T=put(m[p['T']].astype('u4')),i=put(p['i'][us].astype('u2')),x=put(p['x'][us].astype('f4')),c=put(np.clip(p['c'][us],0,1).astype('f4')))
        if p['m'] is not None: e['m']=[put((p['m'][k][us]*S).astype('f4')) for k in MK]
        if p['e'] is not None: e['e']=put(p['e'][us].astype('f4'))
        meta['partes'].append(e)
    open(f"{SAI}gente_{nome}.bin","wb").write(buf); json.dump(meta,open(f"{SAI}gente_{nome}.json","w"))
    print(nome,len(buf)//1024,"KB","altura",round(meta['altura'],2),"tris",sum(p['t'] for p in meta['partes'])//3,{p['tipo']:p['n'] for p in meta['partes']})
