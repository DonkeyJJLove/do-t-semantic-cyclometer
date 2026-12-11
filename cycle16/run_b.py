import argparse
import csv
import gzip
import io
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile

import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from measurements import EXPECTED,digest,read
from observer15 import CHANNELS
from observer16b import Witness16B
from extra import load,ALL
from observer14 import DECIMALS
MODES16=("C16B","C16A","C15")
from trials import assign,observed as original_windows
from worker import packet,send

HERE=Path(__file__).parent.resolve()
ANCHOR=8157795899702778975
HASHES={"C15":"4c734d6465fc37b0473faacfac233985c4592e3ff3770e1386dc9d0876f7d442",
        "trees_ABC":"5e412b4eea174a9f65899ff6642dccf36cd0759b8f644dd3614db79a6a8883f6"}
MODULES=("observer16b.py","worker_b.py","observer.py","data_io.py","observer14.py","observer15.py","observer16.py","worker.py")


def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")


def freeze(archive,out):
    for k,h in HASHES.items():assert digest(HERE/"models"/(k+".joblib"))==h
    raw,_,severity,g=load(archive,range(10))
    c=joblib.load(HERE/"models/C15.joblib")
    training={k:np.round(v,DECIMALS.get(k,3)) for k,v in raw.items()}
    model=Witness16B().fit(training,g,severity>0,c)
    joblib.dump(model,out/"C16B.joblib",compress=3)
    files=(*MODULES,"extra.py","measurements.py","trials.py","run_b.py","score.py","PROTOKOL_B.md")
    save(out/"freeze.json",dict(code={f:digest(HERE/f) for f in files},archive=EXPECTED,baseline=HASHES,
        candidate=digest(out/"C16B.joblib"),candidate_A=digest(HERE/"results/C16.joblib"),
        primary="C16B",blind_assignment_generated=False,roles={"train":int((g<8).sum()),"tune":int((g>=8).sum())},
        calibrated_group_quantiles=model.calibration,threshold=float(model.threshold)))


def observed(raw,rows):
    data=original_windows(raw,rows)
    idx=[r[1] for r in rows]
    for k in ("PS3","FS1early"):
        v=raw[k][idx].copy()
        for i,r in enumerate(rows):
            if r[0]=="aux_"+k:
                v[i]*=1+r[3]
        data[k]=np.round(v,3)
    # The value in column delta_PS1 is a transport field for the auxiliary stress.
    # Restore the actual PS1 samples when changing only PS3 or early flow.
    for i,r in enumerate(rows):
        if r[0].startswith("aux_"):
            data["PS1"][i]=np.round(raw["PS1"][r[1]],DECIMALS["PS1"])
    return data


def request(proc,raw):
    f=io.BytesIO(); np.savez(f,**raw); send(proc.stdin,f.getvalue())
    return np.load(io.BytesIO(packet(proc.stdout)),allow_pickle=False)


def test(archive,out,seed):
    locked=json.loads((out/"freeze.json").read_text())
    for f,h in locked["code"].items():assert digest(HERE/f)==h
    for k,h in HASHES.items():assert digest(HERE/"models"/(k+".joblib"))==h
    assert digest(out/"C16B.joblib")==locked["candidate"] and digest(HERE/"results/C16.joblib")==locked["candidate_A"]
    raw,ids,sev,g=load(archive,(10,11))
    rng=np.random.default_rng(seed)
    plan=assign(g,sev,rng)
    historical=assign(g,sev,np.random.default_rng(ANCHOR))
    plan.extend([("historical",*r[1:]) for r in historical if r[0]=="primary"])
    seed_A=json.loads((HERE/"results/receipt.json").read_text())["seed"]
    repeat=assign(g,sev,np.random.default_rng(seed_A))
    plan.extend([("repeat_A",*r[1:]) for r in repeat if r[0]=="primary"])
    for i in range(len(ids)):
        for k in ("PS3","FS1early"):
            for sign in (-1,1):
                plan.append(("aux_"+k,i,k,.05*sign,0.,0.,-1,"gain"))
        for b,(lo,hi) in enumerate(((.001,.005),(.005,.01))):
            for sign in (-1,1):
                d=sign*rng.uniform(lo,hi)
                for k in ("PS1","PS2"):
                    plan.append(("subpercent",i,k,d if k=="PS1" else 0.,d if k=="PS2" else 0.,0.,b,"gain"))
    plan=[plan[j] for j in rng.permutation(len(plan))]
    for panel in ("primary","historical"):
        assert sorted(r[1] for r in plan if r[0]==panel)==list(range(len(ids)))
    predictions=out/"predictions.csv.gz"
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        for f in MODULES:shutil.copyfile(HERE/f,folder/f)
        for k in HASHES:shutil.copyfile(HERE/"models"/(k+".joblib"),folder/(k+".joblib"))
        shutil.copyfile(HERE/"results/C16.joblib",folder/"C16.joblib")
        shutil.copyfile(out/"C16B.joblib",folder/"C16B.joblib")
        env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
        with subprocess.Popen([sys.executable,"-E","-s","worker_b.py"],cwd=folder,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            try:
                audit={}
                with gzip.open(predictions,"wt",newline="") as f:
                    writer=csv.writer(f)
                    writer.writerow(["presentation","model","leak","alarm","source","p_leak","signal","diagnostic","estimated_gain","applied_PS1_gain"])
                    for start in range(0,len(plan),96):
                        block=plan[start:start+96]
                        result=request(proc,observed(raw,block))
                        for j,row in enumerate(block):
                            if row[0]=="primary":audit[start+j]=result[:,j,:].copy()
                            for n,name in enumerate(MODES16):
                                a=result[n,j]
                                writer.writerow([start+j,name,int(a[0]),int(a[1]),("none","PS1","PS2","?","other")[int(a[2])],*a[3:]])
                ix=rng.permutation(list(audit));worst=0.
                for start in range(0,len(ix),67):
                    sel=ix[start:start+67]
                    fresh=request(proc,observed(raw,[plan[j] for j in sel]))
                    expected=np.stack([audit[j] for j in sel],axis=1)
                    assert np.array_equal(fresh[:,:,:3],expected[:,:,:3])
                    worst=max(worst,float(np.max(abs(fresh-expected))))
                assert worst<1e-7
            finally:
                proc.stdin.close()
                if proc.wait()!=0:raise RuntimeError("Observer failed")
    sealed=digest(predictions)
    with gzip.open(out/"key.csv.gz","wt",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["presentation","panel","source_row","group","severity","fault","delta_PS1","delta_PS2","delta_EPS1","band","operation","delta_aux"])
        for j,(panel,i,s,d1,d2,dw,b,op) in enumerate(plan):
            writer.writerow([j,panel,ids[i],g[i],sev[i],s,0. if panel.startswith("aux_") else d1,d2,dw,b,op,d1 if panel.startswith("aux_") else 0.])
    save(out/"receipt.json",dict(seed=int(seed),historical_seed=ANCHOR,sealed_predictions=sealed,key=digest(out/"key.csv.gz"),
             unique_cycles=len(ids),presentations=len(plan),blind_inputs=list(ALL),repeat_A_seed=seed_A,order_max_difference=worst,
             certification_opened=False,final_opened=False))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--archive",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--replay-seed",type=int)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    with threadpool_limits(1):
        freeze(args.archive,args.out)
        test(args.archive,args.out,secrets.randbits(64) if args.replay_seed is None else args.replay_seed)
    import score
    score.MODES16=MODES16
    score.main(args.out)
