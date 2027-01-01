from .reference import *
from concurrent.futures import ThreadPoolExecutor
def trial(job):
    exe,kind,seed=job
    x=np.frombuffer(subprocess.check_output([exe,kind,str(seed),'1.6','.15','.16'])).reshape(121,64,3,2)
    np.savez_compressed(S/'calibration'/f'{kind}{seed}.npz',fields=x)
    print(kind,seed,[score(a,7)[2:] [0] for a in x[[0,-6,-5,-4,-3,-2,-1]]],flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp,ThreadPoolExecutor(6) as pool:
        exe=Path(tmp)/'ref'
        subprocess.run(['g++','-O3',str(Path(__file__).with_name('calibration.cpp')),'-o',str(exe)],check=True)
        list(pool.map(trial,[(exe,k,s) for k in ['open','ring','dispersed','off'] for s in (11,23,37)]))
