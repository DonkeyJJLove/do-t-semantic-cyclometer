"""Audit the archived release or compare a new run to its published evidence."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def digest(path, decompressed=False):
    opener = gzip.open if decompressed and path.suffix == ".gz" else open
    with opener(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def csv_rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def uci_primary():
    root = ROOT / "cycle16/results_C"
    key = csv_rows(root/"key.csv.gz")
    ids = {x["presentation"]:x for x in key if x["panel"] == "primary"}
    results = [r for r in csv_rows(root/"predictions.csv.gz") if r["model"]=="C16C" and r["presentation"] in ids]
    require(len(ids)==len(results)==len({r["presentation"] for r in results})==419, "primary ID coverage")
    counts = dict(pressure_fp=0, nominal=0, detected=0, attributed=0, changed=0, jointly_correct=0,
                  joint_cases=0, exact=0, requests=0, leak_tp=0, leak_pos=0, leak_fp=0)
    for result in results:
        truth = ids[result["presentation"]]
        fault = truth["fault"]
        leak = int(truth["severity"]) > 0
        correct_source = result["source"] == fault
        pred_leak = bool(int(result["leak"]))
        alarm = bool(int(result["alarm"]))
        counts["nominal"] += fault == "none"
        counts["pressure_fp"] += fault == "none" and alarm
        counts["changed"] += fault != "none"
        counts["detected"] += fault != "none" and alarm
        counts["attributed"] += fault != "none" and correct_source
        counts["joint_cases"] += fault != "none" and leak
        counts["jointly_correct"] += fault != "none" and leak and correct_source and pred_leak
        counts["exact"] += correct_source and pred_leak == leak
        counts["requests"] += int(result["late_window_requested"])
        counts["leak_tp"] += leak and pred_leak
        counts["leak_pos"] += leak
        counts["leak_fp"] += (not leak) and pred_leak
    expected = [0,140,279,276,279,84,84,413,283,126,126,3]
    require(list(counts.values())==expected, f"UCI primary: {counts}")
    return counts


def audit_texas():
    root = ROOT / "evidence/texas"
    scored = json.loads((root / "scores.json").read_text())
    require(digest(root/"predictions.csv")==scored["sealed"] and digest(root/"key.csv")==scored["key"],"Texas seals")
    key = {int(r["id"]):r for r in csv_rows(root/"key.csv")}
    pred = {int(r["id"]):r for r in csv_rows(root/"predictions.csv")}
    require(key.keys()==pred.keys() and len(key)==400, "Texas ID coverage")
    for panel, groups in scored["scores"].items():
        for layout, counts in groups.items():
            subset = [i for i,k in key.items() if k["panel"]==panel and layout in ("all",k["layout"])]
            dry = [i for i in subset if key[i]["sensor"]=="0"]
            wet = [i for i in subset if key[i]["leak"]=="1"]
            changed = [i for i in subset if i not in dry]
            observed = dict(pressure_fp=[sum(int(pred[i]["alarm"]) for i in dry),len(dry)],
                            leak_tp=[sum(int(pred[i]["pred_leak"]) for i in wet),len(wet)],
                            attribution=[sum(pred[i]["source"]==key[i]["sensor"] for i in changed),len(changed)],
                            exact=[sum(pred[i]["source"]==key[i]["sensor"] and pred[i]["pred_leak"]==key[i]["leak"] for i in subset),len(subset)])
            for label, value in observed.items():
                require(counts[label]==value, f"Texas {panel} {layout} {label}")
            for n in ("1","2"):
                both = [i for i in wet if key[i]["sensor"]==n]
                correct = sum(pred[i]["source"]==n and pred[i]["pred_leak"]=="1" for i in both)
                require(counts["joint"]["P"+n]==[correct,len(both)], "joint")


def compare(directory, reference, names, decompress=False):
    for name in names:
        require(digest(directory/name,decompress)==digest(reference/name,decompress), f"mismatch: {name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--stage", choices=list("abc"), default="c")
    parser.add_argument("--texas", type=Path)
    parser.add_argument("--zilina", type=Path)
    args = parser.parse_args()
    manifest = json.loads((ROOT/"MANIFEST.json").read_text())
    for name, reference in manifest.items():
        require(digest(ROOT/name)==reference, name)
    audit_texas()
    print("UCI", uci_primary())
    if args.replay:
        suffix = {"a":"","b":"_B","c":"_C"}[args.stage]
        names = json.loads((ROOT/"cycle16/REPRODUKCJA.json").read_text())["identical_digests"][args.stage]
        for name, expected in names.items():
            require(digest(args.replay/name, True)==expected, f"historical digest: {name}")
        compare(args.replay, ROOT/("cycle16/results"+suffix), names, True)
    if args.texas:
        compare(args.texas, ROOT/"evidence/texas", ["predictions.csv","key.csv","scores.json","freeze.json"])
    if args.zilina:
        require(digest(args.zilina)==digest(ROOT/"evidence/zilina.json"), "Žilina replay")
    print("OK", len(manifest), "release files verified")


if __name__ == "__main__":
    main()
