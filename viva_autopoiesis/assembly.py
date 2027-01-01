"""S2. Conserved polarization-reduced composition dynamics."""
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import resample
from process_bigraph import Process,Composite

def spectrum(n):
    q=(2*np.pi*np.fft.fftfreq(n,d=48/n))**2
    return q[:,None]+q

def energy(u,k,a):
    return np.mean(.3*u*u+.25*u**4+.5*u*np.fft.ifft2((a*k+k*k)*np.fft.fft2(u)).real)

class Assembly(Process):
    config_schema={'n':'integer','a':'float'}
    def inputs(self):
        return {'u':f"array[({self.config['n']}|{self.config['n']}),float]"}
    outputs=inputs
    def update(self,state,interval):
        assert interval==1
        k=spectrum(self.config['n'])
        den=1+.1*k*(.6+self.config['a']*k+k*k)
        u=state['u']
        for _ in range(10):
            u=np.fft.ifft2((np.fft.fft2(u)-.1*k*np.fft.fft2(u**3))/den).real
        return {'u':u-state['u']}

def initial(seed,n,steps=60):
    noise=np.random.default_rng(seed).normal(size=(32,32))
    u=.16+.04*resample(resample(noise-noise.mean(),n,axis=0),n,axis=1)
    state={}
    for name,a in [('coupled',-2.),('control',1.)]:
        state[name]=u.copy()
        state[name+'_process']=dict(_type='process',address='local:Assembly',config=dict(n=n,a=a),
                                    inputs={'u':[name]},outputs={'u':[name]})
    return state

def pockets(u):
    n=len(u)
    v=np.tile(u,(3,3))
    labels,num=ndi.label(v<0)
    area=np.bincount(labels.ravel())*(48/n)**2
    keep=(area>=3)&(area<=80)
    keep[np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])]=False
    keep[0]=False
    keep &= ndi.minimum(v,labels,np.arange(num+1))<-.15
    return keep[labels[n:2*n,n:2*n]]

def tracer(u,mask):
    if not mask.any():
        return 0.
    result=[]
    for d in (np.exp(-6*np.maximum(u,0)),np.ones_like(u)):
        c=mask.astype(float)
        for _ in range(60):
            dc=np.zeros_like(c)
            for axis in (0,1):
                face=.5*(d+np.roll(d,1,axis))*(np.roll(c,1,axis)-c)
                dc+=face-np.roll(face,-1,axis)
            c+=.05*(len(u)/48)**2*dc
        result.append(c[mask].mean())
    return result[0]-result[1]

def trajectory(p,core):
    sim=Composite({'state':initial(**p)},core=core)
    frames=[]
    for t in range(p['steps']+1):
        if t: sim.run(1)
        frames.append(np.stack([sim.state['coupled'],sim.state['control']]))
    fields=np.array(frames)
    metrics={}
    k=spectrum(p['n'])
    for j,(label,a) in enumerate([('on',-2),('off',1)]):
        x=fields[:,j]
        mask=np.logical_and.reduce([pockets(u) for u in x[-11:]])
        metrics['area_'+label]=mask.mean()
        metrics['tracer_'+label]=tracer(x[-1],mask)
        metrics['rise_'+label]=max(0,np.diff([energy(u,k,a) for u in x]).max())
    metrics.update(area_gain=metrics['area_on']-metrics['area_off'],
                   retention_gain=metrics['tracer_on']-metrics['tracer_off'],
                   rise=max(metrics['rise_on'],metrics['rise_off']),
                   drift=abs(fields.mean((2,3))-.16).max())
    assert np.isfinite(fields).all()
    for t,c in enumerate(fields):
        yield c,dict(global_time=t,**metrics)
