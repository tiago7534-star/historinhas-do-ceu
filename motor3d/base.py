import numpy as np, json, os
D=os.path.expanduser("~/mh/makehuman/data/")
def load():
    V=[];VT=[];F=[];g=None
    for l in open(D+"3dobjs/base.obj"):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': VT.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f': F.append((g,[tuple(int(y)-1 for y in x.split('/')[:2]) for x in p[1:]]))
    return np.array(V),np.array(VT),F
def tgt(n):
    I=[];X=[]
    for l in open(D+"targets/"+n+".target"):
        if l[0]=='#' or not l.strip(): continue
        p=l.split(); I.append(int(p[0])); X.append([float(x) for x in p[1:4]])
    return np.array(I,int),np.array(X,float).reshape(-1,3)
