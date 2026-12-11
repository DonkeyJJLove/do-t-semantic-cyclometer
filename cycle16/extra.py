from zipfile import ZipFile
import numpy as np
from measurements import read
from observer14 import DECIMALS
from observer15 import CHANNELS

ALL=(*CHANNELS,"PS3","FS1early")


def load(archive,groups):
    raw,ids,sev,g=read(archive,groups)
    wanted=set(ids.tolist())
    with ZipFile(archive) as z:
        for key,name,n in (("PS3","PS3.txt",1200),("FS1early","FS1.txt",120)):
            with z.open(name) as f:
                raw[key]=np.stack([np.asarray(line.split()[:n],float) for i,line in enumerate(f) if i in wanted])
    raw={k:raw[k] for k in ALL}
    return raw,ids,sev,g
