"""Check persistence of pressure-drop ordering on physically different capillaries."""
import argparse
import json
from pathlib import Path
import openpyxl
from data import checked, sha


def run(cache, out):
    path = checked(cache, "zilina")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        table = list(book.active.values)
    finally:
        book.close()
    readings = {row[0]:row for row in table[3:]}
    if sorted(readings) != list(range(0, 901, 30)):
        raise ValueError("Unexpected time axis")
    rows = []
    for start in range(1, 21, 4):
        if (table[1][start],table[1][start+2]) != ("100 mm","20 mm"):
            raise ValueError("Unexpected capillary labels")
        intervals = []
        for a,b in [(0,450),(450,900)]:
            drops = [round(readings[a][col]-readings[b][col],6) for col in (start+1,start+3)]
            intervals.append(dict(window_s=[a,b],drop_100mm_pa=drops[0],drop_20mm_pa=drops[1],
                                  stronger_20mm=drops[1]>drops[0]))
        rows.append(dict(gas=table[0][start], intervals=intervals,
                         both=all(item["stronger_20mm"] for item in intervals)))
    result = dict(sha256=sha(path), profiles=2*len(rows), gases=len(rows),
                  consistent=sum(r["both"] for r in rows), rows=rows)
    with out.open("x", encoding="utf-8") as f:
        json.dump(result,f,indent=2,ensure_ascii=False)
        f.write("\n")
    print(result["consistent"], "/", result["gases"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    args = p.parse_args()
    run(args.cache,args.out)
