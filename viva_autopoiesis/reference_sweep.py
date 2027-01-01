"""Post hoc stability calibration. Screen endpoint morphology first."""
from .reference import *
from concurrent.futures import ThreadPoolExecutor
def trial(job):
    exe,kind,w,t=job
    x=np.frombuffer(subprocess.check_output([exe,kind,'11',str(w),str(t)])).reshape(121,64,3,2)
    np.savez_compressed(S/'calibration'/f'{kind}-{w}-{t}.npz',fields=x)
    print(kind,w,t,[score(a,7)[2] for a in x[-6:]],flush=True)
if __name__=='__main__':
    (S/'calibration').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp,ThreadPoolExecutor(6) as pool:
        exe=Path(tmp)/'ref'
        subprocess.run(['g++','-O3',str(Path(__file__).with_name('calibration.cpp')),'-o',str(exe)],check=True)
        list(pool.map(trial,[(exe,k,w,t) for k in ['ring','open'] for w in [1.6,2.4] for t in [.15,.35,.55]]))
