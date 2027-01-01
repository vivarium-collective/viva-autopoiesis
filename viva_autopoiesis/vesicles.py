"""Passive S2b mixture. Coordinates are (row, column), theta measured from +column."""
import numpy as np
from scipy import ndimage as nd
from process_bigraph import Process,Composite

def neighbors(x):
    return nd.uniform_filter(x,size=3,mode='wrap')*9-x

def init(start,seed):
    rng=np.random.default_rng(seed)
    y,x=np.indices((64,64))-31.5
    d=np.abs(np.hypot(y,x)-14)
    m=.04+.91/(1+np.exp((d-2.6)*2))
    total=m.mean()
    if start=='arc':
        m[(x>0)&(abs(y)<1)]=.04
    if start=='random':
        m=rng.uniform(.06,.22,m.shape)
    m+=total-m.mean()
    return np.stack((m,rng.uniform(0,np.pi,m.shape)))

def rhs(m,t,on,measure=False,anisotropy=.8):
    # Angular modulation of the gradient penalty. Axis parallel to gradient
    # has lower cost. Positive coefficients keep the energy bounded.
    chi,K,B,J=3.6,1.7,anisotropy*on,.02*on
    c,s=np.cos(2*t),np.sin(2*t)
    C,S=neighbors(m*c),neighbors(m*s)
    coupling=c*C+s*S
    mu=chi*(1-2*m)-.5*J*coupling
    torque=J*(c*S-s*C)
    F=0.
    if measure:
        F=np.mean(m*np.log(m)+(1-m)*np.log1p(-m)+chi*m*(1-m)-.25*J*m*coupling)
    for ax,b in enumerate([-B,B]):
        plus=np.roll(m,-1,ax)-m
        coef=K-.5*b*(c+np.roll(c,-1,ax))
        edge=coef*plus
        mu+=np.roll(edge,1,ax)-edge
        torque-=.5*b*s*(plus**2+np.roll(plus**2,1,ax))/m
        if measure: F+=.5*np.mean(edge*plus)
    # Logarithmic secant mobility for the ideal part.
    h=np.log(m)-np.log1p(-m)
    dm=np.zeros_like(m)
    for ax in [0,1]:
        delta=np.roll(m,-1,ax)-m
        dh=np.roll(h,-1,ax)-h
        mob=np.divide(delta,dh,out=m*(1-m),where=abs(dh)>1e-12)
        flux=delta+mob*(np.roll(mu,-1,ax)-mu)
        dm+=flux-np.roll(flux,1,ax)
    return dm,.5*torque,F

class Vesicle(Process):
    config_schema={'on':'integer'}
    def inputs(self): return {'x':'array[(2|64|64),float]'}
    outputs=inputs
    def update(self,state,interval):
        assert interval==1
        m,t=state['x'].copy()
        for _ in range(20):
            dm,dt,_=rhs(m,t,self.config['on'])
            m+=.04*dm
            t+=.04*dt
            if not (m.min()>0 and m.max()<1): raise ValueError('reduce step')
        return {'x':np.stack((m,t))-state['x']}

def initial(start,seed,steps=60):
    state={}
    for i,name in enumerate(['iso','nem']):
        state[name]=init(start,seed)
        state[name+'_step']=dict(_type='process',address='local:Vesicle',config={'on':i},
                                  inputs={'x':[name]},outputs={'x':[name]})
    return state

def lumen(m,cut=.5):
    shell=m>=cut
    if shell[[0,-1]].any() or shell[:,[0,-1]].any() or nd.label(shell)[1]!=1:
        return None
    labels,n=nd.label(~shell,np.ones((3,3)))
    if n!=2: return None
    inner=labels==2
    if inner.sum()<100: return None
    core=[nd.binary_erosion(labels==i,iterations=2) for i in (2,1)]
    if not all(a.any() for a in core): return None
    wi,wo=[1-m[a].mean() for a in core]
    if min(wi,wo)<.8 or abs(wi-wo)>.1: return None
    return inner,wi,wo

def persistent(x,cut=.5):
    regions=[lumen(m,cut) for m in x[-11:]]
    return int(all(r is not None for r in regions) and np.logical_and.reduce([r[0] for r in regions]).sum()>=100)

def trajectory(p,core):
    sim=Composite({'state':initial(**p)},core=core)
    rows=[]
    for i in range(p['steps']+1):
        if i: sim.run(1)
        rows.append(np.stack([sim.state['nem'],sim.state['iso']]))
    a=np.array(rows)
    m=a[:,:,0]
    e=np.array([[rhs(*v,1-j,True)[2] for j,v in enumerate(pair)] for pair in a])
    summary=dict(shell=persistent(m[:,0]),control=persistent(m[:,1]),
        drift=abs(m.mean((2,3))-m[0,0].mean()).max(),rise=max(0,np.diff(e,axis=0).max()))
    for i,row in enumerate(a):
        yield np.stack([row[0,0],row[1,0],row[0,1]]),dict(global_time=.8*i,energy=e[i,0],**summary)
