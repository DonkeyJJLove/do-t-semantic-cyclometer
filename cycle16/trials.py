"""Unchanged core assignment and sensor generator from cycle 15."""
import numpy as np
from observer14 import DECIMALS
from observer15 import CHANNELS
BANDS=((.01,.03),(.03,.07),(.07,.12))

def assign(groups,severity,rng):
    # PS1 and PS2 keep the same prior; a fresh permutation distributes the remainder.
    by={s:[] for s in ("none","PS1","PS2")}
    for g in np.unique(groups):
        for v in np.unique(severity):
            indices=rng.permutation(np.flatnonzero((groups==g)&(severity==v)))
            for key,subset in zip(rng.permutation(list(by)),np.array_split(indices,3)):
                by[key].extend(subset)
    rows=[]
    def add(panel,i,sensor="none",d1=0.,d2=0.,dw=0.,band=-1,op="gain"):
        rows.append((panel,int(i),sensor,float(d1),float(d2),float(dw),int(band),op))
    def single(panel,i,k,d,b=-1,op="gain"):
        add(panel,i,k,d if k=="PS1" else 0,d if k=="PS2" else 0,0,b,op)
    factors=[(sign,b) for sign in (-1,1) for b in range(3)]
    for i in by["none"]:add("primary",i)
    for k in ("PS1","PS2"):
        rng.shuffle(by[k])
        codes=np.resize(rng.permutation(6),len(by[k]))
        rng.shuffle(codes)
        for i,j in zip(by[k],codes):
            sign,b=factors[j]
            single("primary",i,k,sign*rng.uniform(*BANDS[b]),b)
    for i in range(len(groups)):
        add("paired",i)
        for sign,b in factors:
            d=sign*rng.uniform(*BANDS[b])
            for k in ("PS1","PS2"):single("paired",i,k,d,b)
        for sign in (-1,1):
            d=sign*.05
            for k in ("PS1","PS2"):
                single("fixed5",i,k,d)
                single("offset",i,k,d,op="offset")
            add("common",i,"both",d,d)
            add("opposite",i,"both",d,-d)
            add("witness",i,"EPS1",dw=d)
    return [rows[j] for j in rng.permutation(len(rows))]


def observed(raw,rows):
    ix=[r[1] for r in rows]
    windows={k:raw[k][ix].copy() for k in CHANNELS}
    for j,(_,_,_,d1,d2,dw,_,op) in enumerate(rows):
        for k,d in (("PS1",d1),("PS2",d2),("EPS1",dw)):
            if not d:continue
            if op=="gain":windows[k][j]*=1+d
            else:windows[k][j]+=d*windows[k][j].mean()
    return {k:np.round(a,DECIMALS[k]) for k,a in windows.items()}


