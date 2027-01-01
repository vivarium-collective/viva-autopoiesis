from .particles import *
from concurrent.futures import ProcessPoolExecutor
import yaml,json
S=Path('workspace/investigations/autopoiesis/studies/s2e-phase')
def initial(n,d,seed):
    return dict(kind='fork',n=n,contact=d/100,seed=seed)
def run(job):
    b,exe=job
    p=initial(**b['params'])
    key=b['name']
    raw=subprocess.check_output([exe,'fork',str(p['seed']),str(p['contact'])])
    x=np.frombuffer(raw).reshape(61,p['n'],3,2)
    np.savez_compressed(S/'stores'/f'{key}.npz',fields=x)
    rows=np.array([score(f) for f in x])
    (S/'stores'/f'{key}.json').write_text(json.dumps(rows.tolist()))
    print(key,rows[-6:,2].min(),rows[:,2].max(),flush=True)
if __name__=='__main__':
    assert 'claim:s2e-phase' in Path('workspace/reports/s2e-before.txt').read_text()
    with tempfile.TemporaryDirectory() as temp,ProcessPoolExecutor(7) as pool:
        jobs=[]
        for b in yaml.safe_load((S/'study.yaml').read_text())['baseline']:
            n=b['params']['n']
            exe=Path(temp)/str(n)
            if not exe.exists():
                subprocess.run(['g++','-O3',f'-DCOUNT={n}',str(Path(__file__).with_name('beads.cpp')),'-o',str(exe)],check=True)
            if not (S/'stores'/(b['name']+'.json')).exists():jobs.append((b,exe))
        list(pool.map(run,jobs))
