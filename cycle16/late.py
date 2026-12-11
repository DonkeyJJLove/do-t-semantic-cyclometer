from zipfile import ZipFile
import numpy as np

LATE={"PS1":("PS1",1200,2),"PS2":("PS2",1200,2),"PS3":("PS3",1200,3),"EPS1":("EPS1",1200,1),"FS1early":("FS1",120,3)}


def load_late(archive,ids):
    # ids originate from the checked TRAIN/TUNE or DEVELOPMENT reader.
    wanted=set(ids.tolist())
    data={}
    with ZipFile(archive) as z:
        for k,(name,size,_) in LATE.items():
            with z.open(name+".txt") as f:
                data[k]=np.stack([np.asarray(row.split()[size:2*size],float) for i,row in enumerate(f) if i in wanted])
    return data


def present(raw,rows):
    idx=[r[1] for r in rows]
    windows={k:v[idx].copy() for k,v in raw.items()}
    for j,(panel,_,_,d1,d2,dw,_,op) in enumerate(rows):
        if panel=="first_only":continue
        if panel.startswith("aux_"):
            windows[panel.removeprefix("aux_")][j]*=1+d1
            continue
        for k,delta in (("PS1",d1),("PS2",d2),("EPS1",dw)):
            if delta:
                if op=="gain": windows[k][j]*=1+delta
                else: windows[k][j]+=delta*windows[k][j].mean()
    return {k:np.round(a,LATE[k][2]) for k,a in windows.items()}
