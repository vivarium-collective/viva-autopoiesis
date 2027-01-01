from .reference import *
def check(f):
    x=np.load(f)['fields']
    rows=[];prev=[]
    for i in [0,115,116,117,118,119,120]:
        _,area,hits,regions=score(x[i],7)
        if i==115:prev=[]
        prev=[(m,1+max([k for old,k in prev if old&m] or [0])) for m in regions]
        rows.append([area,hits,max([k for _,k in prev] or [0])])
    return f.stem,rows
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        out=dict(pool.map(check,sorted((S/'calibration').glob('*.npz'))))
    (S/'calibration/summary.json').write_text(json.dumps(out))
    for k,v in out.items():print(k,v[0],v[-1])
