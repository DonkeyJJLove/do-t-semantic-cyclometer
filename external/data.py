"""Fetch versioned public records and verify bytes before processing."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = json.loads((ROOT / "external/inputs.json").read_text())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checked(cache, key):
    spec = SOURCES[key]
    target = cache / spec["file"]
    if sha(target) != spec["sha256"]:
        raise ValueError(f"{target}: SHA-256 differs from the publication")
    return target


def fetch(cache, key):
    spec = SOURCES[key]
    target = cache / spec["file"]
    if target.exists():
        return checked(cache, key)
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=cache, delete=False) as tmp:
        stage = Path(tmp.name)
    try:
        if "url" in spec:
            subprocess.run(["curl", "--fail", "--location", "--retry", "3",
                            "--output", str(stage), spec["url"]], check=True)
        else:
            with zipfile.ZipFile(fetch(cache, spec["parent"])) as archive:
                matches = [n for n in archive.namelist() if Path(n).name == spec["member"]]
                if len(matches) != 1:
                    raise ValueError(matches)
                with archive.open(matches[0]) as src, stage.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
        if sha(stage) != spec["sha256"]:
            raise ValueError(f"Unexpected bytes: {key}")
        stage.replace(target)
    finally:
        stage.unlink(missing_ok=True)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("sources", choices=list(SOURCES), nargs="+")
    args = parser.parse_args()
    for name in args.sources:
        print(name, fetch(args.cache, name))
