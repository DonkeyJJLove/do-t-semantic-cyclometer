"""Cross-topology transfer. Inference receives signal arrays only."""
import argparse
import csv
import json
from pathlib import Path
import sys
import zipfile

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from threadpoolctl import threadpool_limits

from data import ROOT, checked, sha
sys.path.insert(0, str(ROOT / "cycle16"))
from observer14 import stats
from observer16c import Confirmation, design_late

CHANNELS = ("P1", "P2", "A1", "A2")
DEMAND = {"ND": 0, "0.18 LPS": 1, "0.47 LPS": 2, "Transient": 8}
SEED = 16122026


def measurements(cache):
    records = {}
    for key in ("pressure", "accel"):
        with zipfile.ZipFile(checked(cache, key)) as archive:
            for name in sorted(archive.namelist()):
                if not name.lower().endswith(".csv"):
                    continue
                layout, defect, demand, channel = Path(name).stem.split("_")
                with archive.open(name) as stream:
                    frame = pd.read_csv(stream, usecols=["Sample", "Value"])
                times, values = (frame[k].to_numpy(dtype=float) for k in ("Sample", "Value"))
                if not np.isfinite(times).all() or np.any(np.diff(times) < 0):
                    raise ValueError(f"Invalid timestamps: {name}")
                mask = (times >= 0) & (times < 24)
                bins = np.floor(times[mask] * 10).astype(int)
                counts = np.bincount(bins, minlength=240)
                if counts.shape != (240,) or not counts.all() or not np.isfinite(values[mask]).all():
                    raise ValueError(f"Incomplete measurement: {name}")
                rms = np.sqrt(np.bincount(bins, weights=values[mask] ** 2) / counts)
                entry = records.setdefault((layout, defect, demand), {})
                if channel in entry:
                    raise ValueError(f"Duplicate channel: {name}")
                entry[channel] = rms
    ids = sorted(records)
    if len(ids) != 40 or any(set(records[k]) != set(CHANNELS) for k in ids):
        raise ValueError("Unexpected experimental design")
    return ids, np.stack([[records[k][ch] for ch in CHANNELS] for k in ids])


def slots(samples):
    return dict(PS1=samples[:, 0], PS2=samples[:, 1], PS3=samples[:, 2],
                EPS1=samples[:, 3], FS1early=np.zeros_like(samples[:, 2]))


def vibration(samples):
    return np.column_stack([stats(samples[:, k]) for k in (2, 3)])


class Transfer:
    def fit(self, train, leak, groups):
        self.early = Confirmation().fit(slots(train[:, :, :120]), groups)
        self.late = Confirmation().fit(slots(train[:, :, 120:]), groups)
        keep = groups < 8
        self.leak = ExtraTreesClassifier(n_estimators=96, min_samples_leaf=2,
                                         max_features=.8, random_state=715, n_jobs=1)
        self.leak.fit(vibration(train[keep, :, :120]), leak[keep])
        return self

    def predict(self, early, later):
        x, y = design_late(slots(early))
        e = y - np.column_stack([reg.predict(a) for reg, a in zip(self.early.reg, x)]) - self.early.bias
        scaled = np.abs(e[:, :2]) / np.asarray(self.early.threshold[:2])
        candidate = np.argmax(scaled, axis=1)
        ix = np.arange(len(early))
        wanted = scaled[ix, candidate] > 1
        provisional = np.zeros((len(early), 7))
        provisional[:, 0] = self.leak.predict(vibration(early))
        provisional[:, 1] = wanted
        provisional[:, 2] = np.where(wanted, candidate + 1, 0)
        provisional[:, 6] = np.where(wanted, e[ix, candidate], 0)
        final = self.late.decide(provisional, lambda mask: slots(later(mask)))
        return provisional.astype(int)[:, :3], final.astype(int)[:, :3]


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def design(ids, rng):
    plans = []
    for layout in sorted({i[0] for i in ids}):
        for leak in (False, True):
            group = [i for i, key in enumerate(ids) if key[0] == layout and (key[1] != "NL") == leak]
            for j, i in enumerate(rng.permutation(group)):
                sensor = j % 3
                gain = rng.choice([-.10, -.05, .05, .10]) if sensor else 0
                plans.append(("primary", int(i), sensor, float(gain)))
    for i in range(len(ids)):
        plans.append(("paired", i, 0, 0.))
        for sensor in (1, 2):
            for gain in (-.10, -.05, .05, .10):
                plans.append(("paired", i, sensor, gain))
    rng.shuffle(plans)
    return plans


def counts(rows):
    nominal = [r for r in rows if r["sensor"] == 0]
    changed = [r for r in rows if r["sensor"]]
    leaking = [r for r in rows if r["leak"]]
    dry = [r for r in rows if not r["leak"]]
    fp = sum(r["alarm"] for r in nominal)
    both = {}
    for sensor in (1, 2):
        subset = [r for r in leaking if r["sensor"] == sensor]
        both[f"P{sensor}"] = [sum(r["source"] == sensor and r["pred_leak"] for r in subset), len(subset)]
    return dict(n=len(rows), pressure_fp=[fp, len(nominal)],
                early_fp=[sum(r["early_alarm"] for r in nominal),len(nominal)],
                detection=[sum(r["alarm"] for r in changed),len(changed)],
                attribution=[sum(r["source"] == r["sensor"] for r in changed),len(changed)],
                leak_tp=[sum(r["pred_leak"] for r in leaking),len(leaking)],
                leak_fp=[sum(r["pred_leak"] for r in dry),len(dry)],
                always_leak_correct=[len(leaking),len(rows)],
                exact=[sum(r["source"] == r["sensor"] and r["pred_leak"] == r["leak"] for r in rows),len(rows)],
                requested=sum(r["early_alarm"] for r in rows),
                unresolved=sum(r["source"] == 3 for r in rows), joint=both,
                pass_observed=bool(nominal and fp/len(nominal) <= .03 and all(n and a == n for a,n in both.values())))


def evaluate(cache, out):
    out.mkdir(parents=True, exist_ok=False)
    ids, raw = measurements(cache)
    folds = {}
    for target in ("BR", "LO"):
        idx = [i for i, k in enumerate(ids) if k[0] != target]
        groups = np.array([DEMAND[ids[i][2]] for i in idx])
        labels = np.array([ids[i][1] != "NL" for i in idx])
        folds[target] = Transfer().fit(raw[idx], labels, groups)
    freeze = {k: {"early": v.early.threshold, "late": v.late.threshold} for k,v in folds.items()}
    (out / "freeze.json").write_text(json.dumps(dict(seed=SEED, thresholds=freeze, code=sha(Path(__file__)),
        confirmation=sha(ROOT / "cycle16/observer16c.py"), protocol=sha(ROOT / "docs/protokol-zewnetrzny.md")),indent=2)+"\n")
    plan = design(ids, np.random.default_rng(SEED))
    predictions, truth = [], []
    for target, model in folds.items():
        subset = [(j, p) for j,p in enumerate(plan) if ids[p[1]][0] == target]
        def observe(rows, window):
            batch = np.stack([raw[p[1], :, window].copy() for j,p in rows])
            for i, (_, (_, _, sensor, gain)) in enumerate(rows):
                if sensor:
                    batch[i, sensor-1] *= 1 + gain
            return batch
        def later(mask):
            return observe([s for s, wanted in zip(subset, mask) if wanted], slice(120,240))
        early, final = model.predict(observe(subset, slice(120)), later)
        for (j, (panel, i, sensor, gain)), a, b in zip(subset, early, final):
            predictions.append(dict(id=j,pred_leak=int(b[0]),early_alarm=int(a[1]),early_source=int(a[2]),
                                    alarm=int(b[1]),source=int(b[2])))
            truth.append(dict(id=j,panel=panel,layout=target,record="_".join(ids[i]),
                              sensor=sensor,gain=gain,leak=int(ids[i][1] != "NL")))
    write_rows(out / "predictions.csv", sorted(predictions,key=lambda r:r["id"]))
    sealed = sha(out / "predictions.csv")
    write_rows(out / "key.csv", sorted(truth,key=lambda r:r["id"]))
    indexed = {r["id"]:r for r in truth}
    joined = [r | indexed[r["id"]] for r in predictions]
    scores = {}
    for p in ("primary","paired"):
        selected = [r for r in joined if r["panel"] == p]
        scores[p] = {k:counts([r for r in selected if k == "all" or k == r["layout"]]) for k in ("all","BR","LO")}
    (out / "scores.json").write_text(json.dumps(dict(physical_configurations=len(ids), sealed=sealed,
        key=sha(out / "key.csv"), scores=scores),indent=2)+"\n")
    print(json.dumps(scores["primary"]["all"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache",required=True,type=Path)
    parser.add_argument("--out",required=True,type=Path)
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        evaluate(args.cache, args.out)
