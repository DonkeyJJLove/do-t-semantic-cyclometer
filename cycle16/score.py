"""Joins already sealed predictions with the scoring key."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
from scipy.stats import beta

from measurements import digest
from observer16 import MODES16


def read(path):
    with gzip.open(path,"rt",newline="") as f:return list(csv.DictReader(f))


def write(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)


def frac(a,b):
    return a/b if b else None


def summary(rows):
    n=len(rows)
    fp=sum(r["alarm"] and r["fault"]=="none" for r in rows)
    negatives=sum(r["fault"]=="none" for r in rows)
    positives=n-negatives
    fn=sum(not r["alarm"] and r["fault"]!="none" for r in rows)
    leakpos=sum(r["truth_leak"] for r in rows)
    lfp=sum(r["pred_leak"] and not r["truth_leak"] for r in rows)
    lfn=sum(not r["pred_leak"] and r["truth_leak"] for r in rows)
    right=sum(r["source"]==r["fault"] for r in rows)
    both=sum(r["source"]==r["fault"] and r["pred_leak"]==r["truth_leak"] for r in rows)
    mistaken=sum(r["fault"] in ("PS1","PS2") and r["source"] in ("PS1","PS2") and r["source"]!=r["fault"] for r in rows)
    upper=float(beta.ppf(.95,fp+1,negatives-fp)) if negatives>fp else (1. if negatives else None)
    return dict(n=n,unique=len({r["row"] for r in rows}),healthy_gauge=negatives,pressure_fp=fp,pressure_fpr=frac(fp,negatives),
        upper_95_iid=upper,changed_gauge=positives,pressure_fn=fn,pressure_fnr=frac(fn,positives),
        leak_positive=leakpos,leak_fp=lfp,leak_fpr=frac(lfp,n-leakpos),leak_fn=lfn,leak_fnr=frac(lfn,leakpos),
        right_source=right,joint=both,exact=frac(both,n),wrong_side=mistaken,undecided=sum(r["source"]=="?" for r in rows))


def main(out):
    receipt=json.loads((out/"receipt.json").read_text())
    assert digest(out/"predictions.csv.gz")==receipt["sealed_predictions"] and digest(out/"key.csv.gz")==receipt["key"]
    key={r["presentation"]:r for r in read(out/"key.csv.gz")}
    collected={m:[] for m in MODES16}
    for r in read(out/"predictions.csv.gz"):
        k=key[r["presentation"]]
        collected[r["model"]].append(dict(row=int(k["source_row"]),group=k["group"],truth_leak=int(k["severity"])>0,
            pred_leak=bool(int(r["leak"])),source=r["source"],alarm=bool(int(r["alarm"])),severity=int(k["severity"]),
            panel=k["panel"],fault=k["fault"],band=int(k["band"]),delta=float(k["delta_PS1"] if k["fault"]=="PS1" else k["delta_PS2"])))
    scores={};strata=[];panels=[];local=[];confusion=[]
    for mode,rows in collected.items():
        by_panel={p:[r for r in rows if r["panel"]==p] for p in set(r["panel"] for r in rows)}
        current={}
        for panel in sorted(by_panel):
            items=by_panel[panel]
            panels.append(dict(model=mode,panel=panel,**summary(items)))
            for fault in sorted(set(r["fault"] for r in items)):
                selected=[r for r in items if r["fault"]==fault]
                cm=Counter(r["source"] for r in selected)
                confusion.append(dict(model=mode,panel=panel,fault=fault,**{k:cm[k] for k in ("none","PS1","PS2","?","other")}))
                for leak in (False,True):
                    subset=[r for r in selected if r["truth_leak"]==leak]
                    if not subset:continue
                    strata.append(dict(model=mode,panel=panel,fault=fault,leak=int(leak),band="all",**summary(subset)))
                    if panel in ("paired","subpercent") and fault in ("PS1","PS2"):
                        for b in sorted(set(r["band"] for r in subset)):
                            part=[r for r in subset if r["band"]==b]
                            strata.append(dict(model=mode,panel=panel,fault=fault,leak=int(leak),band=str(b),**summary(part)))
        for panel in ("primary","historical"):
            items=by_panel[panel]
            details={str((fault,leak)):summary([r for r in items if r["fault"]==fault and r["truth_leak"]==leak])
                     for fault in ("none","PS1","PS2") for leak in (False,True)}
            a=summary(items)
            vals=[x["exact"] for x in details.values()]
            current[panel]=dict(overall=a,six_states=details,min_six=min(vals),
              single_and_leak=summary([r for r in items if r["truth_leak"] and r["fault"]!="none"]),
              single=summary([r for r in items if r["fault"]!="none"]),
              fpr_goal=a["pressure_fpr"]<=.03,all_point_goals=(a["pressure_fpr"]<=.03 and a["pressure_fnr"]<=.1
                          and a["leak_fpr"]<=.03 and a["leak_fnr"]<=.10 and min(vals)>=.9))
            for g in ("10","11"):
                local.append(dict(model=mode,panel=panel,group=g,**summary([r for r in items if r["group"]==g])))
        current["all_unchanged"]=summary([r for r in by_panel["paired"] if r["fault"]=="none"])
        scores[mode]=current
    write(out/"strata.csv",strata);write(out/"panels.csv",panels);write(out/"groups.csv",local);write(out/"confusion.csv",confusion)
    (out/"scores.json").write_text(json.dumps(scores,indent=2,allow_nan=False)+"\n")
    for mode in MODES16:
        for panel in ("primary","historical"):
            m=scores[mode][panel];a=m["overall"];t=m["single_and_leak"]
            print(mode,panel,"FPR",a["pressure_fp"],a["healthy_gauge"], "FN",a["pressure_fn"],a["changed_gauge"],
                "source and joint with leak",t["right_source"],t["joint"],t["n"],"leak errors",a["leak_fp"],a["leak_fn"],
                "min6",m["min_six"],"gate",m["all_point_goals"])


if __name__=="__main__":
    import sys
    main(Path(sys.argv[1]))
