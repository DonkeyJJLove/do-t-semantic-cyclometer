"""One-cycle pressure alarm and leakage diagnosis, without simulator inputs."""
import numpy as np
from data_io import features
from observer14 import regression
from observer15 import design,ONE,TWO,NONE,UNKNOWN
from observer import BASE_SCALE,logit,prob

MODES16=("C16","new_alarm_old_leak","new_alarm_raw_tree","C15")


def supports(e):
    # A gain moves the absolute and relative measurements in prescribed directions.
    absolute=e[:,:2]
    relative=np.column_stack((-e[:,2],e[:,2]))
    matched=absolute*relative>0
    confirmed=np.where(matched,np.minimum(abs(absolute),abs(relative)),0.)
    unexplained=np.maximum(np.abs(e[:,0]-e[:,1]+e[:,2]),np.abs(e).max(axis=1))
    return confirmed,unexplained


def envelope(values,groups,minimum):
    grouped=max(float(np.quantile(values[groups==g],.98,method="higher")) for g in np.unique(groups))
    pooled=float(np.quantile(values,.995,method="higher"))
    return max(1.15*max(grouped,pooled),np.log1p(minimum))


class Cyclometer16:
    def fit(self,raw,groups,cycle):
        # Exactly C15's already selected regressors, refit independently for each held-out TRAIN group.
        x,y,_=design(raw)
        tr=groups<8
        residual=np.empty_like(y)
        for j,spec in enumerate(cycle.training):
            for g in np.unique(groups[tr]):
                keep=tr&(groups!=g)
                held=groups==g
                m=regression(spec["chosen"],x[j][keep],y[keep,j])
                residual[held,j]=y[held,j]-m.predict(x[j][held])-cycle.bias[j]
            residual[~tr,j]=y[~tr,j]-cycle.reg[j].predict(x[j][~tr])-cycle.bias[j]
        confirmed,unexplained=supports(residual)
        self.confirmed=envelope(confirmed.max(1),groups,.005)
        self.review=envelope(unexplained,groups,.015)
        # Under each single-fault hypothesis, the other sensor and the residual of its signed edge should stay nominal.
        self.tolerance=[]
        for j,sign in ((0,-1),(1,1)):
            check=np.maximum(abs(residual[:,1-j]),abs(residual[:,2]-sign*residual[:,j]))
            self.tolerance.append(envelope(check,groups,.004))
        self.calibration_rows=[]
        for g in np.unique(groups):
            group=groups==g
            self.calibration_rows.append(dict(group=int(g),n=int(group.sum()),
                alarm=int(np.sum(((confirmed.max(1)>self.confirmed)|(unexplained>self.review))&group))))
        return self

    def attribute(self,e,cycle):
        confirm,generic=supports(e)
        chosen=confirm.argmax(1)
        ix=np.arange(len(e))
        signal=confirm[ix,chosen]
        alarm=(signal>self.confirmed)|(generic>self.review)
        answer=np.where(alarm,UNKNOWN,NONE)
        # Require one supported hypothesis and make sure its proposed amendment leaves a plausible physical residual.
        for j,sign in ((0,-1),(1,1)):
            check=np.maximum(abs(e[:,1-j]),abs(e[:,2]-sign*e[:,j]))
            ok=(chosen==j)&(signal>self.confirmed)&(confirm[:,1-j]<=self.confirmed)&(check<=self.tolerance[j])
            answer[ok]=j+1
        est=cycle.signals(e,"cycle")[3]
        delta=np.zeros(len(e))
        for j in (0,1):
            sel=answer==j+1
            delta[sel]=est[sel,j]
        return alarm,answer,delta,signal,generic

    def predictions(self,raw,cycle,trees):
        e,old_p=cycle.residuals(raw)
        original=cycle.decide(e,old_p,"cycle")
        alarm,source,delta,signal,generic=self.attribute(e,cycle)
        v={a:features(raw[k]) for a,k in zip("ABC",("PS1","EPS1","VS1"))}
        p_raw=prob(trees.base,trees.matrix(v,trees.spec.keys))
        p_main=p_raw.copy()
        changed=source==ONE
        if changed.any():
            sub={k:v[k][changed] for k in v}
            # Each of the 11 pressure features is homogeneous of degree one for a positive gain.
            sub["A"]=sub["A"]/np.exp(delta[changed])[:,None]
            p_main[changed]=prob(trees.base,trees.matrix(sub,trees.spec.keys))
        unresolved=source==UNKNOWN
        p_main[unresolved]=old_p[unresolved]
        def pack(p,apply):
            leak=(np.rint(BASE_SCALE*logit(p))+trees.spec.offset)>=0
            if apply:leak[unresolved]=old_p[unresolved]>.5
            return np.column_stack((leak,alarm,source,p,signal,generic,np.expm1(delta),
                                    np.where(changed,np.expm1(delta),0) if apply else np.zeros(len(e))))
        old_head=pack(old_p,False)
        old_head[:,0]=old_p>.5
        return np.stack((pack(p_main,True),old_head,pack(p_raw,False),np.column_stack(
            (original[:,:5],original[:,5],original[:,7],np.zeros(len(e))))))
