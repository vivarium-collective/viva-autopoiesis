"""Post hoc: is orientation delaying closure? Continue the exact coupled field to t=144."""
from .vesicles import *
from .s2b import S
import json
out=S/'followup'
out.mkdir(exist_ok=True)
for seed in [11,23,37]:
    a=np.load(S/'stores'/f'arc{seed}.npz')['fields']
    m,t=a[-1,[0,2]].copy()
    frames=[]
    for i in range(120):
        for _ in range(20):
            dm,dt,_=rhs(m,t,1)
            m+=.04*dm
            t+=.04*dt
            assert m.min()>0 and m.max()<1
        frames.append(np.stack([m,t]))
    np.savez_compressed(out/f'arc{seed}.npz',fields=frames)
    x=np.array(frames)[:,0]
    print(seed,next((round(48+.8*(i+1),1) for i,v in enumerate(x) if lumen(v) is not None),None),persistent(x),flush=True)
