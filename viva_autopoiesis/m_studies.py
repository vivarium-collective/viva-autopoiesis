"""Run and grade the membrane studies (m-series): python -m viva_autopoiesis.m_studies <study> [record|grade]

The arms, seeds and thresholds live in each study.yaml and are committed before `record` runs.
Pilot seeds (1-3) are never reused here.
"""
import hashlib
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
        replacements=min(d2 for d2 in [flux[-1][3] / np.mean([r['lipids'] for r in rows])]),
        net_flux_sigma=max(net), turnovers_late=float(d.sum()),
        lipid_drift=abs(np.mean([r['lipids'] for r in rows[-n // 4:]]) / np.mean([r['lipids'] for r in rows[n // 2:3 * n // 4]]) - 1))
    p = params or {}
    if min(d) > 0:  # free energy per cycle, in kT, read from event counts: each ratio is z/z* whatever the size
        out['affinity'] = np.log(d[0] / d[1]) - np.log(d[2] / d[3])
        out['affinity_sigma'] = abs(out['affinity']) / np.sqrt((1 / d).sum())
        if p.get('zf') and p.get('zw'):
            out['affinity_gap'] = abs(out['affinity'] - np.log(float(p['zf']) / float(p['zw'])))
    late = [r['body'] for r in rows[-max(1, n // 4):]]
    out['body_mean_late'] = np.mean(late)
    if p.get('feed') and p.get('kw'):  # distance from the size set by supply over breakdown
        out['size_error'] = abs(np.mean(late) / (float(p['feed']) / float(p['kw'])) - 1)
    out['openness_min_late'] = min(r['lumen'] / M.clean_lumen(r['body']) for r in rows[n // 2:])
    out['lumen_mean_late'] = np.mean([r['lumen'] for r in rows[-max(1, n // 4):]])
    return rows, {k: float(v) for k, v in out.items()}


def model_hash():
    return hashlib.sha256(M.SRC.read_bytes()).hexdigest()[:16]


def committed(S):
    dirty = subprocess.check_output(['git', 'status', '--porcelain', 'viva_autopoiesis', str(S / 'study.yaml')], text=True)
    if dirty.strip():
        raise SystemExit('commit the design and the model before running:\n' + dirty)
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()


def run_arm(slug, arm_name, seed):
    """One arm at one seed. It checkpoints at every frame, so a stopped run picks up where it was.

    A finished arm is reused only if its solver and parameters are the ones in the repository now.
    """
    S = ROOT / slug
    spec = Y.load((S / 'study.yaml').open())
    arm = next(a for a in spec['variants'] if a['name'] == arm_name)
    name, out_dir = f'{arm_name}-{seed}', S / 'stores'
    p = json.loads(json.dumps({k: (float(v) if isinstance(v, float) else v) for k, v in arm['params'].items()}))
    stamp = dict(model=model_hash(), params=p, seed=int(seed))
    done, began = out_dir / f'{name}.json', out_dir / f'{name}.start.json'
    if done.exists():
        old = json.loads(done.read_text())
        if {k: old.get(k) for k in stamp} == stamp:
            return old
    commit = committed(S)
    out_dir.mkdir(exist_ok=True)
    raw, ck = out_dir / f'{name}.bin', out_dir / f'{name}.ckpt'
    if not (began.exists() and {k: json.loads(began.read_text()).get(k) for k in stamp} == stamp):
        ck.unlink(missing_ok=True)  # never resume another model's or design's run
        began.write_text(json.dumps(dict(stamp, commit=commit, started=time.time())))
    first = json.loads(began.read_text())
    core = allocate_core()
    core.register_link('Membrane3D', M.Membrane3D)
    rows, out = observe(M.run(raw, core, seed=int(seed), ckpt=str(ck), **p), p['box'], p)
    res = dict(stamp, commit=first['commit'], started=first['started'], finished=time.time(), summary=out, frames=rows)
    done.write_text(json.dumps(res))
    ck.unlink(missing_ok=True)
    began.unlink()
    print(name, {k: round(v, 3) for k, v in out.items()}, flush=True)
    return res


def record(slug):
    S = ROOT / slug
    spec = Y.load((S / 'study.yaml').open())
    if spec.get('runs'):
        raise SystemExit('already recorded; runs are kept as they are')
    core = allocate_core()
    runs = []
    for arm in spec['variants']:
        for seed in spec['simulation_set_seeds']:
            r = run_arm(slug, arm['name'], seed)
            commit = r['commit']
            # each arm is graded only on its own observables, so they carry the arm's name
            runs.append((f"{arm['name']}-{seed}", arm['name'], seed, {f"{arm['name']}_{k}": v for k, v in r['summary'].items()}, r['started']))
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
    if what == 'arm':
        run_arm(sys.argv[1], sys.argv[3], sys.argv[4])
    if what in ('record', 'both'):
        record(sys.argv[1])
    if what in ('grade', 'both'):
        grade(sys.argv[1])
