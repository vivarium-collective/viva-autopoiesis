"""Post hoc B=0.2 vs 0.8 with identical director alignment, scalar initial fields and solver."""
from .vesicles import *
from .s2b import S
for seed in [11,23,37]:
    a=np.load(S/'stores'/f'arc{seed}.npz')['fields']
    m,t=a[0,[0,2]].copy()
    frames=[]
    F=[]
    for i in range(61):
        if i:
            for _ in range(20):
                dm,dt,_=rhs(m,t,1,anisotropy=.2)
                m+=.04*dm
                t+=.04*dt
                assert m.min()>0 and m.max()<1
        F.append(rhs(m,t,1,True,.2)[2])
        frames.append(np.stack([m,a[i,0],t]))
    x=np.array(frames)[:,0]
    assert np.diff(F).max()<1e-8 and abs(x.mean((1,2))-x[0].mean()).max()<1e-10
    np.savez_compressed(S/'followup'/f'weak{seed}.npz',fields=frames)
    print(seed,next((round(.8*i,1) for i,v in enumerate(x) if lumen(v) is not None),None),[persistent(x,k) for k in [.4,.5,.6]],(lumen(x[-1]) or [None])[1:],flush=True)
