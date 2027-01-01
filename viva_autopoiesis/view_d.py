import sqlite3,json
from pathlib import Path
import numpy as np
from viva_chat.beads import panel,render
S=Path('workspace/investigations/autopoiesis/studies/s2d-particles')
groups={}
for seed in [11,23,37]:
    groups[seed]=[]
    for kind,label,parent in [('short','H–T · single',[0]),('long','H–T–T · extended',[0,1]),('fork','H(T,T) · forked',[0,0])]:
        p=S/'stores'/f'{kind}{seed}'
        rows=sqlite3.connect(p.with_suffix('.db')).execute('select state from history order by step')
        counts=[round(144*json.loads(r[0])['cluster']) for r in rows]
        groups[seed].append(panel(label,np.load(p.with_suffix('.npz'))['fields'],parent,counts))
(S/'reference.html').write_text(render(groups))
