"""Reduced units: RT, site volume, lattice spacing and reference concentration = 1."""
import numpy as np
from process_bigraph import Process, Composite, allocate_core

def forward(c, axis):
    return np.roll(c,-1,axis)-c

def thermo(c, chi, g):
    if not np.all(np.isfinite(c)) or c.min() <= 0:
        raise ValueError('Nonpositive or invalid state: reduce dt')
    F = (c*(np.log(c)-1)).sum()+chi*(c[0]*c[1]).sum()
    mu = np.log(c)+chi*c[::-1]
    for axis in (1,2):
        grad = forward(c,axis)
        F += .5*g*(grad**2).sum()
        mu -= g*(grad-np.roll(grad,1,axis))
    return F,mu

def rates(c,p):
    F,mu = thermo(c,p['chi'],p['g'])
    v = p['k']*(np.exp(mu[0])-np.exp(mu[1]))
    dc = np.stack([-v,v])
    sigma = (v*(mu[0]-mu[1])).sum()
    for axis in (1,2):
        grad = forward(mu,axis)
        dl = forward(np.log(c),axis)
        mean = np.divide(forward(c,axis),dl,out=c.copy(),where=dl!=0)
        flux = -p['D']*mean*grad
        dc += np.roll(flux,1,axis)-flux
        sigma -= (flux*grad).sum()
    return dc,F,sigma

class MolecularDomain(Process):
    config_schema = {key:'float' for key in ['D','k','chi','g','dt']}
    config_schema['n']='integer'
    def inputs(self):
        n=self.config['n']
        return {'fields':f'array[(2|{n}|{n}),float]'}
    outputs=inputs
    def update(self,state,interval):
        return {'fields':interval*self.config['dt']*rates(state['fields'],self.config)[0]}

def initial(case, n, steps, **p):
    x=np.arange(n)*2*np.pi/n
    w=.32*np.outer(np.sin(2*x),np.cos(x)) if case!='uniform' else np.zeros((n,n))
    wires={'fields':['fields']}
    return {'fields':np.stack([.5+w,.5-w]),
            'domain':{'_type':'process','address':'local:MolecularDomain',
                      'config':dict(n=n,**{k:float(v) for k,v in p.items()}),
                      'inputs':wires,'outputs':wires}}

def trajectory(p,core):
    state=initial(**p)
    start=state['fields'].copy()
    sim=Composite({'state':state},core=core)
    n=p['n']
    factor=1-4*p['dt']*p['D']*sum(np.sin(i*np.pi/n)**2 for i in (1,2))
    base=thermo(np.full_like(start,.5),p['chi'],p['g'])[0]
    prev=first=thermo(start,p['chi'],p['g'])[0]
    for t in range(p['steps']+1):
        if t:
            sim.run(1)
        c=sim.state['fields'].copy()
        dc,F,sigma=rates(c,p)
        mass=abs(c.sum()/start.sum()-1)
        expected=.5+(start-.5)*factor**t if p['case']=='ideal' else start
        err=mass if p['case']=='reactive' else abs(c-expected).max()
        ratio=(F-base)/(first-base) if t==p['steps'] and p['case'] in ('ideal','reactive') else 0.
        yield c,dict(global_time=t*p['dt'],mass_error=mass,energy_rise=max(0.,F-prev),
                     minimum=c.min(),dissipation=sigma,reference_error=err,
                     endpoint_ratio=ratio,energy=F,excess=F-base)
        prev=F
