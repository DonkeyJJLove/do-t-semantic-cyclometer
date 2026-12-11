"""Only provisional pressure alarms can request the second measurement window."""
import numpy as np
from observer14 import regression,stats
from observer15 import ONE,TWO,UNKNOWN


def design_late(raw):
    witnesses=[stats(raw[k]) for k in ("PS3","EPS1","FS1early")]
    levels=[];shapes=[]
    for k in ("PS1","PS2"):
        a=raw[k]
        rms=np.sqrt((a*a).mean(1))
        if not np.all(np.isfinite(rms)&(rms>0)):raise ValueError("Invalid late pressure window")
        levels.append(np.log(rms));shapes.append(stats(a/rms[:,None]))
    x=[np.column_stack([*witnesses,s]) for s in shapes]+[np.column_stack(shapes)]
    y=np.column_stack([*levels,levels[1]-levels[0]])
    return x,y


class Confirmation:
    def fit(self,raw,groups):
        x,y=design_late(raw)
        tr=groups<8
        self.reg=[];self.bias=[];self.threshold=[]
        for j in range(3):
            residual=np.empty(len(y))
            for g in np.unique(groups[tr]):
                keep=tr&(groups!=g);val=groups==g
                reg=regression("ridge",x[j][keep],y[keep,j])
                residual[val]=y[val,j]-reg.predict(x[j][val])
            reg=regression("ridge",x[j][tr],y[tr,j])
            residual[~tr]=y[~tr,j]-reg.predict(x[j][~tr])
            bias=float(np.median(residual[tr]))
            cut=max(np.log1p(.003),float(np.quantile(abs(residual[tr]-bias),.95,method="higher")),
                    float(np.quantile(abs(residual[~tr]-bias),.98,method="higher")))
            self.reg.append(reg);self.bias.append(bias);self.threshold.append(cut)
        return self

    def decide(self,early,later):
        out=early.copy()
        requested=early[:,1].astype(bool)
        if not requested.any():return out
        x,y=design_late(later(requested))
        e=y-np.column_stack([m.predict(a) for m,a in zip(self.reg,x)])-self.bias
        cuts=np.asarray(self.threshold)
        target=early[requested,2].astype(int)
        delta=early[requested,6]
        match=np.zeros(len(e),bool)
        for j,sign in ((0,-1),(1,1)):
            match|=(target==j+1)&(abs(e[:,j])>cuts[j])&(delta*e[:,j]>0)&(sign*delta*e[:,2]>0)
        contradiction=np.sum(abs(e)>cuts,axis=1)>=2
        alarm=match|contradiction
        out[requested,1]=alarm
        out[requested,2]=np.where(match,target,np.where(contradiction,UNKNOWN,0))
        out[requested,6]=np.where(match,delta,0.)
        return out
