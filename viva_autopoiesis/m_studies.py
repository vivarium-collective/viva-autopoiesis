"""Run and grade the membrane studies (m-series): python -m viva_autopoiesis.m_studies <study> [record|grade]

The arms, seeds and thresholds live in each study.yaml and are committed before `record` runs.
Pilot seeds (1-3) are never reused here.
"""
import json
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
from process_bigraph import allocate_core
from ruamel.yaml import YAML
from discovery_engine.study.evaluator import compute_outcomes
from discovery_engine.study.run_registry import register_run
from discovery_engine.study.verdict import roll_up_verdict
from viva_emitters.sqlite_emitter import SQLiteEmitter
from . import membrane3d as M

ROOT = Path('workspace/investigations/autopoiesis/studies')
Y = YAML()
Y.preserve_quotes = True
Y.width = 4096


def observe(frames, L, params=None):
    """One row per stored frame, plus the run-level numbers the tests read."""
    for f in frames:
        f['n0'] = len(frames[0]['ids'])
    rows = [M.state(f, L) for f in frames]
    n = len(rows)
    late = rows[n // 2:]
    mid, end = frames[n // 2], frames[-1]
    flux = np.array([[r['made'], r['unmade'], r['waste_in'], r['waste_out']] for r in rows])
    d = flux[-1] - flux[n // 2]
    net = [abs(d[0] - d[1]) / max(1, np.sqrt(d[0] + d[1])), abs(d[2] - d[3]) / max(1, np.sqrt(d[2] + d[3]))]
    first = rows[0]['solutes_in']
    out = dict(
        lumen_min_late=min(r['lumen'] for r in late),
        body_share_late=min(r['body'] / max(r['lipids'], 1) for r in late),
        neighbours_kept=M.neighbours_kept(mid, end, L),
        solutes_lost=1 - rows[-1]['solutes_in'] / first if first else 0.,
        solutes_in_start=first, solutes_in_end=rows[-1]['solutes_in'],
        # net fuel-to-waste cycles: growth or evaporation cancels, a true cycle does not
        cycle_sigma=abs((d[0] - d[1]) - (d[2] - d[3])) / max(1, np.sqrt(d.sum())),
        replacements=min(d2 for d2 in [flux[-1][3] / np.mean([r['lipids'] for r in rows])]),
        net_flux_sigma=max(net), turnovers_late=float(d.sum()),
        lipid_drift=abs(np.mean([r['lipids'] for r in rows[-n // 4:]]) / np.mean([r['lipids'] for r in rows[n // 2:3 * n // 4]]) - 1))
    p = params or {}
    late = [r['body'] for r in rows[-max(1, n // 4):]]
    out['body_mean_late'] = np.mean(late)
    if p.get('feed') and p.get('kw'):  # distance from the size set by supply over breakdown
        out['size_error'] = abs(np.mean(late) / (float(p['feed']) / float(p['kw'])) - 1)
    out['openness_min_late'] = min(r['lumen'] / M.clean_lumen(r['body']) for r in rows[n // 2:])
    out['lumen_mean_late'] = np.mean([r['lumen'] for r in rows[-max(1, n // 4):]])
    return rows, {k: float(v) for k, v in out.items()}


def record(slug):
    S = ROOT / slug
    spec = Y.load((S / 'study.yaml').open())
    if spec.get('runs'):
        raise SystemExit('already recorded; runs are kept as they are')
    dirty = subprocess.check_output(['git', 'status', '--porcelain', 'viva_autopoiesis', str(S / 'study.yaml')], text=True)
    if dirty.strip():
        raise SystemExit('commit the design and the model before running:\n' + dirty)
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    core = allocate_core()
    core.register_link('Membrane3D', M.Membrane3D)
    (S / 'stores').mkdir(exist_ok=True)
    runs = []
    for arm in spec['variants']:
        for seed in spec['simulation_set_seeds']:
            name = f"{arm['name']}-{seed}"
            p = {k: (float(v) if isinstance(v, float) else v) for k, v in arm['params'].items()}
            start = time.time()
            raw = S / 'stores' / f'{name}.bin'
            rows, out = observe(M.run(raw, core, seed=seed, **p), p['box'], p)
            (S / 'stores' / f'{name}.json').write_text(json.dumps(dict(summary=out, frames=rows)))
            # each arm is graded only on its own observables, so they carry the arm's name
            named = {f"{arm['name']}_{k}": v for k, v in out.items()}
            print(name, {k: round(v, 3) for k, v in out.items()}, f'{time.time() - start:.0f}s', flush=True)
            runs.append((name, arm['name'], seed, named, start))
    done = []
    for seed in spec['simulation_set_seeds']:  # one graded run per seed: all arms side by side
        merged, t0 = {}, time.time()
        for name, arm, s, named, start in runs:
            if s == seed:
                merged.update(named)
                t0 = min(t0, start)
        sim = f'seed{seed}'
        db = S / 'stores' / f'{sim}.db'
        db.unlink(missing_ok=True)
        em = SQLiteEmitter(dict(simulation_id=sim, file_path=str(S / 'stores'), db_file=db.name), core)
        for t in range(6):
            em.update({'global_time': float(t), **merged})
        em.close()
        register_run(S / 'runs.db', sim, params=dict(seed=seed, commit=commit), n_steps=6, started_at=t0,
                     completed_at=time.time(), emitter_path=f'stores/{db.name}', sim_name=sim)
        done.append(dict(name=sim, store_path=f'stores/{db.name}', sim_name=sim, model_commit=commit))
    spec['runs'] = done
    Y.dump(spec, (S / 'study.yaml').open('w'))


def grade(slug):
    S = ROOT / slug
    compute_outcomes(S.resolve(), ws_root=Path.cwd())
    spec = YAML(typ='safe').load((S / 'study.yaml').open())
    verdict = roll_up_verdict(spec)
    (S / 'verdict.json').write_text(json.dumps(verdict, indent=2))
    print(slug, verdict)
    for r in spec['runs']:
        print(' ', r['name'], {t['name']: (r['computed_outcomes'][t['name']]['result'], r['computed_outcomes'][t['name']].get('measured_value')) for t in spec['behavior_tests']})


if __name__ == '__main__':
    what = sys.argv[2] if len(sys.argv) > 2 else 'both'
    if what in ('record', 'both'):
        record(sys.argv[1])
    if what in ('grade', 'both'):
        grade(sys.argv[1])
