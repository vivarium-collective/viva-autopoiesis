from .polar import *
from scipy.integrate import quad
for a in np.linspace(0,np.pi,11):
    for i,w in enumerate(sectors(a).flatten()):
        exact=quad(lambda t:20/(2*np.pi*(np.cos(t-a)**2+400*np.sin(t-a)**2)),(i-.5)*np.pi/4,(i+.5)*np.pi/4)[0]
        assert abs(exact-w)<1e-10
x=initial(.30,11)['polar']
d=np.random.default_rng(1).normal(size=x.shape)
u,v=forces(x,4)
analytic=((u-v+np.log(8*x/(1-x.sum(0))))*d).sum(0).mean()
eps=1e-7
assert abs((energy(x+eps*d,4)-energy(x-eps*d,4))/(2*eps)-analytic)<1e-7
print('sector quadrature and variational derivative passed')
