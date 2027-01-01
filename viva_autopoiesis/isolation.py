"""Process-bigraph adapter for the batch solver and independent geometry audit."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import label,find_objects
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from process_bigraph import Process, Composite
from pathlib import Path

def image(x): return x-32*np.rint(x/32)

def score(frame,limit=5):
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
    candidates=[]; best=area=0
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
        if hits>=12:
            candidates.append(pts)
    isolated=[]
    for pts in candidates:
        cloud=cKDTree((pts+.5)/4,boxsize=32)
        distances=cloud.query(frame[:,0])[0]
        ids=connected_components(graph,directed=False)[1]
        near=np.unique(ids[distances<1.4])
        if len(near)!=1: continue
        member=ids==near[0]
        if distances[member].max()>limit: continue
        from .audit_f import winding
        if winding(frame[member]):continue
        # Count bounded cavities of the surrounding aggregate alone.
        gap=cKDTree(frame[member].reshape(-1,2),boxsize=32).query(grid)[0].reshape(128,128)
        ll,_=label(np.tile(gap>.65,(3,3)),np.ones((3,3)))
        edge=set(np.unique(np.r_[ll[0],ll[-1],ll[:,0],ll[:,-1],0]))
        masks={frozenset(map(tuple,np.argwhere(ll==j)%128)) for j in set(np.unique(ll[128:256,128:256]))-edge if (ll==j).sum()>=192}
        if len(masks)==1:isolated.append(set(map(tuple,pts)))
    return cluster,area,best,isolated

import yaml,json,subprocess,tempfile
from concurrent.futures import ProcessPoolExecutor
S=Path('workspace/investigations/autopoiesis/studies/s2f-isolation')
def run(job):
    b,exe=job
    key=b['name'];p=b['params'];n=600 if 'd' in p else 60
    cmd=[exe,'fork',str(p['seed']),str(p.get('d',120)/100),*[str(p.get(k,0)) for k in ['flex','strong','bend']],str(n*500)]
    raw=Path('/tmp/'+key+'.raw')
    if exe=='cache':
        data=raw.read_bytes()
    else:data=subprocess.check_output(cmd)
    x=np.frombuffer(data).reshape(n+1,132,3,2)
    if 'd' in p:
        file=next((S.parent/'s2e-phase').rglob(f"n132d{p['d']}s{p['seed']}.npz"))
        assert np.array_equal(x[:61],np.load(file)['fields'])
    rows=[];prev=[]
    for f in x:
        c,a,h,masks=score(f)
        prev=[(m,1+max([k for old,k in prev if old&m] or [0])) for m in masks]
        rows.append([c,a,h,max([k for _,k in prev] or [0])])
    np.savez_compressed(S/'stores'/f'{key}.npz',fields=x)
    (S/'stores'/f'{key}.json').write_text(json.dumps(rows))
    print(key,np.max(rows,axis=0),flush=True)
if __name__=='__main__':
    import sys
    with tempfile.TemporaryDirectory() as folder:
        exe=Path(folder)/'flex'
        subprocess.run(['g++','-O3','-DCOUNT=132',str(Path(__file__).with_name('flexible.cpp')),'-o',str(exe)],check=True)
        jobs=[]
        for b in yaml.safe_load((S/'study.yaml').read_text())['baseline']:
            k=b['name']
            if (S/'stores'/f'{k}.json').exists():continue
            if '--cache' in sys.argv:
                if not Path('/tmp/'+k+'.raw').exists() or Path('/tmp/'+k+'.raw').stat().st_size!=(601 if k.startswith('ext') else 61)*6336:continue
                jobs.append((b,'cache'))
            else:jobs.append((b,exe))
        with ProcessPoolExecutor(5) as pool:list(pool.map(run,jobs))
