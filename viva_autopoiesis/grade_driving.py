"""S3 Driving — run the pre-registered design and grade it.

For each seed it runs all four arms through the real process-bigraph Composite,
computes the five pre-registered decision scalars (driven's work / dissipation /
boundary, plus the two cross-arm contrasts), and emits them as a short constant
series into one summary store per seed. `compute_outcomes` then grades the locked
behavior_tests against the three seed-runs and `roll_up_verdict` aggregates.

Run from the workspace root:  python -m viva_autopoiesis.grade_driving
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

from viva_autopoiesis import driving as D

S = Path('workspace/investigations/autopoiesis/studies/s3-driving')
SPEC = S / 'study.yaml'
SEEDS = (11, 23, 37)


def _commit():
    try:
        return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    except Exception:
        return 'uncommitted'


def scalars(core, seed):
    """Run the four arms for one seed; return the five decision scalars."""
    arms = {a: D.run(a, seed, core=core) for a in ('driven', 'withdrawn', 'sham', 'passive')}
    dr, wd, sh = arms['driven'], arms['withdrawn'], arms['sham']
    return {
        'input_work': dr['input_work'],
        'dissipation': dr['dissipation'],
        'turnover_advantage_driven_over_sham': dr['replacement_flux'] - sh['replacement_flux'],
        'turnover_ratio_withdrawn_over_driven': wd['replacement_flux'] / max(dr['replacement_flux'], 1e-9),
        'boundary_persistence': float(dr['boundary_persistence']),
    }, arms


def record():
    commit = _commit()
    core = allocate_core()
    core.register_link('Driven', D.Driven)
    (S / 'stores').mkdir(exist_ok=True)
    runs = []
    summary = {}
    for seed in SEEDS:
        sc, arms = scalars(core, seed)
        summary[seed] = (sc, arms)
        name = f's3seed{seed}'
        path = 'stores/' + name + '.db'
        (S / path).unlink(missing_ok=True)
        emitter = SQLiteEmitter(
            dict(simulation_id=name, file_path=str(S / 'stores'), db_file=name + '.db'), core)
        start = time.time()
        for t in range(6):                      # constant series -> snapshot_window
            emitter.update({'global_time': float(t), **sc})
        emitter.close()
        register_run(S / 'runs.db', name, params=dict(seed=seed, commit=commit),
                     n_steps=6, started_at=start, completed_at=time.time(),
                     emitter_path=path, sim_name=name)
        runs.append(dict(name=name, store_path=path, sim_name=name,
                         model_commit=commit))
    # Write the runs list via a round-trip loader so the authored study.yaml
    # (block prose, comments, layout) is preserved — NOT safe_dump, which flattens.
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
        print(f'   {k:42s} {v:.4f}')
    grade()
