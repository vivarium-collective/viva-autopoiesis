from viva_autopoiesis.polar import *
from viva_autopoiesis.s2c import S
for f in sorted((S/'stores').glob('*.npz')):
 x=np.load(f)['fields']
 print(f.stem,np.round(x[-1,:2].std((1,2)),3),[max(map(holes,z)) for z in x[:,:2].transpose(1,0,2,3)],np.round(np.hypot(*x[-1,2:]).mean()/x[-1,0].mean(),3))
 for j in (0,1):
    largest=0
    for v in x[:,j]:
        lab,n=label(np.tile(v<.5,(3,3)),np.ones((3,3)))
        sizes=np.bincount(lab.ravel())
        sizes[np.unique(np.r_[0,lab[0],lab[-1],lab[:,0],lab[:,-1]])]=0
        largest=max(largest,sizes.max())
    print('largest bounded solvent area',j,largest)
