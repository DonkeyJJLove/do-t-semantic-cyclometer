"""Audit timing and paired controls from sealed ledgers. No model selection."""
import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import numpy as np
from measurements import digest

ROOT=Path(__file__).parent


def read(path):
    with gzip.open(path,"rt",newline="") as f:return list(csv.DictReader(f))


def ledger(root,model,panel):
    k={r["presentation"]:r for r in read(root/"key.csv.gz")}
    out={}
    for d in read(root/"predictions.csv.gz"):
        t=k[d["presentation"]]
        if d["model"]==model and t["panel"]==panel:
            out[t["source_row"]]=(t["fault"],t["delta_PS1"],t["delta_PS2"],t["severity"],d["source"],d["leak"],d["alarm"])
    return out


def main():
    c=ROOT/"results_C"; a=ROOT/"results";b=ROOT/"results_B"
    receipt=json.loads((c/"receipt.json").read_text())
    assert digest(c/"predictions.csv.gz")==receipt["sealed_predictions"]
    key={r["presentation"]:r for r in read(c/"key.csv.gz")}
    preds=read(c/"predictions.csv.gz")
    time={}
    for panel in dict.fromkeys(r["panel"] for r in key.values()):
        rows=[r for r in preds if key[r["presentation"]]["panel"]==panel and r["model"]=="C16C"]
        counter=Counter((key[r["presentation"]]["fault"],int(r["late_window_requested"])) for r in rows)
        time[panel]=dict(n=len(rows),requests=sum(int(r["late_window_requested"]) for r in rows),
               mean_s=np.mean([int(r["pressure_decision_seconds"]) for r in rows]),
               by_source={f"{fault}/{req}":n for (fault,req),n in counter.items()})
    assert ledger(a,"C15","primary")==ledger(b,"C15","repeat_A")==ledger(c,"C15","repeat_A")
    assert ledger(b,"C16B","primary")==ledger(c,"C16B","repeat_B")
    files=[a,b,c]
    for folder in files:
        for r in read(folder/"predictions.csv.gz"):
            assert np.isfinite([float(r[k]) for k in ("p_leak","signal","diagnostic","estimated_gain","applied_PS1_gain")]).all()
    (c/"timing_and_audit.json").write_text(json.dumps(dict(timing=time,all_logged_fields_finite=True,
        historical_pairing_verified=True),indent=2)+"\n")
    print(time["primary"])


if __name__=="__main__":
    main()
