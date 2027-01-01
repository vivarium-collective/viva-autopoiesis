"""S3. Driven amphiphile production and turnover.

Reduced units (RT, site volume, lattice spacing, reference concentration = 1).

A seeded amphiphile droplet must be actively MAINTAINED: the amphiphile A is a
volume fraction on a lattice (Flory-Huggins lattice gas, phase-separating for
chi > 2), degraded continuously to a waste sink (A -> W), and re-synthesised from
a buffered fuel P by a templated, reservoir-driven reaction (P -> A) whose rate is
catalysed by A itself — the boundary catalyses its own production (the autopoietic
core). A reservoir affinity ``a`` drives that synthesis and does chemical work.

  driven    the drive replaces what degradation removes -> droplet persists,
            high throughput turnover.
  sham      affinity present but decoupled (coupling 0): work is done on a futile
            cycle, none of it reaches production -> droplet erodes like passive.
  withdrawn driven until withdraw_at, then affinity -> 0 -> droplet dissolves.
  passive   no drive -> droplet erodes.

Every reaction rate follows chemical potentials — ``v = k*(exp(mu_from) -
exp(mu_to))`` with a strictly positive kinetic prefactor — so entropy production
``sigma = v*(mu_from - mu_to)`` is non-negative BY CONSTRUCTION (the second-law-
safe form S1 uses). Thresholds on sigma test the implementation, not assume it.
"""
import numpy as np
from process_bigraph import Process, Composite, allocate_core

FLOOR = 1e-6           # keep A in (FLOOR, 1-FLOOR) and P > FLOOR
MU_W = -4.0           # waste chemical potential (A -> W is downhill)
A0 = 0.05             # minimal (untemplated) production prefactor


def _lap(c, axis):
    return np.roll(c, -1, axis) + np.roll(c, 1, axis) - 2 * c


def potentials(A, P, p):
    """Flory-Huggins lattice-gas potential for the amphiphile volume fraction A
    (excluded volume via log(A/(1-A)); attractive self-term -chi*A; gradient
    penalty g -> line tension). P is an ideal buffered fuel."""
    muA = np.log(A / (1.0 - A)) - p['chi'] * A
    for axis in (0, 1):
        muA -= p['g'] * _lap(A, axis)
    muP = np.log(P)
    return muA, muP


def rates(A, P, p, affinity, coupling):
    """Return (dA, dP, sigma, work_rate, turnover_rate) for the current fields."""
    if not (np.all(np.isfinite(A)) and np.all(np.isfinite(P))):
        raise ValueError('Non-finite state: reduce dt')
    muA, muP = potentials(A, P, p)
    drive = coupling * affinity

    # Templated, driven production P -> A (rate catalysed by A: self-production).
    templ = A0 + A
    v1 = p['k1'] * templ * (np.exp(muP + drive) - np.exp(muA))
    sig1 = v1 * ((muP + drive) - muA)                 # >= 0 (templ > 0)

    # Degradation A -> W: continuous turnover.
    v2 = p['k2'] * (np.exp(muA) - np.exp(MU_W))
    sig2 = v2 * (muA - MU_W)                          # >= 0

    # Fuel supply: a CONSTANT influx J (zeroth order) with a small first-order
    # leak, and fuel that diffuses freely. A fixed influx caps total production,
    # so the driven membrane has a homeostatic set-point size (mass ~ J/k2) and
    # does not grow without bound. A futile cycle the drive always acts on means
    # WORK is done and dissipated even when decoupled from production (sham).
    leak = p['kleak'] * P
    dP_diff = np.zeros_like(P)
    for axis in (0, 1):
        dP_diff += p['Dp'] * _lap(P, axis)
    futile = affinity * p['kf'] * P                   # dissipated drive work, >= 0

    # Diffusion of A down its potential gradient (second-law-safe flux form).
    dA_diff = np.zeros_like(A)
    sig_diff = np.zeros_like(A)
    for axis in (0, 1):
        dmu = np.roll(muA, -1, axis) - muA
        mob = p['D'] * 0.5 * (A * (1 - A) + np.roll(A * (1 - A), -1, axis))
        flux = -mob * dmu
        dA_diff += np.roll(flux, 1, axis) - flux
        sig_diff += -(flux * dmu)                      # >= 0

    dA = v1 - v2 + dA_diff
    dP = -v1 + p['J'] - leak + dP_diff
    sigma = sig1 + sig2 + sig_diff + futile            # >= 0 everywhere
    work_rate = np.maximum(drive * v1, 0.0) + futile   # reservoir work input
    turnover_rate = np.maximum(v2, 0.0)                # A destroyed -> must be remade
    return dA, dP, sigma, work_rate, turnover_rate


class Driven(Process):
    config_schema = {k: 'float' for k in
                     ['k1', 'k2', 'J', 'kleak', 'Dp', 'kf', 'chi', 'g', 'D',
                      'P0', 'dt', 'affinity', 'coupling']}
    config_schema['n'] = 'integer'

    def inputs(self):
        n = self.config['n']
        return {'fields': f'array[(2|{n}|{n}),float]'}

    outputs = inputs

    def update(self, state, interval):
        A, P = state['fields']
        dA, dP, *_ = rates(A, P, self.config,
                           self.config['affinity'], self.config['coupling'])
        step = interval * self.config['dt']
        return {'fields': np.stack([dA, dP]) * step}


_ARMS = {
    # arm:        (affinity, coupling, withdraw_fraction)
    'driven':    (1.0, 1.0, 1.0),
    'withdrawn': (1.0, 1.0, 0.33),
    'sham':      (1.0, 0.0, 1.0),
    'passive':   (0.0, 0.0, 1.0),
}

DEFAULTS = dict(k1=0.18, k2=0.4, J=0.06, kleak=0.05, Dp=0.3, kf=0.05,
                chi=2.6, g=0.8, D=0.6, P0=1.0, dt=0.04, n=48, steps=240,
                radius=0.22)


def _seed_droplet(n, radius, rng):
    """A condensed amphiphile droplet (high A disk) in a dilute background."""
    yy, xx = np.mgrid[0:n, 0:n] - (n - 1) / 2.0
    r = np.sqrt(xx**2 + yy**2) / n
    A = np.where(r < radius, 0.82, 0.05)
    A += 0.01 * rng.normal(size=(n, n))
    return np.clip(A, FLOOR, 1 - FLOOR)


def initial(arm, seed, n=48, **over):
    affinity, coupling, _wf = _ARMS[arm]
    rng = np.random.default_rng(seed)
    p = {**DEFAULTS, **over, 'n': n}
    A = _seed_droplet(n, p['radius'], rng)
    P = np.full((n, n), p['P0'])
    cfg = {**p, 'affinity': affinity, 'coupling': coupling}
    wires = {'fields': ['fields']}
    return {'fields': np.stack([A, P]),
            'driven': {'_type': 'process', 'address': 'local:Driven',
                       'config': {k: (float(v) if k != 'n' else int(v))
                                  for k, v in cfg.items()
                                  if k in Driven.config_schema},
                       'inputs': wires, 'outputs': wires}}


def _droplet_present(A, thresh):
    """1 if a non-spanning connected region of A>thresh persists (a bounded
    droplet, not a dissolved film or a wall that has filled the box)."""
    from scipy import ndimage as ndi
    n = len(A)
    tiled = np.tile(A > thresh, (2, 2))
    labels, num = ndi.label(tiled)
    for lab in range(1, num + 1):
        ys, xs = np.where(labels == lab)
        size = ys.size
        if 8 <= size <= n * n and (ys.max() - ys.min()) < n and (xs.max() - xs.min()) < n:
            return 1
    return 0


def trajectory(arm, seed, core, **over):
    """Integrate one arm, yielding (fields, observables, accumulators) per step."""
    affinity0, coupling, wf = _ARMS[arm]
    p = {**DEFAULTS, **over, 'n': over.get('n', DEFAULTS['n'])}
    steps = int(p['steps'])
    withdraw_step = int(round(wf * steps))
    half = steps // 2

    state = initial(arm, seed, n=p['n'], **{k: v for k, v in over.items() if k != 'n'})
    node = state['driven']
    sim = Composite({'state': state}, core=core)

    work = 0.0
    replaced = 0.0
    thresh = 0.4
    persist = []
    for t in range(steps + 1):
        A, P = sim.state['fields']
        A = np.clip(A, FLOOR, 1 - FLOOR)
        P = np.clip(P, FLOOR, None)
        if arm == 'withdrawn' and t == withdraw_step:
            # Rebuild the Composite with the drive OFF — mutating the state dict's
            # config does not reach the already-instantiated process, so the
            # integrator must be reconstructed for the withdrawal to take effect.
            node = {**node, 'config': {**node['config'], 'affinity': 0.0}}
            sim = Composite({'state': {'fields': np.stack([A, P]), 'driven': node}},
                            core=core)
        else:
            sim.state['fields'] = np.stack([A, P])
        aff = affinity0 if t < withdraw_step else 0.0
        dA, dP, sigma, work_rate, turn_rate = rates(A, P, p, aff, coupling)
        dt = p['dt']
        work += float(work_rate.sum()) * dt
        if t > half:
            replaced += float(turn_rate.sum()) * dt
            persist.append(_droplet_present(A, thresh))
        yield np.stack([A, P]), dict(
            global_time=t * dt, input_work=work,
            dissipation=float(sigma.min()),
            droplet_fraction=float((A > thresh).mean()),
            amphiphile=float(A.mean())), dict(
            work=work, replaced=replaced, persist=persist,
            dropA=float(A[A > thresh].sum()))
        if t < steps:
            sim.run(1)


def run(arm, seed, core=None, **over):
    """Run one arm; return the terminal per-arm observable summary."""
    if core is None:
        core = allocate_core()
        core.register_link('Driven', Driven)
    min_sigma = np.inf
    acc = None
    for _f, obs, acc in trajectory(arm, seed, core, **over):
        min_sigma = min(min_sigma, obs['dissipation'])
    p = {**DEFAULTS, **over}
    n = int(p['n'])
    window = (int(p['steps']) - int(p['steps']) // 2) * p['dt']
    # replacement_flux: absolute boundary material replaced per unit area-time
    # over the second half (NOT normalised by standing A — fractional turnover of
    # first-order decay is constant; absolute throughput is the autopoietic signal).
    replacement_flux = acc['replaced'] / (window * n * n)
    persist = acc['persist']
    return dict(
        arm=arm, seed=seed,
        input_work=acc['work'],
        dissipation=min_sigma,
        replacement_flux=float(replacement_flux),
        boundary_persistence=1 if persist and all(persist) else 0,
        droplet_mass=acc['dropA'])


if __name__ == '__main__':
    core = allocate_core()
    core.register_link('Driven', Driven)
    for arm in ('passive', 'sham', 'driven', 'withdrawn'):
        r = run(arm, 11, core=core)
        print(f"{arm:9s} work={r['input_work']:9.2f} min_sigma={r['dissipation']:+.2e} "
              f"replace={r['replacement_flux']:.4f} boundary={r['boundary_persistence']} "
              f"mass={r['droplet_mass']:7.1f}")
