import io
import sys
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from observer15 import CHANNELS
from worker import packet,send


def send_array(arr):
    f=io.BytesIO();np.save(f,arr);send(sys.stdout.buffer,f.getvalue())


def load_windows(data,keys):
    with np.load(io.BytesIO(data),allow_pickle=False) as archive:
        if set(archive.files)!=set(keys):raise ValueError("Unexpected packet fields")
        return dict(archive)


def main():
    c15=joblib.load("C15.joblib");b=joblib.load("C16B.joblib");c=joblib.load("C16C.joblib")
    while (body:=packet(sys.stdin.buffer)) is not None:
        raw=load_windows(body,(*CHANNELS,"PS3","FS1early"))
        early=b.predict(raw,c15)
        requested=early[:,1].astype(bool)
        send_array(requested)
        def later(mask):
            assert np.array_equal(mask,requested)
            w=load_windows(packet(sys.stdin.buffer),("PS1","PS2","PS3","EPS1","FS1early"))
            if any(len(a)!=int(mask.sum()) for a in w.values()):raise ValueError("Invalid selected window count")
            return w
        final=c.decide(early,later)
        old=c15.predict(raw)
        old=np.column_stack((old[:,:5],old[:,5],old[:,7],np.zeros(len(old))))
        send_array(np.stack([final,early,old]))


if __name__=="__main__":
    with threadpool_limits(1):
        main()
