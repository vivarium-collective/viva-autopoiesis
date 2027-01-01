"""Analytic detector fixtures, not experimental results."""
from .particles import *
a=np.arange(64)*2*np.pi/64
unit=np.stack([np.cos(a),np.sin(a)],axis=1)[:,None,:]
ring=16+np.concatenate([unit*np.array([6,7,8])[None,:,None],unit*np.array([11,10,9])[None,:,None]])
assert score(ring)[2]==16
assert score(ring[:,::-1])[2]==0
assert score(ring.reshape(2,64,3,2)[:,8:].reshape(-1,3,2))[2]==0
