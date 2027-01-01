from .phase import S
from .particles import *
import json

def winding(x):
    # Unwrap connected tail graph. Inconsistent lifts identify periodic cycles.
    a=x[:,1:].reshape(-1,2)
    tree=cKDTree(a,boxsize=32)
    pos={}
    largest=0
    for i in range(len(a)):
        if i in pos:continue
        stack=[i];pos[i]=a[i];winds=False;count=0
        while stack:
            k=stack.pop();count+=1
            for j in tree.query_ball_point(a[k],1.6):
                z=pos[k]+image(a[j]-a[k])
                if j not in pos:
                    pos[j]=z;stack.append(j)
                elif np.linalg.norm(z-pos[j])>1:winds=True
        if winds:largest=max(largest,count//2)
    return largest

for f in sorted((S/'stores').glob('*.json')):
    rows=np.array(json.loads(f.read_text()))
    if rows[:,2].max()<12:continue
    x=np.load(f.with_suffix('.npz'))['fields']
    for t in np.where(rows[:,2]>=12)[0]:
        print(f.stem,t,rows[t],winding(x[t]))
