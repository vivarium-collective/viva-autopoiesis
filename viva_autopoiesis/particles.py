"""Process-bigraph adapter for the batch solver and independent geometry audit."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import label,find_objects
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from process_bigraph import Process, Composite
from pathlib import Path

def image(x): return x-32*np.rint(x/32)

def score(frame):
    n=frame.shape[1]
    beads=frame.reshape(-1,2)
    tails=frame[:,1:].reshape(-1,2)
    pairs=cKDTree(tails,boxsize=32).query_pairs(1.6,output_type='ndarray')//(n-1)
    graph=csr_matrix((np.ones(len(pairs)),tuple(pairs.T)),shape=(len(frame),len(frame)))
    cluster=np.bincount(connected_components(graph,directed=False)[1]).max()/len(frame)
    grid=(np.indices((128,128)).reshape(2,-1).T+.5)/4
    dist=cKDTree(beads,boxsize=32).query(grid)[0].reshape(128,128)
    lab,num=label(np.tile(dist>.65,(3,3)),np.ones((3,3)))
    boundary=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1],0]))
    objects=find_objects(lab)
    best=area=0
    ext=set(np.unique(lab[128:256,128:256]))&boundary-{0}
    for i in set(np.unique(lab[128:256,128:256]))-boundary:
        sl=objects[i-1]
        pts=np.argwhere(lab[sl]==i)+[s.start for s in sl]
        area=max(area,len(pts)/16)
        if len(pts)<192 or len(ext)!=1:continue
        pts%=128
        origin=(pts[dist[tuple(pts.T)].argmax()]+.5)/4
        delta=image(beads-origin)
        hits=0
        for angle in np.arange(16)*np.pi/8:
            c,s=np.cos(angle),np.sin(angle)
            r=delta@[c,s]
            idx=np.flatnonzero((r>0)&(r<16)&(abs(delta@[-s,c])<.75))
            idx=idx[np.argsort(r[idx])]
            breaks=np.flatnonzero(np.diff(r[idx])>1.6)
            if len(breaks):idx=idx[:breaks[0]+1]
            if len(idx)>=4 and idx[0]%n==idx[-1]%n==0 and np.count_nonzero(idx%n)>=2:hits+=1
        best=max(best,hits)
    return cluster,area,best

import subprocess,tempfile
from functools import lru_cache

@lru_cache
def solver():
    folder=tempfile.TemporaryDirectory()
    binary=Path(folder.name)/'beads'
    subprocess.run(['g++','-O3','-std=c++17',str(Path(__file__).with_name('beads.cpp')),'-o',str(binary)],check=True)
    return folder,binary

def initial(kind,seed,steps=60):
    n=2 if kind=='short' else 3
    return {'frames':np.zeros((61,144,n,2)),'batch':dict(_type='process',address='local:Beads',
            config={'kind':kind,'seed':seed,'n':n},inputs={},outputs={'frames':['frames']})}

class Beads(Process):
    config_schema={'kind':'string','seed':'integer','n':'integer'}
    def inputs(self):return {}
    def outputs(self):return {'frames':f"array[(61|144|{self.config['n']}|2),float]"}
    def update(self,state,interval):
        raw=subprocess.check_output([solver()[1],self.config['kind'],str(self.config['seed'])])
        return {'frames':np.frombuffer(raw).reshape(61,144,self.config['n'],2)}

def trajectory(p,core):
    sim=Composite({'state':initial(**p)},core=core)
    sim.run(1)
    a=sim.state['frames']
    assert a.std()>0
    lengths=np.linalg.norm(image(a[:,:,1:]-a[:,:,:1]),axis=-1)
    err=abs(lengths-lengths[0]).max()
    results=np.array([score(f) for f in a])
    shell=int(np.all(results[-6:,2]>=12))
    for i,(f,(cluster,area,hits)) in enumerate(zip(a,results)):
        yield f,dict(global_time=float(i),cluster=cluster,area=area,hits=hits,shell=shell,bond_error=err)
