# Viva Autopoiesis

**Starting from dispersed molecules, with fuel as the only drive, when does a membrane form, enclose an inside, and keep rebuilding itself from components made inside it?**

This is a [Vivarium](https://vivarium-collective.github.io/) research workspace that
attacks that question computationally, one pre-registered study at a time. Each study
wraps a real solver as a typed process-bigraph model, commits its prediction, thresholds,
units, seeds and controls *before* it runs, and is graded by the
[Discovery Engine](https://github.com/vivarium-collective/viva-discovery-engine) against
those frozen criteria. Negative results are kept, not discarded — most results here are
negative, and that is the point.

> **Status (2 January 2027).** The goal is now one membrane-enclosed individual that meets four
> requirements together: an inside, continual self-construction, thermodynamic realism and
> emergence. No study meets it yet. The earlier S-series is kept as background; a post-hoc audit
> corrected the findings of S2b, S2c and S3-S6 (see the table). The M-series carries the new goal.

---

## The question, made precise

An **autopoietic** system is a network of processes that produces the very components
that produce the network — a cell makes the boundary that contains the chemistry that
makes the boundary. Its identity is **precarious** (it dissipates without continuous
self-production), **self-produced** (the boundary is a product, not an imposed label),
and **operationally closed** (everything the network needs, it makes, except nutrients
and energy).

The investigation asks whether such an identity can *emerge from the molecular domain*
rather than being supplied by the simulation. It is structured as a spine of studies,
each isolating one necessary capability and testing it adversarially against sham and
passive controls.

## The study spine

### M-series: a membrane that makes itself

| Study | Question | Status |
|---|---|---|
| **m1** Membrane | Is the membrane closed, fluid and able to hold an inside? Does it form from a dispersed start? | see `studies/m1-membrane` |
| **m3** Turnover | Do the reactions balance without drive? Does a vesicle survive when its lipid is made outside it? | see `studies/m3-turnover` |
| **m4** Closure | With a finite fuel feed, does the vesicle set and hold its own size from both sides? | running, 2 of 9 runs done |
| **m5** Precarious | Fuel withdrawn, then returned: is there a point of no return? | designed, needs m4 |
| **m6** Closing | How large must a sheet be to close by itself? | designed, not run |
| **m7** Genesis | From dispersed parts to a self-making vesicle | designed, needs m4 and m6 |
| **m8** Ledger | Balance at zero drive, and the cost of holding together | graded, see `studies/m8-ledger` |

Retention (once planned as m2) is tested inside m1.

### S-series: background

Grades are unchanged: each study passed or failed its own tests as written. The last column says
what the evidence supports after the audit.

| Study | Grade | What it supports |
|---|---|---|
| **S1** Equilibrium | pass | Transport and reaction numerics respect the free-energy balance |
| **S2** Assembly | pass | A pattern-forming field makes solvent pockets; not evidence of a bilayer |
| **S2b** Vesicles | fail | Placed rings persist and arcs can close. The random start was below the spinodal with no noise, so it could not have formed a shell |
| **S2c** Polar | fail | Inconclusive: structure is at the scale of one grid cell |
| **S2d-S2f** Particles | fail | Networks and fragments, no isolated shell |
| **S2g** Reference | fail | 2D ring is unstable at baseline and holds only when cold |
| **S3** Driving | pass | Drive delays a droplet's loss; it is gone 17 steps after scoring ends |
| **S4** Closure | pass | The intact loop outlasts the broken ones but also dissolves; retention is an imposed rule |
| **S5** Individuality | fail | No bounded individual from a random field |
| **S6** Disintegration | pass | Not a test of repair: the unperturbed control also dissolves |
| **S7** Adaptation | parked | Needs an individual that survives unstressed |

Audit data: [`workspace/reports/audit/horizon.csv`](workspace/reports/audit/horizon.csv), from
`python -m viva_autopoiesis.audit_horizon`. Per-release detail is in [`CHANGELOG.md`](CHANGELOG.md).

## What's in here

```
viva_autopoiesis/        the package: process-bigraph composites + C++ MD kernels + graders
workspace/
  investigations/autopoiesis/   investigation.yaml (question, hypothesis, model versions, cycle state)
    studies/s1…s2g/             per-study design.yaml · study.yaml · protocol.md · stores/ · verdict.json
  references/catalog.yaml        cited sources (not observations generated here)
  reports/                       engine frontier, evaluation, per-study before-snapshots, S1 check CSV
docs/                    overview · roadmap · how to reproduce · architecture
scripts/                 serve the dashboard · build kernels · run checks · publish
tests/                   smoke tests over the committed evidence
```

The molecular dynamics runs on small **C++17** kernels (`*.cpp`, BAOAB / rigid-body
integrators) compiled at run time and driven from Python process-bigraph steps. All
units are **reduced and dimensionless** — there is no cell, membrane or experimental
calibration yet.

## Quick start

```bash
uv sync --locked --python 3.12

# reproduce the S1 reference benchmark (engine-graded, 24/24)
uv run --locked python -m viva_autopoiesis.equilibrium

# the engine's readout of what to do next
uv run --locked python -m discovery_engine.discover status autopoiesis
uv run --locked python -m discovery_engine.discover crank autopoiesis
```

Open the interactive dashboard (browse every investigation + study):

```bash
bash scripts/serve.sh          # -> http://127.0.0.1:<port>
```

Reproducing a study from scratch, building a kernel, and re-grading are documented in
[`docs/reproduce.md`](docs/reproduce.md).

## Provenance & honesty

- For the M-series, arms, thresholds and seeds are committed **before** each graded run, and pilot
  seeds are not reused. Thresholds may be informed by pilots; each says so. S4-S6 were committed
  together with their results.
- Failed trials are preserved. Raw data is immutable under run-specific names.
- A verdict is never inferred from a successful command — only from engine grading of
  recorded evidence.
- Post-hoc and exploratory runs are marked as such and are **not** promoted to engine
  claims.

## License & citation

[Apache-2.0](LICENSE). If you use this work, see [`CITATION.cff`](CITATION.cff).
