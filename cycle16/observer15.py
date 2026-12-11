"""Blind, per-cycle attribution of a pressure discrepancy. No simulator inputs."""
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.covariance import LedoitWolf
from observer14 import DECIMALS,stats,regression

PRESSURE=("PS1","PS2")
CONTEXT=("EPS1","VS1","FS2","TS1")
CHANNELS=PRESSURE+CONTEXT
# Residual coordinates are log PS1, log PS2, log(PS2/PS1).
DIRECTIONS=np.array([[1.,0.,-1.],[0.,1.,1.],[1.,1.,0.]])
MODES=("cycle","without_edge","ratio","C14")
NONE,ONE,TWO,UNKNOWN,OTHER=range(5)


def design(raw):
    shapes,levels=[],[]
    for k in PRESSURE:
        x=np.round(np.atleast_2d(raw[k]),DECIMALS[k])
        rms=np.sqrt(np.mean(x*x,axis=1))
        if not np.all(np.isfinite(rms)&(rms>0)): raise ValueError("Invalid pressure window")
        shapes.append(stats(x/rms[:,None]))
        levels.append(np.log(rms))
    context=np.column_stack([stats(np.round(np.atleast_2d(raw[k]),DECIMALS[k])) for k in CONTEXT])
    pair=np.column_stack(shapes)
    features=[np.column_stack((context,shape)) for shape in shapes]+[pair]
    target=np.column_stack((levels[0],levels[1],levels[1]-levels[0]))
    return features,target,np.column_stack((pair,context))


def solve(source,precision,directions):
    """Generalized least-squares gain and lack of fit, for every hypothesized source."""
    w=directions@precision
    denom=np.einsum("ij,ij->i",w,directions)
    estimates=source@w.T/denom
    explained=estimates**2*denom
    total=np.einsum("ij,jk,ik->i",source,precision,source)
    return estimates,explained,np.sqrt(np.maximum(0,total[:,None]-explained)),np.sqrt(np.maximum(total,0))


class Cyclometer15:
    def fit(self,raw,leak,groups,tune):
        x,y,pump=design(raw)
        self.pump=ExtraTreesClassifier(n_estimators=96,min_samples_leaf=2,max_features=.8,random_state=715,n_jobs=1).fit(pump,leak)
        self.reg=[]
        self.training=[]
        residuals=[]
        unique=np.unique(groups)
        for j in range(3):
            fits=[]
            for kind in ("ridge","forest"):
                oof=np.empty(len(y))
                for g in unique:
                    sel=groups!=g
                    m=regression(kind,x[j][sel],y[sel,j])
                    oof[~sel]=m.predict(x[j][~sel])
                err=y[:,j]-oof
                loss=float(np.mean([np.mean(np.abs(err[groups==g])) for g in unique]))
                fits.append((loss,kind,err))
            loss,kind,err=min(fits,key=lambda a:a[0])
            self.reg.append(regression(kind,x[j],y[:,j]))
            self.training.append(dict(edge=j,chosen=kind,group_cv={k:v for v,k,_ in fits}))
            residuals.append(err)
        e=np.column_stack(residuals)
        self.bias=np.median(e,axis=0)
        e=e-self.bias
        # Robust marginal units and shrinkage guard against a singular covariance
        # caused by the algebraic dependence of the three pressure quantities.
        self.units=np.maximum(np.quantile(np.abs(e),.8,axis=0),1e-8)
        self.precisions={}
        for mode,idx in (("cycle",[0,1,2]),("without_edge",[0,1])):
            z=e[:,idx]/self.units[idx]
            self.precisions[mode]=LedoitWolf().fit(np.clip(z,-4,4)).precision_
        self.closure_scale=max(float(np.quantile(abs(e[:,0]-e[:,1]+e[:,2]),.8)),1e-8)
        self.thresholds={}
        e,p=self.residuals(tune)
        for mode in ("cycle","without_edge","ratio"):
            amp,closure,total=self.signals(e,mode)[:3]
            thresholds=[]
            for flag in (False,True):
                take=(p>.5)==flag
                if take.sum()<20: take=np.ones(len(p),bool)
                thresholds.append([float(np.quantile(v[take],q,method="higher"))
                                   for v,q in ((amp,.98),(closure,.99),(total,.99))])
            self.thresholds[mode]=np.array(thresholds)
        return self

    def residuals(self,raw):
        x,y,z=design(raw)
        e=y-np.column_stack([m.predict(a) for m,a in zip(self.reg,x)])-self.bias
        return e,self.pump.predict_proba(z)[:,1]

    def signals(self,e,mode):
        if mode=="ratio":
            amp=abs(e[:,2])/self.units[2]
            return amp,np.zeros(len(e)),amp,None,None,None
        idx=[0,1,2] if mode=="cycle" else [0,1]
        estimates,explained,lack,total=solve(e[:,idx]/self.units[idx],self.precisions[mode],
                                              DIRECTIONS[:,idx]/self.units[idx])
        closure=abs(e[:,0]-e[:,1]+e[:,2])/self.closure_scale if mode=="cycle" else np.zeros(len(e))
        return np.sqrt(explained.max(1)),closure,total,estimates,explained,lack

    def decide(self,e,p,mode):
        strength,closure,total,est,expl,lack=self.signals(e,mode)
        th=self.thresholds[mode][(p>.5).astype(int)]
        alarm=(strength>th[:,0]) | (closure>th[:,1])
        answer=np.where(alarm,UNKNOWN,NONE)
        margin=np.zeros(len(e))
        gain=np.zeros(len(e))
        if mode!="ratio":
            order=np.argsort(expl,axis=1)
            i=np.arange(len(e))
            best=order[:,-1]
            margin=expl[i,best]-expl[i,order[:,-2]]
            reliable=alarm & (best<2) & (margin>=4) & (lack[i,best]<=th[:,2]) & (closure<=th[:,1])
            answer[reliable]=best[reliable]+1
            gain[reliable]=np.expm1(est[i[reliable],best[reliable]])
        return np.column_stack((p>.5,alarm,answer,p,strength,closure,margin,gain))

    def predict(self,raw,mode="cycle"):
        return self.decide(*self.residuals(raw),mode)
