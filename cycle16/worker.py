"""The predictor receives arrays only; each presentation is independent."""
import io
import struct
import sys
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from observer15 import CHANNELS


def packet(stream):
    head=stream.read(8)
    if not head:return None
    size=struct.unpack("!Q",head)[0]
    body=stream.read(size)
    if len(body)!=size:raise EOFError("Incomplete sensor packet")
    return body


def send(stream,body):
    stream.write(struct.pack("!Q",len(body)));stream.write(body);stream.flush()


def work():
    c=joblib.load("C15.joblib");trees=joblib.load("trees_ABC.joblib");m=joblib.load("C16.joblib")
    while (body:=packet(sys.stdin.buffer)) is not None:
        with np.load(io.BytesIO(body),allow_pickle=False) as arrays:
            if set(arrays.files)!=set(CHANNELS):raise ValueError("Unexpected data")
            raw=dict(arrays)
        result=io.BytesIO()
        np.save(result,m.predictions(raw,c,trees))
        send(sys.stdout.buffer,result.getvalue())


if __name__=="__main__":
    with threadpool_limits(1):
        work()
