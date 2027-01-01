import numpy as np
from scipy.special import softmax,expit,logsumexp
from scipy.ndimage import label,binary_erosion
from process_bigraph import Process,Composite
from .vesicles import persistent

theta=np.arange(8)*np.pi/4
dirs=list(zip(np.rint(np.sin(theta)).astype(int),np.rint(np.cos(theta)).astype(int)))
def sectors(angle):
    d=(np.arange(9)[:,None]-.5)*np.pi/4-angle
    area=d-np.arctan(-19*np.sin(2*d)/(21-19*np.cos(2*d)))
    return np.diff(area,axis=0)/(2*np.pi)
A=sectors(theta)
assert np.allclose(A.sum(0),1) and A.min()>0
def shift(x,d):
    return np.roll(x,(-d[0],-d[1]),axis=(-2,-1))

def forces(x,h):
    m=x.sum(0)
    w=1-m
    # Original M-W ellipse plus centered polar solvent gradient
    B=3*A.copy()
    B[::2]-=.5*h*np.cos(theta[::2,None]-theta)
    W=np.stack([shift(w,d).ravel() for d in dirs])
    U=(B.T@W).reshape(x.shape)+9*w+.1*(3*m+1-W.mean(0).reshape(m.shape))
    V=9*m
    for b,d in zip(B,dirs):
        V=V+np.roll((b@x.reshape(8,-1)).reshape(m.shape),d,(0,1))
    Q=np.cos(2*(theta[:,None]-theta))
    U-=.005*(Q@sum(shift(x,d) for d in dirs).reshape(8,-1)).reshape(x.shape)
    return U,V

def energy(x,h):
    u,v=forces(x,h)
    w=1-x.sum(0)
    return ((x*(np.log(8*x)+.5*u)).sum(0)+w*(np.log(w)+.5*v)).mean()

def step(x,h):
    u,v=forces(x,h)
    m=x.sum(0)
    cost=np.log(8)-logsumexp(-u,axis=0)-v
    dm=0.
    for d in dirs[:3:2]:
        n=shift(m,d)
        r=expit(cost-shift(cost,d))
        f=n*(1-m)*(1-r)-m*(1-n)*r
        dm+=f-np.roll(f,d,(0,1))
    return .6*x+.4*softmax(-u,axis=0)*(m+.2*dm)

class Polar(Process):
    config_schema={'h':'float'}
    def inputs(self): return {'x':'array[(8|64|64),float]'}
    outputs=inputs
    def update(self,state,interval):
        x=state['x']
        for _ in range(10): x=step(x,self.config['h'])
        return {'x':x-state['x']}

def initial(mean,seed,steps=60):
    rng=np.random.default_rng(seed)
    m=rng.uniform(.6,1.4,(64,64))
    x=softmax(rng.normal(size=(8,64,64)),axis=0)*m*mean/m.mean()
    state={}
    for name,h in [('polar',4.),('control',0.)]:
        state[name]=x.copy()
        state[name+'_step']=dict(_type='process',address='local:Polar',config={'h':h},
                                 inputs={'x':[name]},outputs={'x':[name]})
    return state

def holes(m):
    w=np.tile(1-m,(3,3))
    lab,n=label(w>.5,np.ones((3,3)))
    boundary=set(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1],0])
    return sum(1 for i in set(np.unique(lab[64:128,64:128]))-boundary
               if (lab==i).sum()>=100 and (core:=binary_erosion(lab==i,iterations=2)).any() and w[core].mean()>=.8)

def trajectory(p,core):
    sim=Composite({'state':initial(**p)},core=core)
    rows=[]; energies=[]
    for i in range(p['steps']+1):
        if i: sim.run(1)
        a,b=sim.state['polar'],sim.state['control']
        z=(np.exp(1j*theta)@a.reshape(8,-1)).reshape(64,64)
        rows.append(np.stack([a.sum(0),b.sum(0),z.real,z.imag]))
        energies.append([energy(a,4),energy(b,0)])
    m=np.array(rows)[:,:2]
    stats=dict(drift=abs(m.mean((2,3))-p['mean']).max(),rise=max(0,np.diff(energies,axis=0).max()),
               shell=persistent(m[:,0]),control=persistent(m[:,1]))
    for i,row in enumerate(rows):
        yield row,dict(global_time=i*10,energy=energies[i][0],**stats)
