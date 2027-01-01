# Roadmap — continuing the autopoiesis investigation

> The investigation builds one thing, elaborating itself: a **precarious identity** that
> first obeys thermodynamics (S1), then tries to bound itself in space (S2–S2g), then
> must be *driven* to produce itself (S3), close on itself (S4), individuate (S5),
> survive disintegration (S6) and adapt (S7). Every capability is in service of
> **maintaining the identity**; each is an engine-graded study with criteria frozen
> before it runs.

This file is the forward plan. The authoritative, machine-readable state lives in
[`workspace/investigations/autopoiesis/investigation.yaml`](../workspace/investigations/autopoiesis/investigation.yaml)
and the engine's live frontier in
[`workspace/reports/frontier.txt`](../workspace/reports/frontier.txt).

## Where we are

S1 is supported. S2 passed a narrow gate. **S2b–S2g are honest negatives**: under passive
or mildly-patterned dynamics, shells do not nucleate spontaneously, transient cavities are
not isolated vesicles, and the one 2D bilayer force law we tried (Cooke–Deserno, S2g) is
unstable at baseline and only marginally closes when cooled. The engine's next selected
action is **`[test] claim:s3-driving`**.

The central lesson of the S2 series: **a passive or near-equilibrium system will not
produce a persistent boundary.** Autopoiesis is a far-from-equilibrium phenomenon. That is
exactly what S3 is for.

## The immediate next study — S3 · Driving

**Question.** Does *driven* chemistry — continuous fuel in, waste out — produce and
maintain a boundary that a passive control cannot?

**Why now.** Every negative so far was run without sustained chemical work. S3 is the first
study where the membrane-forming material is *produced* on the fly and consumed, rather
than placed. This is the hypothesis the whole investigation turns on.

**Design sketch (to be frozen in `s3-driving/design.yaml` before running):**
- A production term that synthesizes amphiphile from a fuel pool, coupled to the S2g
  reference force law (the best-characterized boundary physics we have).
- A matched **passive control** (`passive_reference`, already bound in the investigation)
  and a **sham-driven control** (fuel present but decoupled from production).
- Acceptance criteria, pre-registered: (a) entropy production / dissipation is strictly
  positive and bounded; (b) a bounded region persists *longer than* the passive control
  by a pre-set margin, across ≥3 seeds; (c) withdrawing the fuel collapses the boundary
  (the precariousness test).
- Hold-out seeds reserved for confirmation after the screen.

**Watch-outs, carried from S2:** reject transient cavities (require sustained enclosure
over a frozen window), reject overlap-only "isolation" (use a rupture criterion, not a
soft Jaccard), and keep display/grading precision separate.

## The spine beyond S3

| Study | Capability | Pre-registered decision | Prereqs |
|---|---|---|---|
| **S4** Closure | operational closure | Test *both directions* of synthesis↔retention dependency against sham + passive controls; the gap set `requires\provides\boundary` must close on the produced species | S3 |
| **S5** Individuality | a self distinct from its environment | Track **unseeded** enclosure, component **retention**, and **material replacement** (turnover) with an observer that never feeds back into dynamics | S3, S4 |
| **S6** Disintegration | repair vs formation | Separate *repair of a damaged enclosure* from *de-novo formation* after depletion; only repair counts toward self-maintenance | S5 |
| **S7** Adaptation | survival under change | Survival on rechallenge vs **randomized matched histories**, counting conditioning deaths; adaptation must beat an order-shuffled control | S6 |

These prerequisites are planning notes in each `design.yaml`, not engine-enforced
dependencies — the engine re-scores the frontier after every recorded result and may
reorder them.

## How each step is run (the loop)

For every study, in order, never skipping:

1. **Freeze** the prediction, thresholds, units, seeds and controls in `design.yaml` +
   `study.yaml` / Tests, and commit *before* running.
2. **Run** the model (local batch or `vwb run`), recording runs with distinct IDs; keep
   raw data immutable and preserve failed trials.
3. **Grade** with the engine against the frozen criteria — never infer a verdict from a
   successful command.
4. **Crank** the engine and review its proposed next test:
   ```bash
   uv run python -m discovery_engine.discover cycle autopoiesis
   uv run python -m discovery_engine.discover crank autopoiesis > workspace/reports/frontier.txt
   ```
5. **Record** the model commit, lockfile, study, run ID and evidence path; tag reviewed
   milestones (`vX.Y.Z` + `s<N>-model`).

## Parallel tracks (optional, not on the critical path)

- **Grounding.** Replace reduced-unit amphiphile chemistry with a calibrated lipid
  metabolism (e.g. fold in real parameters) once S3–S5 establish the qualitative result.
- **3D.** Everything so far is 2D by construction. A 3D reference kernel is the natural
  extension once a 2D driven vesicle is demonstrated.
- **Permeability.** Static geometry (all of S2) does not measure transport. A driven
  boundary is only meaningful once selective permeability is tested.

## Definition of done for the investigation

The investigation resolves when a **pre-registered, engine-graded, held-out-confirmed**
result shows a driven system that (1) produces its own boundary material, (2) is
operationally closed on that material, (3) replaces its components through turnover, and
(4) collapses when driving is withdrawn — with every claim surviving its sham and passive
controls. Anything short of that is reported honestly as a negative or a scoped partial.
