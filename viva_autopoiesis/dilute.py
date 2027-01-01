from .particles import *
from concurrent.futures import ThreadPoolExecutor
out=Path('workspace/investigations/autopoiesis/studies/s2d-particles/dilute')
def run(seed):
    x=np.frombuffer(subprocess.check_output([str(binary),'fork',str(seed)])).reshape(61,48,3,2)
    np.savez_compressed(out/f'fork{seed}.npz',fields=x)
    scores=np.array([score(a) for a in x[-6:]])
    print(seed,scores[:,2],scores[-1,1],flush=True)
if __name__=='__main__':
    out.mkdir(exist_ok=False)
    with tempfile.TemporaryDirectory() as d:
        binary=Path(d)/'fork'
        subprocess.run(['g++','-O3','-DCOUNT=48',str(Path(__file__).with_name('beads.cpp')),'-o',str(binary)],check=True)
        with ThreadPoolExecutor(4) as pool:list(pool.map(run,[11,23,37,41,53,67,71,83,97]))
