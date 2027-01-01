"""S4. Operational closure — retention and synthesis maintain each other.

Reduced units (RT, site volume, lattice spacing, reference concentration = 1).

S3 showed a driven amphiphile droplet persists through turnover. S4 asks the
autopoietic question directly: are the two capabilities that keep it alive —
SELECTIVE RETENTION and molecular SYNTHESIS — mutually dependent? The model adds
an internal catalyst C to the S3 substrate and wires a reciprocal loop:

  * SYNTHESIS  boundary material A is produced from fuel P, catalysed by the
               internal species C (gamma): A needs C.
  * RETENTION  C is produced only where A is condensed, and is lost to an
               external sink at a rate that the boundary SUPPRESSES — the
               condensed amphiphile holds the catalyst in (retention(A) high
               where A high): C needs A, and A retains C.

So A needs C (to be synthesised) and C needs A (to be produced AND retained).
Break either link and the other's regeneration should fall:

  closed            both links intact -> droplet persists, C retained, high synthesis.
  retention_broken  the boundary no longer holds C (retention floored) -> C leaks,
                    synthesis of A starves, droplet erodes.
  synthesis_broken  C no longer catalyses A (gamma 0) -> A not replaced, boundary
                    erodes, retention of C collapses with it.
  sham              drive present but decoupled (coupling 0): futile work, no
                    production -> erodes like passive.
  passive           no drive -> erodes.

Every reaction rate follows chemical potentials — ``v = k*(exp(mu_from) -
exp(mu_to))`` with a strictly positive kinetic prefactor — so entropy production
``sigma = v*(mu_from - mu_to)`` is non-negative BY CONSTRUCTION (the second-law-
safe form S1/S3 use). Thresholds on sigma test the implementation, not assume it.
"""
import numpy as np
from process_bigraph import Process, Composite, allocate_core

FLOOR = 1e-6           # keep A in (FLOOR, 1-FLOOR); P, C > FLOOR
MU_W = -4.0           # waste chemical potential (A -> W is downhill)
A0 = 0.05             # minimal (untemplated) amphiphile production prefactor
C0 = 0.02             # minimal (un-retained) catalyst floor producible anywhere
FLOORG = 0.04          # residual synthesis gate when catalyst is absent


def _lap(c, axis):
    return np.roll(c, -1, axis) + np.roll(c, 1, axis) - 2 * c


def potentials(A, P, C, p):
    """Flory-Huggins lattice-gas potential for the amphiphile volume fraction A
    (excluded volume via log(A/(1-A)); attractive self-term -chi*A; gradient
    penalty g -> line tension). P fuel and C catalyst are ideal species."""
    muA = np.log(A / (1.0 - A)) - p['chi'] * A
    for axis in (0, 1):
        muA -= p['g'] * _lap(A, axis)
    return muA, np.log(P), np.log(C)


def retention(A, p):
    """Boundary selectivity: the condensed amphiphile suppresses catalyst loss.
    Returns a factor in (r_floor, 1]; near 1 where A is dilute (C leaks freely),
    small where A is condensed (C held in). ``sel`` 0 disables retention."""
    return 1.0 - p['sel'] * A


def rates(A, P, C, p, affinity, coupling, gamma):
    """Return (dA, dP, dC, sigma, work_rate, synth_rate, leak_rate)."""
    if not all(np.all(np.isfinite(x)) for x in (A, P, C)):
        raise ValueError('Non-finite state: reduce dt')
    muA, muP, muC = potentials(A, P, C, p)
    drive = coupling * affinity

    # SYNTHESIS  P -> A, self-templated (A0 + A, the S3 homeostatic core) but GATED
    # by the internal catalyst C: the gate is a saturating Michaelis-Menten factor
    # so production is bounded (no autocatalytic runaway) yet genuinely requires C.
    # gamma is the closure gain; synthesis_broken sets gamma 0 -> gate floors at
    # FLOORG and boundary material stops being made. A needs C.
    gate = FLOORG + gamma * (C / (p['Kc'] + C))
    templ = (A0 + A) * gate
    v1 = p['k1'] * templ * (np.exp(muP + drive) - np.exp(muA))
    sig1 = v1 * ((muP + drive) - muA)                 # >= 0 (templ > 0)

    # CATALYST production  P -> C, happens only where A is condensed (C needs A as
    # its scaffold) and is itself reservoir-driven.
    vC = p['kc'] * (A0 + A) * (np.exp(muP + drive) - np.exp(muC))
    sigC = vC * ((muP + drive) - muC)                 # >= 0

    # Degradation A -> W: continuous turnover (the boundary must be remade).
    v2 = p['k2'] * (np.exp(muA) - np.exp(MU_W))
    sig2 = v2 * (muA - MU_W)                           # >= 0

    # RETENTION  catalyst C is lost to an external sink (mu = MU_W) at a rate the
    # boundary suppresses: leak ~ retention(A) * (C - floor). Break retention
    # (sel 0) and C leaks everywhere regardless of the boundary.
    ret = np.clip(retention(A, p), p['r_floor'], 1.0)
    vL = p['kl'] * ret * (np.exp(muC) - np.exp(MU_W))
    sigL = vL * (muC - MU_W)                           # >= 0

    # Fuel supply: constant influx J (zeroth order) + small first-order leak +
    # free diffusion -> homeostatic set-point size, as in S3.
    dP_diff = np.zeros_like(P)
    dC_diff = np.zeros_like(C)
    for axis in (0, 1):
        dP_diff += p['Dp'] * _lap(P, axis)
        dC_diff += p['Dc'] * _lap(C, axis)
    futile = affinity * p['kf'] * P                    # dissipated drive work, >= 0

    # Diffusion of A down its potential gradient (second-law-safe flux form).
    dA_diff = np.zeros_like(A)
    sig_diff = np.zeros_like(A)
    for axis in (0, 1):
        dmu = np.roll(muA, -1, axis) - muA
        mob = p['D'] * 0.5 * (A * (1 - A) + np.roll(A * (1 - A), -1, axis))
        flux = -mob * dmu
        dA_diff += np.roll(flux, 1, axis) - flux
        sig_diff += -(flux * dmu)                       # >= 0

    dA = v1 - v2 + dA_diff
    dC = vC - vL + dC_diff
    dP = -v1 - vC + p['J'] - p['kleak'] * P + dP_diff
    sigma = sig1 + sigC + sig2 + sigL + sig_diff + futile   # >= 0 everywhere
    work_rate = np.maximum(drive * (v1 + vC), 0.0) + futile  # reservoir work input
    synth_rate = np.maximum(v1, 0.0)                   # new boundary material made
    leak_rate = np.maximum(vL, 0.0)                    # catalyst lost past boundary
    return dA, dP, dC, sigma, work_rate, synth_rate, leak_rate


class Closed(Process):
    config_schema = {k: 'float' for k in
                     ['k1', 'k2', 'kc', 'kl', 'J', 'kleak', 'Dp', 'Dc', 'kf',
                      'chi', 'g', 'D', 'P0', 'C0i', 'dt', 'sel', 'r_floor',
                      'Kc', 'affinity', 'coupling', 'gamma']}
    config_schema['n'] = 'integer'

    def inputs(self):
        n = self.config['n']
        return {'fields': f'array[(3|{n}|{n}),float]'}

    outputs = inputs

    def update(self, state, interval):
        A, P, C = state['fields']
        dA, dP, dC, *_ = rates(A, P, C, self.config, self.config['affinity'],
                               self.config['coupling'], self.config['gamma'])
        step = interval * self.config['dt']
        return {'fields': np.stack([dA, dP, dC]) * step}


_ARMS = {
    # arm:               (affinity, coupling, gamma_on, sel_on)
    'closed':            (1.0, 1.0, 1.0, 1.0),
    'retention_broken':  (1.0, 1.0, 1.0, 0.0),
    'synthesis_broken':  (1.0, 1.0, 0.0, 1.0),
    'sham':              (1.0, 0.0, 1.0, 1.0),
    'passive':           (0.0, 0.0, 1.0, 1.0),
}

DEFAULTS = dict(k1=0.65, k2=0.4, kc=0.45, kl=0.25, J=0.10, kleak=0.05,
                Dp=0.3, Dc=0.03, kf=0.05, chi=2.6, g=0.8, D=0.6,
                P0=1.0, C0i=0.3, dt=0.04, sel=1.2, r_floor=0.05,
                Kc=0.5, gamma=1.0, n=48, steps=240, radius=0.22)


def _seed_droplet(n, radius, rng):
    yy, xx = np.mgrid[0:n, 0:n] - (n - 1) / 2.0
    r = np.sqrt(xx**2 + yy**2) / n
    A = np.where(r < radius, 0.82, 0.05)
    A += 0.01 * rng.normal(size=(n, n))
    return np.clip(A, FLOOR, 1 - FLOOR)


def initial(arm, seed, n=48, **over):
    affinity, coupling, gamma_on, sel_on = _ARMS[arm]
    rng = np.random.default_rng(seed)
    p = {**DEFAULTS, **over, 'n': n}
    A = _seed_droplet(n, p['radius'], rng)
    P = np.full((n, n), p['P0'])
    C = np.where(A > 0.4, p['C0i'], C0)          # catalyst seeded inside the droplet
    cfg = {**p, 'affinity': affinity, 'coupling': coupling,
           'gamma': p['gamma'] * gamma_on, 'sel': p['sel'] * sel_on}
    wires = {'fields': ['fields']}
    return {'fields': np.stack([A, P, C]),
            'closed': {'_type': 'process', 'address': 'local:Closed',
                       'config': {k: (float(v) if k != 'n' else int(v))
                                  for k, v in cfg.items()
                                  if k in Closed.config_schema},
                       'inputs': wires, 'outputs': wires}}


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
    affinity, coupling, gamma_on, sel_on = _ARMS[arm]
    p = {**DEFAULTS, **over, 'n': over.get('n', DEFAULTS['n'])}
    steps = int(p['steps'])
    half = steps // 2
    gamma = p['gamma'] * gamma_on

    state = initial(arm, seed, n=p['n'], **{k: v for k, v in over.items() if k != 'n'})
    sim = Composite({'state': state}, core=core)

    work = synth = leaked = 0.0
    thresh = 0.4
    persist = []
    c_in = []
    for t in range(steps + 1):
        A, P, C = sim.state['fields']
        A = np.clip(A, FLOOR, 1 - FLOOR)
        P = np.clip(P, FLOOR, None)
        C = np.clip(C, FLOOR, None)
        sim.state['fields'] = np.stack([A, P, C])
        dA, dP, dC, sigma, work_rate, synth_rate, leak_rate = rates(
            A, P, C, p, affinity, coupling, gamma)
        dt = p['dt']
        work += float(work_rate.sum()) * dt
        if t > half:
            synth += float(synth_rate.sum()) * dt
            leaked += float(leak_rate.sum()) * dt
            persist.append(_droplet_present(A, thresh))
            # catalyst retained INSIDE the boundary (where A is condensed)
            inside = A > thresh
            c_in.append(float(C[inside].sum()) if inside.any() else 0.0)
        yield np.stack([A, P, C]), dict(
            global_time=t * dt, input_work=work,
            dissipation=float(sigma.min()),
            droplet_fraction=float((A > thresh).mean()),
            catalyst=float(C.mean()), amphiphile=float(A.mean())), dict(
            work=work, synth=synth, leaked=leaked, persist=persist,
            c_in=c_in, dropA=float(A[A > thresh].sum()))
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
    area_time = window * n * n
    persist = acc['persist']
    c_in = acc['c_in']
    return dict(
        arm=arm, seed=seed,
        input_work=acc['work'],
        dissipation=min_sigma,
        synthesis_flux=float(acc['synth'] / area_time),
        catalyst_retained=float(np.mean(c_in) if c_in else 0.0),
        leak_flux=float(acc['leaked'] / area_time),
        boundary_persistence=1 if persist and all(persist) else 0,
        droplet_mass=acc['dropA'])


if __name__ == '__main__':
    core = allocate_core()
    core.register_link('Closed', Closed)
    for arm in _ARMS:
        r = run(arm, 11, core=core)
        print(f"{arm:18s} work={r['input_work']:8.1f} sig={r['dissipation']:+.2e} "
              f"synth={r['synthesis_flux']:.4f} Cret={r['catalyst_retained']:7.2f} "
              f"leak={r['leak_flux']:.4f} bound={r['boundary_persistence']} "
              f"mass={r['droplet_mass']:6.1f}")
