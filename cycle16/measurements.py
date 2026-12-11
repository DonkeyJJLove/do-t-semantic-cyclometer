from itertools import product
from pathlib import Path
import hashlib
import zipfile
import numpy as np

EXPECTED="24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
CHANNELS={"PS1":(0,1200),"EPS1":(0,1200),"VS1":(0,12),"PS2":(0,1200),"FS2":(0,120),"TS1":(0,12),"FS1":(400,500)}


def digest(path):
    with open(path,"rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def read(archive, groups):
    if digest(archive)!=EXPECTED or not set(groups)<=set(range(12)):
        raise ValueError("archive or release scope mismatch")
    pairs=list(product((73,80,90,100),(90,100,115,130)))
    m={pairs[j]:i for i,j in enumerate(np.random.default_rng(919).permutation(16))}
    indices,labels,gids=[],[],[]
    with zipfile.ZipFile(archive) as z:
        with z.open("profile.txt") as f:
            for i,line in enumerate(f):
                col=line.split()
                g=m[int(col[1]),int(col[3])]
                if g in groups:
                    indices.append(i); labels.append(int(col[2])); gids.append(g)
        wanted=set(indices)
        raw={}
        for k,(begin,end) in CHANNELS.items():
            with z.open(k+".txt") as f:
                rows=[np.asarray(line.split()[begin:end],dtype=np.float64) for i,line in enumerate(f) if i in wanted]
            raw[k]=np.stack(rows)
    return raw,np.asarray(indices),np.asarray(labels),np.asarray(gids)
