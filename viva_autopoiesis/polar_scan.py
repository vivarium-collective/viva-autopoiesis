"""Exploratory stronger polarity at mean 0.30. Same seed, no control re-fit."""
from .polar import *
from .s2c import S
for h in [6,8,12]:
 x=initial(.30,11)['polar']
 frames=[]
 for i in range(61):
    if i:
        for _ in range(10): x=step(x,h)
    frames.append(x.sum(0))
    assert x.min()>=0 and frames[-1].max()<=1 and abs(frames[-1].mean()-.30)<1e-10
 print(h,max(map(holes,frames)),persistent(frames),flush=True)
 np.savez_compressed(S/f'h{h}.npz',fields=frames)
