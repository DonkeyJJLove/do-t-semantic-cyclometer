"""One-cycle entry for the two-window variant. An early request is not a final alarm."""
import argparse
import json
from pathlib import Path
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from extra import ALL
from late import LATE
from observer14 import DECIMALS

ROOT=Path(__file__).parent
EARLY_SIZE=dict(PS1=1200,PS2=1200,PS3=1200,EPS1=1200,FS1early=120,FS2=120,VS1=12,TS1=12)


def decode(path,sizes):
    d=json.loads(path.read_text())
    if set(d)!=set(sizes):raise ValueError(f"Expected fields {list(sizes)}")
    a={k:np.asarray(v,float) for k,v in d.items()}
    for k,v in a.items():
        if v.shape!=(sizes[k],) or not np.isfinite(v).all():raise ValueError(k)
    return {k:np.round(v[None,:],DECIMALS.get(k,3)) for k,v in a.items()}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--early",required=True,type=Path)
    parser.add_argument("--late",type=Path)
    a=parser.parse_args()
    base=joblib.load(ROOT/"models/C15.joblib");b=joblib.load(ROOT/"results_B/C16B.joblib")
    c=joblib.load(ROOT/"results_C/C16C.joblib")
    early=b.predict(decode(a.early,EARLY_SIZE),base)
    check=bool(early[0,1])
    output=dict(leak_at_12s=bool(early[0,0]),requires_second_window=check)
    if check and a.late is None:
        output.update(pressure_status="pending_at_12s")
    else:
        final=c.decide(early,lambda mask:decode(a.late,{k:v[1] for k,v in LATE.items()}))[0]
        output.update(pressure_status=("normal","PS1","PS2","unresolved","other")[int(final[2])],
                      final_alarm=bool(final[1]),pressure_decision_seconds=24 if check else 12)
    print(json.dumps(output,indent=2))


if __name__=="__main__":
    with threadpool_limits(1):
        main()
