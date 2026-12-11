"""Decode only released observations. Unreleased rows pass as opaque bytes."""
from itertools import product
from pathlib import Path
import hashlib
import zipfile

import numpy as np

EXPECTED = "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
URL = "https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip"
SENSORS = {"A": ("PS1", 100), "B": ("EPS1", 100), "C": ("VS1", 1), "D": ("FS1", 10)}
PARTS = ("train", "tune", "dev", "cert", "final")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def design():
    groups = list(product((73, 80, 90, 100), (90, 100, 115, 130)))
    order = np.random.default_rng(919).permutation(len(groups))
    lookup = {groups[k]: i for i, k in enumerate(order)}
    return lookup, {p: v.tolist() for p, v in zip(PARTS, np.split(np.arange(16), [8, 10, 12, 14]))}


def load_released(path):
    if sha(path) != EXPECTED:
        raise ValueError("UCI archive checksum mismatch")
    lookup, splits = design()
    indices, profile, gids = [], [], []
    raw = {}
    with zipfile.ZipFile(path) as archive:
        with archive.open("profile.txt") as f:
            for i, line in enumerate(f):
                cols = line.split()
                g = lookup[(int(cols[1]), int(cols[3]))]
                if g < 12:
                    indices.append(i)
                    profile.append(list(map(int, cols)))
                    gids.append(g)
        wanted = set(indices)
        for key, (sensor, hz) in SENSORS.items():
            rows = []
            with archive.open(sensor + ".txt") as f:
                for i, line in enumerate(f):
                    if i in wanted:
                        tokens = line.split()
                        start, end = (40, 50) if key == "D" else (0, 12)
                        rows.append(np.asarray(tokens[start * hz:end * hz], dtype=float))
            raw[key] = np.stack(rows)
    indices, gids, profile = map(np.asarray, (indices, gids, profile))
    # A previous completed cycle must exist in the same contiguous setting.
    last = np.r_[False, (np.diff(indices) == 1) & (np.diff(gids) == 0)]
    return raw, indices, gids, profile, last


def features(x):
    """Single sensor, same statistics for training, replay and live inference."""
    x = np.atleast_2d(x)
    blocks = np.array_split(x, 6, axis=1)
    return np.column_stack([*(b.mean(axis=1) for b in blocks), x.std(axis=1),
                            x.min(axis=1), x.max(axis=1), x[:, -1]-x[:, 0],
                            np.abs(np.diff(x, axis=1)).mean(axis=1)])


def context(previous, available):
    return np.column_stack((previous * available[:, None], available))


def make_views(raw, last):
    v = {k: features(x) for k, x in raw.items()}
    v["K"] = context(np.roll(v["A"], 1, axis=0), last)
    return v


def slice_views(views, mask):
    return {k: v[mask] for k, v in views.items()}
