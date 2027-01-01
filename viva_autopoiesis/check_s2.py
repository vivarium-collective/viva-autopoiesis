"""Regression tests for periodic topology and stored paired runs."""
import numpy as np
import yaml
from .assembly import pockets, tracer, energy, spectrum
from .s2 import S,SPEC

u=np.ones((64,64))
u[10:16,:]=-1
assert not pockets(u).any()
u[:]=1
u[10:16,:6]=-1
assert pockets(np.roll(u,-3,1)).sum()==36
for run in yaml.safe_load(SPEC.read_text())['runs']:
    x=np.load(S/'stores'/(run['name']+'.npz'))['fields']
    assert np.array_equal(x[0,0],x[0,1])
    k=spectrum(x.shape[-1])
    metrics={'drift':abs(x.mean((2,3))-.16).max(),'rise':0.,'area_gain':0.,'retention_gain':0.}
    for j,a in enumerate([-2,1]):
        y=x[:,j]
        assert not pockets(y[0]).any()
        mask=np.logical_and.reduce([pockets(v) for v in y[-11:]])
        metrics['area_gain']+=(-1)**j*mask.mean()
        metrics['retention_gain']+=(-1)**j*tracer(y[-1],mask)
        metrics['rise']=max(metrics['rise'],np.diff([energy(v,k,a) for v in y]).max())
    for key,val in metrics.items():
        o=run['computed_outcomes'][key]
        assert o['result']=='PASS' and np.isclose(o['measured_value'],val,rtol=1e-5,atol=1e-16)
    print(run['name'],metrics)
