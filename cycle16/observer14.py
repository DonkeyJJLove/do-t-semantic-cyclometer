"""Sensor-only inference; every row is evaluated independently."""
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

PRIMARY=("PS1","EPS1","VS1")
WITNESSES={"ABC12":(),"W12":("PS2","FS2","TS1"),"W50":("PS2","FS2","TS1","FS1")}
# Common output resolution for control and perturbed presentations (physical units).
DECIMALS={"PS1":2,"EPS1":1,"VS1":3,"PS2":2,"FS2":3,"TS1":3,"FS1":3}


def stats(x):
    means=np.column_stack([b.mean(axis=1) for b in np.array_split(x,12,axis=1)])
    return np.column_stack((means,x.std(1),x.min(1),x.max(1),np.abs(np.diff(x,axis=1)).mean(1)))


def design(raw,mode):
    levels,parts=[],[]
    for k in PRIMARY+WITNESSES[mode]:
        x=np.round(np.atleast_2d(raw[k]),DECIMALS[k])
        if not np.isfinite(x).all():
            raise ValueError("Non-finite measurement")
        if k in PRIMARY:
            level=np.sqrt(np.mean(x*x,axis=1))
            if np.any(level<=0): raise ValueError("Positive RMS required")
            levels.append(np.log(level))
            x=x/level[:,None]
        parts.append(stats(x))
    return np.column_stack(parts),np.column_stack(levels)


def regression(kind,x,y):
    if kind=="ridge":
        est=make_pipeline(StandardScaler(),Ridge(alpha=15.))
    else:
        est=ExtraTreesRegressor(n_estimators=56,min_samples_leaf=3,max_features=1.,random_state=714,n_jobs=1)
    return est.fit(x,y)


class Observer14:
    def __init__(self,mode):
        self.mode=mode

    def fit(self,raw,y,groups,tune):
        x,level=design(raw,self.mode)
        self.pump=ExtraTreesClassifier(n_estimators=80,min_samples_leaf=2,max_features=.8,random_state=714,n_jobs=1).fit(x,y)
        folds=np.unique(groups)
        loc,scale=level.mean(0),np.maximum(level.std(0),1e-9)
        self.loc,self.scale=loc,scale
        standardized=(level-loc)/scale
        family=("ridge","forest")
        oof=np.empty((2,len(x),3))
        self.reg=[]
        for j,k in enumerate(family):
            for g in folds:
                keep=groups!=g
                fold_loc=level[keep].mean(0)
                fold_scale=np.maximum(level[keep].std(0),1e-9)
                reg=regression(k,x[keep],(level[keep]-fold_loc)/fold_scale)
                oof[j,~keep]=fold_loc+fold_scale*reg.predict(x[~keep])
            self.reg.append(regression(k,x,standardized))
        errors=np.abs(oof-level)
        group_error=np.mean([errors[:,groups==g].mean(1) for g in folds],axis=0)
        self.choice=group_error.argmin(0)
        self.cv_loss=group_error
        pred=np.column_stack([oof[self.choice[k],:,k] for k in range(3)])
        residual=level-pred
        self.bias=np.median(residual,axis=0)
        self.spread=np.maximum(np.quantile(np.abs(residual-self.bias),.8,axis=0),1e-8)
        x,level=design(tune,self.mode)
        leak=self.pump.predict(x).astype(bool)
        scores=np.abs(self.residual(x,level)/self.spread).max(1)
        self.threshold=[]
        for v in (False,True):
            subset=scores[leak==v]
            if len(subset)<20: subset=scores
            self.threshold.append(float(np.quantile(subset,.975,method="higher")))
        return self

    def residual(self,x,level):
        out=[reg.predict(x) for reg in self.reg]
        p=np.column_stack([out[self.choice[j]][:,j] for j in range(3)])
        return level-(self.loc+self.scale*p+self.bias)

    def predict(self,raw):
        x,level=design(raw,self.mode)
        p=self.pump.predict_proba(x)[:,1]
        leak=p>.5  # sklearn classifier uses first class on an exact tie
        residual=self.residual(x,level)
        scores=np.abs(residual/self.spread)
        sensor=scores.argmax(1)
        i=np.arange(len(x))
        score=scores[i,sensor]
        alarm=score>np.asarray(self.threshold)[leak.astype(int)]
        estimate=np.expm1(residual)
        return np.column_stack((leak,alarm,np.where(alarm,sensor,-1),p,score,estimate))
