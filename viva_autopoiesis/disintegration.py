"""S6. Disintegration — repair of a damaged enclosure vs de-novo formation.

Reduced units (RT, site volume, lattice spacing, reference concentration = 1).

S5 established that this minimal model does NOT form an individual de novo. S6 uses
that to separate two things a living boundary must keep apart: REPAIR of a damaged
self (continuous, counts toward self-maintenance) from DE-NOVO FORMATION of a new
one after the self is gone (which the model cannot do). The experiment deprives a
stable seeded individual (the S4 closed droplet at chi ~ 2.6) of its reservoir
drive for a pulse of duration D, then restores it, and asks whether it recovers.

  no_pulse   drive never withdrawn -> the individual persists (positive control).
  short      a SHORT depletion pulse damages the enclosure but leaves a nucleus;
             restoring the drive REPAIRS it -> the same individual recovers fully.
  long       a LONG pulse drives the enclosure past recovery; restoring the drive
             does NOT re-establish it within the observation window. Per S5 a fully
             dissolved individual cannot reform de novo, so on this timescale the
             loss is terminal — disintegration, not repair.

Survival depends on the DURATION of continuous withdrawal: short pulses are
repaired, a long one is not. (The dose-vs-duration control — the same total
withdrawal split into sub-critical pulses — needs a longer window than the total
dose itself and is carried by S7's order-shuffled histories.) Dynamics are S4's
driven closure loop, reused unchanged; only the time-dependent drive schedule and a
read-only observer are new. Rates follow chemical potentials, so entropy production
is non-negative throughout.
"""
import numpy as np
from process_bigraph import allocate_core, Composite

from viva_autopoiesis import closure as C
from viva_autopoiesis.closure import Closed, rates, FLOOR

# The stable, bounded, homeostatic individual lives at S4's interaction strength.
# J is raised to 0.14 so the unperturbed individual is stable over the FULL window
# (500 steps) — any death is then attributable to the depletion pulse, not to slow
# baseline decay.
DEFAULTS = {**C.DEFAULTS, 'chi': 2.6, 'J': 0.14, 'steps': 500,
            'short_frac': 0.16, 'long_frac': 0.60}
PULSE_START = 0.14        # fraction of the window at which depletion begins


def _schedule(arm, steps, over):
    """Return the set of step-indices during which the drive is WITHDRAWN."""
    p = {**DEFAULTS, **over}
    t0 = int(PULSE_START * steps)
    short_d = int(p.get('short_frac', 0.12) * steps)
    long_d = int(p.get('long_frac', 0.38) * steps)
    if arm == 'no_pulse':
        return set()
    if arm == 'short':
        return set(range(t0, t0 + short_d))
    if arm == 'long':
        return set(range(t0, t0 + long_d))
    raise ValueError(arm)


def initial(seed, n=48, **over):
    # A driven, seeded, stable individual (S4 closed arm), drive initially ON.
    return C.initial('closed', seed, n=n, **{**{'chi': DEFAULTS['chi'],
                     'J': DEFAULTS['J']}, **over})


def _droplet_present(A, thresh):
    from scipy import ndimage as ndi
    n = len(A)
    tiled = np.tile(A > thresh, (2, 2))
    labels, num = ndi.label(tiled)
    for lab in range(1, num + 1):
        ys, xs = np.where(labels == lab)
        if 8 <= ys.size <= n * n and (ys.max() - ys.min()) < n and (xs.max() - xs.min()) < n:
            return 1
    return 0


def trajectory(arm, seed, core, **over):
    p = {**DEFAULTS, **over, 'n': over.get('n', DEFAULTS['n'])}
    steps = int(p['steps'])
    coupling = 1.0
    withdrawn = _schedule(arm, steps, over)

    state = initial(seed, n=p['n'], **{k: v for k, v in over.items() if k != 'n'})
    node = state['closed']
    sim = Composite({'state': state}, core=core)
    prev_aff = 1.0

    thresh = 0.4
    present = []
    repaired = 0.0
    last_quarter = 3 * steps // 4
    for t in range(steps + 1):
        A, P, Cc = sim.state['fields']
        A = np.clip(A, FLOOR, 1 - FLOOR)
        P = np.clip(P, FLOOR, None)
        Cc = np.clip(Cc, FLOOR, None)
        aff = 0.0 if t in withdrawn else 1.0
        if aff != prev_aff:
            # Drive schedule changed — rebuild the Composite so the instantiated
            # process sees the new affinity (mutating config in place does not).
            node = {**node, 'config': {**node['config'], 'affinity': aff}}
            sim = Composite({'state': {'fields': np.stack([A, P, Cc]), 'closed': node}},
                            core=core)
            prev_aff = aff
        else:
            sim.state['fields'] = np.stack([A, P, Cc])
        dA, dP, dC, sigma, work_rate, synth_rate, leak_rate = rates(
            A, P, Cc, p, aff, coupling, p['gamma'])
        dt = p['dt']
        pres = _droplet_present(A, thresh)
        if t > last_quarter:
            present.append(pres)
            # repair flux: synthesis inside the (recovering) individual, post-pulse
            mask = A > thresh
            repaired += float(synth_rate[mask].sum()) * dt if mask.any() else 0.0
        yield np.stack([A, P, Cc]), dict(
            global_time=t * dt, dissipation=float(sigma.min()),
            enclosed=float(pres), amphiphile=float(A.mean()),
            drive=aff), dict(present=present, repaired=repaired)
        if t < steps:
            sim.run(1)


def run(arm, seed, core=None, **over):
    if core is None:
        core = allocate_core()
        core.register_link('Closed', Closed)
    min_sigma = np.inf
    acc = None
    for _f, obs, acc in trajectory(arm, seed, core, **over):
        min_sigma = min(min_sigma, obs['dissipation'])
    p = {**DEFAULTS, **over}
    n = int(p['n'])
    window = (int(p['steps']) - 3 * int(p['steps']) // 4) * p['dt']
    present = acc['present']
    recovered = 1 if present and all(present) else 0
    return dict(
        arm=arm, seed=seed,
        dissipation=min_sigma,
        recovered=recovered,
        repair_flux=float(acc['repaired'] / (window * n * n)),
    )


if __name__ == '__main__':
    core = allocate_core()
    core.register_link('Closed', Closed)
    for arm in ('no_pulse', 'short', 'long'):
        r = run(arm, 11, core=core)
        print(f"{arm:9s} sig={r['dissipation']:+.2e} recovered={r['recovered']} "
              f"repair={r['repair_flux']:.4f}")
