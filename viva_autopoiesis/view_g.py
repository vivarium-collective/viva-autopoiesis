from viva_chat.beads import panel,render
from pathlib import Path
import json,numpy as np
S=next(Path('workspace').rglob('s2g-reference'))
def make(compact):
    groups={}
    for low in [True,False]:
        for seed in [23,37,11]:
            items=[]
            groups[f"{'Cold' if low else 'Baseline'} · {seed}"]=items
            for k,title in [('open','Open arc'),('off','Arc · attraction off'),('ring','Intact ring'),('dispersed','Dispersed')]:
                path=S/('calibration' if low else 'stores')/f'{k}{seed}.npz'
                x=np.load(path)['fields']
                ids=range(0,121,2 if compact else 1)
                entry=panel(title,x[list(ids)],[0,1],[0]*len(ids))
                entry.update(times=[i*2 for i in ids],captions=['']*len(ids))
                items.append(entry)
    return render(groups,compact).replace('215px','315px').replace('bar.value=bar.max;draw();matchMedia','bar.value=0;draw();matchMedia').replace('Seed <select','Condition <select').replace('aria-label="Seed"','aria-label="Condition and seed"')
(S/'reference.html').write_text(make(False))
Path('/workspace/reference-lipids.html').write_text(make(True))
