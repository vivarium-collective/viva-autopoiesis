# Changelog

Release notes for the autopoiesis investigation, newest first. Each tagged version
corresponds to one engine-selected study and its `s<N>-model` reproduction tag. Every
primary run is engine-graded against criteria frozen before the run; post-hoc and
exploratory runs are noted as such and are not promoted to engine claims.

These notes are preserved verbatim from the per-release summaries. Reduced, dimensionless
units throughout; no cell, membrane or experimental calibration.

---

## Unreleased: refocus on a membrane-enclosed individual

New goal and acceptance criteria; five critiques logged; findings of S2b, S2c and S3-S6 corrected with
the original wording kept beside them; grades and stored data unchanged; S7 parked. Adds a 3D
implicit-solvent membrane model with reversible fuel and waste reactions (`membrane3d.cpp`), and the
studies m1, m3 (graded) and m4-m8 (designs only). m4 was redesigned before any graded run: unlimited fuel
gave no steady size in pilots, so fuel now arrives at a finite rate. Adds an openness test, a timed fuel gap
and a net-cycle statistic. m8 was redesigned before any graded run: the earlier zero-drive arm used an activity
about five times too high and an energy barrier that no membrane lipid could cross, so it would only have tested free lipids. Runs now checkpoint. The statement below that an S3 run had not happened was
true at v0.3.6.

## v0.3.6 — S2g · 2D reference

A Cooke–Deserno implicit-solvent force-law adaptation in two dimensions. Cold: reduced
temperature 0.15 and angular gap 0.16 radians. Baseline: 0.70 and 0.44. Both width 1.6.
Seed 23 and 37 cold arcs close, seed 11 does not. Every cold ring passes at the end,
while no dispersed or attraction-off case does. Cold and baseline arcs differ in two
parameters. The original 5-unit head proximity test rejects even the designed initial
annulus. The 7-unit test was specified in advance for longer lipids. Neither successful
cold arc passes at 5. **No nucleation demonstrated. Static geometry does not measure
permeability.**

Reproduce: fresh worktree at `s2g-model` with g++, `uv run python -m
viva_autopoiesis.reference` then `uv run python -m viva_autopoiesis.grade_reference`. The
recorded 12 primary outcomes are all negative. Emitter records use the last six frames
only. Follow-ups (`reference_sweep`, `repair`, `calcheck`) overwrite derived calibration
data — run from a disposable copy. S3 has not run.

## v0.3.5 — S2f · Isolation

The engine selected S2f. A local batch drove the solver; computed verdicts cover every
stored frame. **No isolated shell over six samples.** Seed 53 at head contact 1.20
reproduced S2e and retained an overlapping cavity until t108; an exploratory Jaccard ≥0.4
tracker lost it at 109 — this does not establish physical rupture. At rigid 3.2/0 seed 41
the t49 wall met every ray yet remained attached. Long controls reuse four original seeds
and are **not** independent replicates.

The fork angle coordinate evolves half the opening about rest angle atan2(.48,.9), spring
8, reflecting bounds −.32..+.55. Tails on one molecule don't repel and may overlap.
Neither tail-attraction nor alignment parameter is a calibrated continuum modulus.
Implicit solvent, overdamped reduced units. No S3 simulations.

## v0.3.4 — S2e · finite-time vesicle map

A project-local parallel sweep ran the compiled S2d kernel directly; the engine graded
six terminal observations per run. **The engine rejected all 48 primary runs.** Top two
settings received three new seeds each, independently rescored — none met the sustained
gate. Seed 53 at contact 1.20 had a bounded cavity at every sample 49–60 and a connected
extension (terminal scores 11,10,11,11,10,13). **No demonstrated isolated vesicle. This is
a sparse kinetic screen, not a thermodynamic phase boundary.**

## v0.3.3 — S2d · Connected particles

**No sustained shell in nine primary runs.** Short, linear and forked geometries averaged
12.3%, 23.0% and 99.8% largest-cluster fraction. Soft interactions allow overlaps; initial
positions are uniform-random and can overlap. **Network loops are not vesicles.** Nine
exploratory 48-fork repeats also failed closure (separate from engine verdicts).

C++17 periodic rigid-body solver: dt 0.002, 500 steps/interval, unit mobilities, contact
spring 100, tail attraction 2.2·sin(π(r−1)) on 1..2. No transport claim.

## v0.3.2 — S2c · Polar

Reduced from the original MATLAB `potential_ellipse.m`
([co-construction_base](https://github.com/eagmon/co-construction_base)). Eight angular
fractions with ideal mixing, nematic preference and solvent-seeking heads; each step
relaxes toward Boltzmann weights and exchanges mass with four neighbours. A **new reduced
kinetic model**; time in iterations; sampled energy monotonicity is empirical. The
optional post-hoc h=6,8,12 seed-11 trials (`polar_scan.py`) produced **no qualifying
cavities**. S3 has not run.

## v0.3.1 — S2b · Vesicles

**The engine refuted the tested spontaneous-shell prediction.** Ring seeds persisted, arc
seeds stayed open at B=0.8 through t=144, random starts never enclosed a lumen in the
primary run. The exploratory follow-up (weaken edge anisotropy to B=0.2) closes arcs at
t=8 and persists to t=48. **This is seeded gap closure at one resolution, not spontaneous
vesicle nucleation.** The source model's metabolism and ellipse integral are not
reproduced.

## v0.3.0 — S2 · Assembly

S2 passed 24 numerical and morphological checks. A conserved mesoscale order-parameter
model with rapidly relaxing polarization; the composition field can be negative (it is not
a concentration). **Solvent pockets in a patterned matrix are insufficient evidence of a
bilayer or self-production.** Across grids the area changed < 0.4 pp and the tracer
advantage ~1 pp. The investigation remains open; study-level gates do not settle the
broader claim.

## v0.2.0 — S1 · Equilibrium

**S1 supported.** The engine selected equilibrium; the local runner executed four
process-bigraph conditions and registered their SQLite records. **The engine graded 24/24
checks PASS.** The study verdict is numerical; the higher-level claim has no separately
formalized investigation criterion yet. Benchmark: a 32-site periodic ring, reduced ideal
energy Σ(c·log c − c + 1), explicit nearest-neighbour diffusion; checks positivity,
conserved mass, non-increasing energy, and agreement with the discrete Fourier mode every
step. No chemical reaction, physical calibration or individual present yet.

## v0.1.0 — workspace bootstrap

Seven study designs, zero graded verdicts. Investigation, cycle state, cited source
catalog and the passive-diffusion reference established. Each study directory carries a
`study.yaml` and a `design.yaml` linking sources and proposed prerequisites (planning
notes, not engine-enforced dependencies).
