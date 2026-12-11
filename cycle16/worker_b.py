import io
import sys
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from observer15 import CHANNELS
from worker import packet,send


def main():
    c=joblib.load("C15.joblib");a=joblib.load("C16.joblib");trees=joblib.load("trees_ABC.joblib");b=joblib.load("C16B.joblib")
    while (body:=packet(sys.stdin.buffer)) is not None:
        with np.load(io.BytesIO(body),allow_pickle=False) as arrays:
            if set(arrays.files)!=set((*CHANNELS,"PS3","FS1early")):raise ValueError("Unexpected data")
            raw=dict(arrays)
        new=b.predict(raw,c)
        # C15's archival pump can produce exactly 0 or 1. Its binary sign remains defined.
        with np.errstate(divide="ignore"):
            before=a.predictions({k:raw[k] for k in CHANNELS},c,trees)
        f=io.BytesIO();np.save(f,np.stack([new,before[0],before[-1]]));send(sys.stdout.buffer,f.getvalue())


if __name__=="__main__":
    with threadpool_limits(1):
        main()
