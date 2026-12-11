"""Third pressure and early flow as witnesses. Pump classification excludes PS1/PS2."""
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from observer14 import regression,stats
from observer15 import design,CONTEXT,ONE,TWO,NONE,UNKNOWN
from observer16 import supports


def features_b(raw):
    witnesses=[stats(np.round(raw[k],3)) for k in ("PS3","FS1early")]
    levels=[];features=[]
    for k in ("PS1","PS2"):
        a=np.round(raw[k],2)
        rms=np.sqrt(np.mean(a*a,axis=1))
        if not np.all(np.isfinite(rms)&(rms>0)):raise ValueError("Invalid pressure")
        levels.append(np.log(rms))
        features.append(np.column_stack([*witnesses,stats(a/rms[:,None])]))
    pump=np.column_stack([*witnesses,*(stats(raw[k]) for k in CONTEXT)])
    return features,np.column_stack(levels),pump


def estimates(e,extra):
    relative=np.column_stack((-e[:,2],e[:,2]))
    v=np.stack((e[:,:2],extra,relative),axis=2)
    return np.median(v,axis=2),np.abs(v).max(axis=(1,2)),relative


class Witness16B:
    def fit(self,raw,groups,leak,cycle):
        x,y,pump=features_b(raw)
        x0,y0,_=design(raw)
        held=groups<8
        self.pump=ExtraTreesClassifier(n_estimators=96,min_samples_leaf=2,max_features=.8,n_jobs=1,random_state=716).fit(pump[held],leak[held])
        self.reg=[];self.bias=[]
        r=np.zeros_like(y);e=np.zeros_like(y0)
        for j in range(3):
            for g in np.unique(groups[held]):
                fit=held&(groups!=g);val=groups==g
                base=regression(cycle.training[j]["chosen"],x0[j][fit],y0[fit,j])
                e[val,j]=y0[val,j]-base.predict(x0[j][val])-cycle.bias[j]
                if j<2:
                    extra=regression("ridge",x[j][fit],y[fit,j])
                    r[val,j]=y[val,j]-extra.predict(x[j][val])
            e[~held,j]=y0[~held,j]-cycle.reg[j].predict(x0[j][~held])-cycle.bias[j]
            if j<2:
                reg=regression("ridge",x[j][held],y[held,j])
                bias=float(np.median(r[held,j]))
                self.bias.append(bias);self.reg.append(reg)
                r[~held,j]=y[~held,j]-reg.predict(x[j][~held]);r[:,j]-=bias
        med,_,_=estimates(e,r)
        signal=np.abs(med).max(1)
        self.calibration={}
        for g in np.unique(groups):
            self.calibration[int(g)]=float(np.quantile(signal[groups==g],.99,method="higher"))
        train_q=float(np.quantile(signal[held],.99,method="higher"))
        self.threshold=max(np.log1p(.005),1.10*max([train_q]+[self.calibration[int(g)] for g in groups[~held]]))
        return self

    def predict(self,raw,cycle):
        x,level,pump=features_b(raw)
        e,_=cycle.residuals(raw)
        extra=level-np.column_stack([m.predict(a) for m,a in zip(self.reg,x)])-self.bias
        med,generic,relative=estimates(e,extra)
        ix=np.arange(len(e));j=np.abs(med).argmax(1)
        gain=med[ix,j];signal=np.abs(gain)
        alarm=(signal>self.threshold)|(generic>max(np.log1p(.015),2*self.threshold))
        answer=np.where(alarm,UNKNOWN,NONE)
        definite=(signal>self.threshold)&(signal>=1.8*abs(med[ix,1-j]))&(relative[ix,j]*gain>0)&(abs(relative[ix,j])>=self.threshold/2)
        answer[definite]=j[definite]+1
        p=self.pump.predict_proba(pump)[:,1]
        return np.column_stack((p>.5,alarm,answer,p,signal,generic,np.where(definite,np.expm1(gain),0),np.zeros(len(p))))
