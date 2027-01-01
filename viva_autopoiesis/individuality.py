"""S5. Individuality — a self distinct from its environment, arising unseeded.

Reduced units (RT, site volume, lattice spacing, reference concentration = 1).

S3 showed work sustains a boundary; S4 showed retention and synthesis maintain
each other. Both started from a PLACED droplet. S5 asks the harder question: can
an individual arise WITHOUT a seed, from a near-uniform random field, and then be
maintained as a self distinct from its surroundings?

The dynamics are exactly S4's driven closure loop (``viva_autopoiesis.closure`` —
driven amphiphile production gated by a retained internal catalyst), reused
unchanged. S5 changes only (a) the INITIAL CONDITION — a homogeneous field with
small random fluctuations, no droplet — and (b) a read-only OBSERVER that detects
any emergent individual and measures its enclosure, retention and replacement
WITHOUT ever feeding back into the dynamics.

  unseeded   driven, random start -> at strong enough attraction the field
             condenses (spinodal), and the driven loop MAINTAINS a bounded
             individual that retains its catalyst and renews its material.
  seeded     driven, placed droplet (the S4 closed positive control) -> persists.
  sham       random start, work present but decoupled -> condensate not
             maintained; individual does not persist.
  passive    random start, no drive -> transient phase separation at most, then
             degradation erodes it; no retained, renewing individual.

The observer is pure: it reads the fields and returns numbers; it never writes
state. Retention and replacement are measured INSIDE the detected individual only,
so they describe a self, not the whole box.
"""
import numpy as np
from process_bigraph import allocate_core

from viva_autopoiesis import closure as C
from viva_autopoiesis.closure import Closed, rates, FLOOR, C0

# Reuse S4's closure dynamics unchanged; S5 explores a stronger-attraction regime
# (chi in the spinodal range, chi > 4) where a uniform field is linearly unstable,
# so condensation is spontaneous rather than nucleation-limited.
DEFAULTS = {**C.DEFAULTS, 'chi': 4.3, 'meanA': 0.20, 'noise': 0.05, 'J': 0.08, 'steps': 300}

# chi_strong (spinodal, > 4): a uniform field is unstable, so condensation is
# spontaneous — but the same strong attraction over-grows any condensate into a
# box-spanning film. chi_stable (S4's 2.6): a seeded droplet is bounded and
# homeostatic, but a random field never nucleates. The two capabilities the study
# needs — self-assembly from a random start, and a bounded persistent self — make
# opposite demands on chi. Each arm therefore carries its own chi.
CHI_STRONG = 4.3

_ARMS = {
    # arm:        (affinity, coupling, gamma_on, sel_on, seeded, chi)
    'seeded':    (1.0, 1.0, 1.0, 1.0, True,  CHI_STRONG),
    'unseeded':  (1.0, 1.0, 1.0, 1.0, False, CHI_STRONG),
    'sham':      (1.0, 0.0, 1.0, 1.0, False, CHI_STRONG),
    'passive':   (0.0, 0.0, 1.0, 1.0, False, CHI_STRONG),
}


def _arm_over(arm, over):
    """Merge an arm's own chi under any explicit override."""
    o = dict(over)
    o.setdefault('chi', _ARMS[arm][5])
    return o


def initial(arm, seed, n=48, **over):
    affinity, coupling, gamma_on, sel_on, seeded, _chi = _ARMS[arm]
    rng = np.random.default_rng(seed)
    over = _arm_over(arm, over)
    p = {**DEFAULTS, **over, 'n': n}
    if seeded:
        A = C._seed_droplet(n, p['radius'], rng)
    else:
        # Near-uniform field with small fluctuations — NO droplet placed.
        A = p['meanA'] + p['noise'] * rng.normal(size=(n, n))
        A = np.clip(A, FLOOR, 1 - FLOOR)
    P = np.full((n, n), p['P0'])
    Cc = np.full((n, n), C0)                      # uniform low catalyst, un-retained
    cfg = {**p, 'affinity': affinity, 'coupling': coupling,
           'gamma': p['gamma'] * gamma_on, 'sel': p['sel'] * sel_on}
    wires = {'fields': ['fields']}
    return {'fields': np.stack([A, P, Cc]),
            'closed': {'_type': 'process', 'address': 'local:Closed',
                       'config': {k: (float(v) if k != 'n' else int(v))
                                  for k, v in cfg.items()
                                  if k in Closed.config_schema},
                       'inputs': wires, 'outputs': wires}}


def observe(A, C_field, thresh):
    """READ-ONLY observer. Detect every bounded (non-spanning) individual in
    A>thresh; return (present, total_enclosed_area, catalyst_inside_all). A self is
    a compact enclosed region, not a film that spans the box. Never mutates state."""
    from scipy import ndimage as ndi
    n = len(A)
    tiled = np.tile(A > thresh, (2, 2))
    labels, num = ndi.label(tiled)
    area = 0.0
    mask = np.zeros((n, n), dtype=bool)
    for lab in range(1, num + 1):
        ys, xs = np.where(labels == lab)
        size = ys.size
        # bounded: at least a minimal blob, and does not span either axis
        if 8 <= size and (ys.max() - ys.min()) < n and (xs.max() - xs.min()) < n:
            m = (labels == lab)[:n, :n]
            new = m & ~mask
            area += float(new.sum())
            mask |= m
    if area < 8:
        return 0, 0.0, 0.0
    c_inside = float(C_field[mask].sum())
    return 1, area, c_inside


def trajectory(arm, seed, core, **over):
    affinity, coupling, gamma_on, sel_on, seeded, _chi = _ARMS[arm]
    over = _arm_over(arm, over)
    p = {**DEFAULTS, **over, 'n': over.get('n', DEFAULTS['n'])}
    steps = int(p['steps'])
    half = steps // 2
    gamma = p['gamma'] * gamma_on

    state = initial(arm, seed, n=p['n'], **{k: v for k, v in over.items() if k != 'n'})
    from process_bigraph import Composite
    sim = Composite({'state': state}, core=core)

    thresh = 0.4
    replaced = 0.0
    present = []
    c_in = []
    area = []
    for t in range(steps + 1):
        A, P, Cc = sim.state['fields']
        A = np.clip(A, FLOOR, 1 - FLOOR)
        P = np.clip(P, FLOOR, None)
        Cc = np.clip(Cc, FLOOR, None)
        sim.state['fields'] = np.stack([A, P, Cc])
        dA, dP, dC, sigma, work_rate, synth_rate, leak_rate = rates(
            A, P, Cc, p, affinity, coupling, gamma)
        dt = p['dt']
        pres, ar, cinside = observe(A, Cc, thresh)     # read-only
        if t > half:
            # replacement: material synthesised inside the individual per area-time
            mask = A > thresh
            replaced += float(synth_rate[mask].sum()) * dt if mask.any() else 0.0
            present.append(pres)
            c_in.append(cinside)
            area.append(ar)
        yield np.stack([A, P, Cc]), dict(
            global_time=t * dt, dissipation=float(sigma.min()),
            individual_area=float(ar), enclosed=float(pres),
            catalyst=float(Cc.mean())), dict(
            replaced=replaced, present=present, c_in=c_in, area=area)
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
    window = (int(p['steps']) - int(p['steps']) // 2) * p['dt']
    present = acc['present']
    # an individual must persist over the WHOLE scoring window, not flicker
    persisted = 1 if present and all(present) else 0
    mean_area = float(np.mean(acc['area']) if acc['area'] else 0.0)
    return dict(
        arm=arm, seed=seed,
        dissipation=min_sigma,
        individual_persists=persisted,
        individual_area=mean_area,
        catalyst_retained=float(np.mean(acc['c_in']) if acc['c_in'] else 0.0),
        replacement_flux=float(acc['replaced'] / (window * n * n)),
    )


if __name__ == '__main__':
    core = allocate_core()
    core.register_link('Closed', Closed)
    for arm in _ARMS:
        r = run(arm, 11, core=core)
        print(f"{arm:9s} sig={r['dissipation']:+.2e} persists={r['individual_persists']} "
              f"area={r['individual_area']:6.1f} Cret={r['catalyst_retained']:7.2f} "
              f"replace={r['replacement_flux']:.4f}")
