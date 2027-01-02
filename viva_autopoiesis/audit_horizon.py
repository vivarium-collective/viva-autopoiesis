"""Post-hoc audit of S3, S4 and S6: do the 'maintained' droplets outlive their scoring window?

Uses the studies' own `rates` unchanged and only extends the number of steps. It is an audit,
not an engine-graded run: it writes one CSV and never touches a study's stores or verdict.

    python -m viva_autopoiesis.audit_horizon
"""
import csv
from pathlib import Path
import numpy as np
from . import driving as D, closure as C, disintegration as X

OUT = Path('workspace/reports/audit/horizon.csv')
MARKS = (0, 120, 240, 300, 500, 1000, 2000, 4000)
FLOOR = 1e-6


def area(A):
    return int((A > .4).sum())


def s3(seed, arm, steps):
    aff, cpl, _ = D._ARMS[arm]
    p = dict(D.DEFAULTS)
    A, P = D.initial(arm, seed)['fields']
    for t in range(steps + 1):
        A, P = np.clip(A, FLOOR, 1 - FLOOR), np.clip(P, FLOOR, None)
        yield t, A
        d = D.rates(A, P, p, aff, cpl)
        A, P = A + d[0] * p['dt'], P + d[1] * p['dt']


def s4(seed, arm, steps, off=(0, 0), **over):
    aff, cpl, g, sel = C._ARMS[arm]
    p = {**C.DEFAULTS, **over}
    p['sel'] *= sel
    A, P, K = C.initial(arm, seed, **over)['fields']
    for t in range(steps + 1):
        A, P, K = np.clip(A, FLOOR, 1 - FLOOR), np.clip(P, FLOOR, None), np.clip(K, FLOOR, None)
        yield t, A
        d = C.rates(A, P, K, p, 0. if off[0] <= t < off[1] else aff, cpl, p['gamma'] * g)
        A, P, K = A + d[0] * p['dt'], P + d[1] * p['dt'], K + d[2] * p['dt']


def main():
    J = X.DEFAULTS['J']
    cases = [('s3-driving', a, 240, lambda s, a=a: s3(s, a, 4000)) for a in ('driven', 'sham')]
    cases += [('s4-closure', a, 240, lambda s, a=a: s4(s, a, 4000)) for a in ('closed', 'retention_broken')]
    cases += [('s6-disintegration', a, 500, lambda s, o=o: s4(s, 'closed', 4000, off=o, J=J))
              for a, o in (('no_pulse', (0, 0)), ('short', (70, 150)), ('long', (70, 370)))]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['study', 'arm', 'seed', 'scored_until_step', 'last_step_with_droplet']
                   + [f'area_at_{m}' for m in MARKS])
        for study, arm, end, run in cases:
            for seed in (11, 23, 37):
                a = [area(A) for _, A in run(seed)]
                last = max((i for i, v in enumerate(a) if v), default=-1)
                w.writerow([study, arm, seed, end, last] + [a[m] for m in MARKS])
                print(study, arm, seed, 'scored to', end, 'droplet last seen at', last, flush=True)


if __name__ == '__main__':
    with np.errstate(all='ignore'):
        main()
