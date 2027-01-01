"""Run once per clean checkout of the preregistered design."""
from pathlib import Path
import subprocess,time,yaml,json
import numpy as np
from process_bigraph import allocate_core
from viva_emitters.sqlite_emitter import SQLiteEmitter
from discovery_engine.study.run_registry import register_run
from discovery_engine.study.evaluator import compute_outcomes
from discovery_engine.study.verdict import roll_up_verdict

S=Path('workspace/investigations/autopoiesis/studies/s2g-reference')
SPEC=S/'study.yaml'

def record():
    spec=yaml.safe_load(SPEC.read_text())
    if spec.get('runs'): raise ValueError('Already registered')
    if 'open_question on claim:s2g-reference' not in Path('workspace/reports/s2g-before.txt').read_text():
        raise RuntimeError('Expected S2e selection by Discovery Engine')
    commit=subprocess.check_output(['git','rev-parse','s2g-model'],text=True).strip()
    core=allocate_core()
    spec['runs']=[]
    for b in spec['baseline']:
        name,p=b['name'],b['params']
        start=time.time()
        path='stores/'+name+'.db'
        emitter=SQLiteEmitter(dict(simulation_id=name,file_path=str(S/'stores'),db_file=name+'.db'),core)
        rows=json.loads((S/'stores'/f'{name}.json').read_text())
        for t,(cluster,area,hits,streak,strict) in enumerate(rows[-6:],115):
            emitter.update(dict(global_time=float(2*t),cluster=cluster,area=area,hits=float(hits),isolated=float(streak>=1)))
        emitter.close()
        register_run(S/'runs.db',name,params=dict(p,commit=commit),n_steps=6,started_at=start,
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
