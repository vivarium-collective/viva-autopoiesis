from . import phase
from .phase import *
if __name__=='__main__':
    spec=yaml.safe_load((S/'study.yaml').read_text())
    rank={}
    for r in spec['runs']:
        key=r['name']
        floor=r['computed_outcomes']['floor_hits']['measured_value']
        peak=max(a[2] for a in json.loads((S/'stores'/f'{key}.json').read_text()))
        setting=key.split('s')[0]
        rank[setting]=max(rank.get(setting,(-1,-1)),(floor,peak))
    winners=sorted(rank,key=rank.get,reverse=True)[:2]
    print(winners,flush=True)
    assert set(winners)=={'n132d96','n132d120'}
    phase.S=S/'replication'
    (phase.S/'stores').mkdir(parents=True)
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/'fork'
        subprocess.run(['g++','-O3','-DCOUNT=132',str(Path(phase.__file__).with_name('beads.cpp')),'-o',str(exe)],check=True)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(run,[(dict(name=f'n132d{contact}s{seed}',params=dict(n=132,d=contact,seed=seed)),exe) for contact in (96,120) for seed in (41,53,67)]))
