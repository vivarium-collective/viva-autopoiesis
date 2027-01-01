from .phase import S
from .particles import *
x=np.load(S/'replication/stores/n132d120s53.npz')['fields']
grid=(np.indices((128,128)).reshape(2,-1).T+.5)/4
for t,f in enumerate(x):
    d=cKDTree(f.reshape(-1,2),boxsize=32).query(grid)[0].reshape(128,128)
    lab,num=label(np.tile(d>.65,(3,3)),np.ones((3,3)))
    sizes=np.bincount(lab.ravel())
    sizes[np.unique(np.r_[0,lab[0],lab[-1],lab[:,0],lab[:,-1]])]=0
    j=sizes.argmax()
    if sizes[j]>=192:
        pts=np.argwhere(lab==j)
        print(t,sizes[j]/16,((pts.mean(0)+.5)/4)%32)
