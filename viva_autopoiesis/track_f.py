from .isolation import *
x=np.load(S/'stores/ext120s53.npz')['fields']
grid=(np.indices((128,128)).reshape(2,-1).T+.5)/4
prev=None
for t in range(60,601):
 d=cKDTree(x[t].reshape(-1,2),boxsize=32).query(grid)[0].reshape(128,128)
 lab,_=label(np.tile(d>.65,(3,3)),np.ones((3,3)))
 edge=set(np.unique(np.r_[0,lab[0],lab[-1],lab[:,0],lab[:,-1]]))
 masks=[lab[128:256,128:256]==i for i in set(np.unique(lab[128:256,128:256]))-edge]
 # Join copies by the center location of their toroidal lift.
 regions={}
 for i in set(np.unique(lab[128:256,128:256]))-edge:
    pts=np.argwhere(lab==i)%128
    if len(pts)>=192:regions[frozenset(map(tuple,pts))]=len(pts)
 if not regions:print('Lost',t);break
 r=max(regions,key=lambda z:len(z&prev) if prev else len(z))
 if prev and len(prev&r)/len(prev|r)<.4:print('Lost',t);break
 print(t,len(r)/16)
 prev=r
