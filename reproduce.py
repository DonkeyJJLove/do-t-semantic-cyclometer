"""One-command reproduction from raw data. Each run gets a new directory."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(*arguments):
    subprocess.run([sys.executable, *map(str,arguments)], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scope", choices=("all","uci","external"), default="all")
    args = parser.parse_args()
    cache, out = args.cache.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    run("verify.py")
    if args.scope in ("uci","all"):
        run("external/data.py","--cache",cache,"uci")
        for stage,script,seed in [("a","run.py",17690121806082700858),
                                  ("b","run_b.py",14606469717466936602),
                                  ("c","run_c.py",6994014136104963020)]:
            dst = out / ("uci-"+stage)
            run("cycle16/"+script,"--archive",cache/"hydraulic.zip","--replay-seed",seed,"--out",dst)
            run("verify.py","--replay",dst,"--stage",stage)
    if args.scope in ("external","all"):
        run("external/data.py","--cache",cache,"pressure","accel","zilina")
        run("external/texas.py","--cache",cache,"--out",out/"texas")
        run("external/zilina.py","--cache",cache,"--out",out/"zilina.json")
        run("verify.py","--texas",out/"texas","--zilina",out/"zilina.json")


if __name__ == "__main__":
    main()
