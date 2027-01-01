# Viva Autopoiesis

**When does driven molecular chemistry spontaneously form an *individual* — a bounded system that renews itself through turnover and adapts to a changing world?**

This is a [Vivarium](https://vivarium-collective.github.io/) research workspace that
attacks that question computationally, one pre-registered study at a time. Each study
wraps a real solver as a typed process-bigraph model, commits its prediction, thresholds,
units, seeds and controls *before* it runs, and is graded by the
[Discovery Engine](https://github.com/vivarium-collective/viva-discovery-engine) against
those frozen criteria. Negative results are kept, not discarded — most results here are
negative, and that is the point.

> **Status (v0.3.6):** S1 supported; S2 assembly passed its narrow gate; S2b–S2g are
> honest negatives (no spontaneous vesicle nucleation, no sustained isolated shell yet).
> **S3 — driven, far-from-equilibrium self-production — has not run.** It is the engine's
> next selected action. See [`docs/roadmap.md`](docs/roadmap.md).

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

| Study | Question | Decision before moving on | Status |
|---|---|---|---|
| **S1** Equilibrium | Does passive transport respect the free-energy balance? | Conservation + monotone dissipation in 2D reversible chemistry | ✅ supported (24/24) |
| **S2** Assembly | Do solvent-filled enclosures form without a prescribed compartment? | Reject droplets and grid artifacts | ◐ narrow pass |
| **S2b** Vesicles | Do shells nucleate spontaneously, or only from seeds? | Spontaneous nucleation vs seeded gap closure | ✗ seeded-only |
| **S2c** Polar | Does polarity alone close a lumen? | Qualifying cavity, not just a director field | ✗ no lumen |
| **S2d** Particles | Do connected particles form a sustained shell? | Closure, not transient network loops | ✗ extended networks |
| **S2e** Phase | Is there a finite-time vesicle region in (n, density)? | Sustained enclosure, not a transient peak | ✗ transient |
| **S2f** Isolation | Does any condition yield an *isolated* shell? | Physical rupture, not an overlapping cavity | ✗ network wall |
| **S2g** Reference | Does a Cooke–Deserno 2D force law give a stable bilayer arc? | Cold arc stability + closure across seeds | ✗ baseline-unstable |
| **S3** Driving | Account for chemical work, stored energy and entropy production under fuel withdrawal | *next — not yet run* | ◻ planned |
| **S4** Closure | Test both directions of the synthesis↔retention dependency vs controls | | ◻ planned |
| **S5** Individuality | Track unseeded enclosure, retention and material replacement with a non-feedback observer | | ◻ planned |
| **S6** Disintegration | Separate repair from a newly formed enclosure after depletion | | ◻ planned |
| **S7** Adaptation | Survival on rechallenge vs randomized matched histories | | ◻ planned |

Full per-release detail — every threshold, caveat and negative — is in
[`CHANGELOG.md`](CHANGELOG.md). The engine's live priorities are in
[`workspace/reports/frontier.txt`](workspace/reports/frontier.txt).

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

- Predictions, thresholds, units, seeds and controls are committed **before** each run.
- Failed trials are preserved. Raw data is immutable under run-specific names.
- A verdict is never inferred from a successful command — only from engine grading of
  recorded evidence.
- Post-hoc and exploratory runs are marked as such and are **not** promoted to engine
  claims.

## License & citation

[Apache-2.0](LICENSE). If you use this work, see [`CITATION.cff`](CITATION.cff).
