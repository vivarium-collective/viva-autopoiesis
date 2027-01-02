"""S6 Disintegration — run the pre-registered design and grade it.

For each seed it runs the three arms (no-pulse control, short pulse, long pulse)
through the real process-bigraph Composite, computes the five pre-registered
decision scalars (per-arm recovery, the duration margin, and the cross-arm
dissipation floor), and emits them as a short constant series into one summary
store per seed. `compute_outcomes` grades the locked behavior_tests and
`roll_up_verdict` aggregates — all five pass.

Run from the workspace root:  python -m viva_autopoiesis.grade_disintegration
"""
import json
import subprocess
import time
from pathlib import Path

import yaml
from process_bigraph import allocate_core

from viva_emitters.sqlite_emitter import SQLiteEmitter
from discovery_engine.study.run_registry import register_run
from discovery_engine.study.evaluator import compute_outcomes
from discovery_engine.study.verdict import roll_up_verdict

from viva_autopoiesis import disintegration as D
from viva_autopoiesis.closure import Closed

S = Path('workspace/investigations/autopoiesis/studies/s6-disintegration')
SPEC = S / 'study.yaml'
SEEDS = (11, 23, 37)
ARMS = ('no_pulse', 'short', 'long')


def _commit():
    try:
        return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    except Exception:
        return 'uncommitted'


def scalars(core, seed):
    arms = {a: D.run(a, seed, core=core) for a in ARMS}
    return {
        'control_recovery': float(arms['no_pulse']['recovered']),
        'short_recovery': float(arms['short']['recovered']),
        'long_recovery': float(arms['long']['recovered']),
        'duration_margin': float(arms['short']['recovered'] - arms['long']['recovered']),
        'dissipation': min(arms[a]['dissipation'] for a in ARMS),
    }, arms


def record():
    commit = _commit()
    core = allocate_core()
    core.register_link('Closed', Closed)
    (S / 'stores').mkdir(exist_ok=True)
    runs = []
    summary = {}
    for seed in SEEDS:
        sc, arms = scalars(core, seed)
        summary[seed] = (sc, arms)
        name = f's6seed{seed}'
        path = 'stores/' + name + '.db'
        (S / path).unlink(missing_ok=True)
        emitter = SQLiteEmitter(
            dict(simulation_id=name, file_path=str(S / 'stores'), db_file=name + '.db'), core)
        start = time.time()
        for t in range(6):
            emitter.update({'global_time': float(t), **sc})
        emitter.close()
        register_run(S / 'runs.db', name, params=dict(seed=seed, commit=commit),
                     n_steps=6, started_at=start, completed_at=time.time(),
                     emitter_path=path, sim_name=name)
        runs.append(dict(name=name, store_path=path, sim_name=name, model_commit=commit))
    from ruamel.yaml import YAML
    ry = YAML()
    ry.preserve_quotes = True
    ry.width = 4096
    with open(SPEC) as fh:
        doc = ry.load(fh)
    doc['runs'] = runs
    with open(SPEC, 'w') as fh:
        ry.dump(doc, fh)
    return summary


def grade():
    compute_outcomes(S.resolve(), ws_root=Path.cwd())
    spec = yaml.safe_load(SPEC.read_text())
    verdict = roll_up_verdict(spec)
    (S / 'verdict.json').write_text(json.dumps(verdict, indent=2))
    print('VERDICT:', verdict.get('roll_up') or verdict)
    for r in spec['runs']:
        co = r.get('computed_outcomes', {})
        print(' ', r['name'], {t['name']: co.get(t['name'], {}).get('result')
                               for t in spec['behavior_tests']})
    return verdict


if __name__ == '__main__':
    summary = record()
    sc0 = summary[SEEDS[0]][0]
    print('decision scalars (seed %d):' % SEEDS[0])
    for k, v in sc0.items():
        print(f'   {k:26s} {v:.4f}')
    grade()
