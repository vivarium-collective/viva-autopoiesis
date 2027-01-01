from .isolation import score,image
import numpy as np,yaml,json,subprocess,tempfile,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
S=Path('workspace/investigations/autopoiesis/studies/s2g-reference')
def run(job):
    b,exe=job
    key=b['name'];p=b['params']
    raw=Path('/tmp/'+key+'.bin').read_bytes() if exe is None else subprocess.check_output([exe,p['kind'],str(p['seed'])])
    x=np.frombuffer(raw).reshape(121,64,3,2)
    assert np.linalg.norm(image(np.diff(x,axis=2)),axis=-1).max()<1.5
    prev=[];rows=[]
    for frame in x:
        c,a,h,regions=score(frame,7)
        prev=[(m,1+max([k for old,k in prev if old&m] or [0])) for m in regions]
        strict=bool(score(frame)[3]) if regions else False
        rows.append([c,a,h,max([k for _,k in prev] or [0]),int(strict)])
    np.savez_compressed(S/'stores'/f'{key}.npz',fields=x)
    (S/'stores'/f'{key}.json').write_text(json.dumps(rows))
    print(key,rows[0],rows[-1],np.max(rows,axis=0),flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp,ProcessPoolExecutor(5) as pool:
        exe=Path(tmp)/'ref'
        subprocess.run(['g++','-O3',str(Path(__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
        list(pool.map(run,[(b,None if '--cache' in sys.argv else exe) for b in yaml.safe_load((S/'study.yaml').read_text())['baseline']]))
