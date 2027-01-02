"""S7. Adaptation — does prior stress improve survival on rechallenge?  (honest negative)

Reduced units (RT, site volume, lattice spacing, reference concentration = 1).

The last autopoietic question: is there MEMORY? Does surviving a conditioning
stress leave the individual internally better able to survive a later rechallenge
than a naive one — and does the conditioned ORDER beat an order-shuffled matched
history? Dynamics = S4's driven closure loop, reused unchanged; new are a
fixed-timeline two-pulse drive schedule, a wash-out, and a read-only observer.

Fixed timeline (same slot times tA, tB for every arm; only the pulses differ):

  control       no pulses.
  naive         no conditioning at tA; a SEVERE rechallenge at tB.
  conditioned   a MILD pulse at tA, then the SAME severe rechallenge at tB.
  shuffled      the order-shuffled matched history: the SEVERE pulse at tA, the
                MILD one at tB. Same two pulses as conditioned, opposite order.

Just before the rechallenge the external fuel field is WASHED to the operating
level (P_OP), so any benefit must be INTERNAL (composition), not stored fuel.
Survival is the restricted-mean presence of the enclosure over a post-rechallenge
window; conditioning deaths (loss during the tA pulse) are censored. Rates follow
chemical potentials, so entropy production is non-negative throughout.

Result: conditioning leaves the internal state essentially unchanged (same density
and composition; only a transient size fluctuation), so prior stress does NOT
robustly improve rechallenge survival and does not beat the order-shuffled control.
An honest negative — the minimal driven-closure individual has no adaptive memory,
just as S5 showed it cannot individuate de novo.
"""
import numpy as np
from process_bigraph import allocate_core, Composite

from viva_autopoiesis import closure as C
from viva_autopoiesis.closure import Closed, rates, FLOOR

DEFAULTS = {**C.DEFAULTS, 'chi': 2.6, 'J': 0.14, 'steps': 560,
            'mild': 60, 'severe': 150}
TA = 60           # conditioning slot start
TB = 300          # rechallenge slot start (fixed for every arm)
WASH_BEFORE = 10  # wash-out this many steps before the rechallenge
P_OP = 0.3        # operating fuel level the wash resets to (NOT the reservoir P0)
SCORE_FROM = 470  # restricted-mean survival window [SCORE_FROM, steps]
THRESH = 0.4

# (pulse at tA, pulse at tB) as 'none' | 'mild' | 'severe'
_ARMS = {
    'control': ('none', 'none'),
    'naive': ('none', 'severe'),
    'conditioned': ('mild', 'severe'),
    'shuffled': ('severe', 'mild'),
}


def _withdrawn(arm, over):
    p = {**DEFAULTS, **over}
    dur = {'none': 0, 'mild': int(p['mild']), 'severe': int(p['severe'])}
    a, b = _ARMS[arm]
    w = set()
    if dur[a]:
        w |= set(range(TA, TA + dur[a]))
    if dur[b]:
        w |= set(range(TB, TB + dur[b]))
    cond_end = TA + dur[a]          # end of the conditioning pulse (for censoring)
    return w, cond_end


def initial(seed, n=48, **over):
    return C.initial('closed', seed, n=n,
                     **{**{'chi': DEFAULTS['chi'], 'J': DEFAULTS['J']}, **over})


def _droplet_present(A, thresh=THRESH):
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
    withdrawn, cond_end = _withdrawn(arm, over)
    wash = TB - WASH_BEFORE

    state = initial(seed, n=p['n'], **{k: v for k, v in over.items() if k != 'n'})
    node = state['closed']
    sim = Composite({'state': state}, core=core)
    prev_aff = 1.0

    present_window = []
    cond_survived = 1
    meanCin = 0.0
    for t in range(steps + 1):
        A, P, Cc = sim.state['fields']
        A = np.clip(A, FLOOR, 1 - FLOOR)
        P = np.clip(P, FLOOR, None)
        Cc = np.clip(Cc, FLOOR, None)
        if t == wash:
            # WASH-OUT: reset external fuel to the operating level, so any survival
            # advantage must come from the INTERNAL state (A, C), not stored fuel.
            P = np.full_like(P, P_OP)
        aff = 0.0 if t in withdrawn else 1.0
        if aff != prev_aff or t == wash:
            node = {**node, 'config': {**node['config'], 'affinity': aff}}
            sim = Composite({'state': {'fields': np.stack([A, P, Cc]), 'closed': node}},
                            core=core)
            prev_aff = aff
        else:
            sim.state['fields'] = np.stack([A, P, Cc])
        dA, dP, dC, sigma, work_rate, synth_rate, leak_rate = rates(
            A, P, Cc, p, aff, coupling, p['gamma'])
        pres = _droplet_present(A)
        if t == cond_end + 20:
            cond_survived = pres
        if t == TB - WASH_BEFORE - 1:            # internal composition just before rechallenge
            m = A > THRESH
            meanCin = float(Cc[m].mean()) if m.any() else 0.0
        if t >= SCORE_FROM:
            present_window.append(pres)
        yield np.stack([A, P, Cc]), dict(
            global_time=t * p['dt'], dissipation=float(sigma.min()),
            enclosed=float(pres), drive=aff), dict(
            present_window=present_window, cond_survived=cond_survived, meanCin=meanCin)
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
    pw = acc['present_window']
    rms = float(np.mean(pw)) if pw else 0.0   # restricted-mean survival in the window
    return dict(
        arm=arm, seed=seed,
        dissipation=min_sigma,
        restricted_mean_survival=rms,
        conditioning_survived=acc['cond_survived'],
        meanCin=acc['meanCin'],
    )


if __name__ == '__main__':
    core = allocate_core()
    core.register_link('Closed', Closed)
    for seed in (11, 23, 37):
        rs = {a: run(a, seed, core=core) for a in _ARMS}
        print(f"seed {seed}:")
        for a in _ARMS:
            r = rs[a]
            print(f"   {a:12s} RMS={r['restricted_mean_survival']:.3f} "
                  f"meanCin={r['meanCin']:.3f} condSurv={r['conditioning_survived']} "
                  f"sig={r['dissipation']:+.2e}")
        print(f"   -> prior_benefit(cond-naive)={rs['conditioned']['restricted_mean_survival']-rs['naive']['restricted_mean_survival']:+.3f}"
              f"  adapt_margin(cond-shuffled)={rs['conditioned']['restricted_mean_survival']-rs['shuffled']['restricted_mean_survival']:+.3f}")
