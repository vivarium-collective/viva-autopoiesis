"""Run once per clean checkout of the preregistered design."""
from pathlib import Path
import subprocess,time,yaml,json
import numpy as np
from process_bigraph import allocate_core
from viva_emitters.sqlite_emitter import SQLiteEmitter
from discovery_engine.study.run_registry import register_run
from discovery_engine.study.evaluator import compute_outcomes
from discovery_engine.study.verdict import roll_up_verdict
from .domain import MolecularDomain,trajectory

S=Path('workspace/investigations/autopoiesis/studies/s1-equilibrium')
SPEC=S/'study.yaml'

def record():
    spec=yaml.safe_load(SPEC.read_text())
    if spec.get('runs') or (S/'stores').exists():
        raise FileExistsError('Preserve existing data. Use a fresh worktree at the model commit.')
    if 'open_question on claim:s1-equilibrium' not in Path('workspace/reports/s1-before.txt').read_text():
        raise RuntimeError('Expected S1 selection by Discovery Engine')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    core=allocate_core()
    core.register_link('MolecularDomain',MolecularDomain)
    spec['runs']=[]
    for b in spec['baseline']:
        name,p=b['name'],b['params']
        start=time.time()
        path='stores/'+name+'.db'
        emitter=SQLiteEmitter(dict(simulation_id=name,file_path=str(S/'stores'),db_file=name+'.db'),core)
        fields=[]
        try:
            for c,m in trajectory(p,core):
                fields.append(c)
                emitter.update({k:float(v) for k,v in m.items()})
        finally:
            emitter.close()
        np.savez_compressed(S/'stores'/f'{name}.npz',fields=fields)
        register_run(S/'runs.db',name,params=dict(p,commit=commit),n_steps=p['steps'],started_at=start,
                     completed_at=time.time(),emitter_path=path,sim_name=name)
        spec['runs'].append(dict(name=name,store_path=path,sim_name=name,model_commit=commit))
    SPEC.write_text(yaml.safe_dump(spec,sort_keys=False))

def grade():
    print(compute_outcomes(S.resolve(),ws_root=Path.cwd()))
    spec=yaml.safe_load(SPEC.read_text())
    verdict=roll_up_verdict(spec)
    print(verdict)
    (S/'verdict.json').write_text(json.dumps(verdict,indent=2))
    for r in spec['runs']:
        print(r['name'],[r['computed_outcomes'][t['name']].get('result') for t in spec['behavior_tests']])

if __name__=='__main__':
    record()
    grade()
