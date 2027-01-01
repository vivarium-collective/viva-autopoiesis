# Viva Autopoiesis 0.3.1 • S2b

[Protocol](workspace/investigations/autopoiesis/studies/s2b-vesicles/protocol.md) · [Screen](workspace/investigations/autopoiesis/studies/s2b-vesicles/reference.html) · [Follow-up](workspace/investigations/autopoiesis/studies/s2b-vesicles/weak.html)

The engine refuted the tested spontaneous shell prediction. Ring seeds persisted, arc seeds remained open at B=0.8 through t=144, and random starts never enclosed a lumen during the primary run. The isotropic arc closes at the first qualifying saved frame t=7.2. Isotropic arc controls are identical by construction.

The exploratory follow-up holds eight-neighbor alignment fixed and weakens edge anisotropy to B=0.2. Arcs meet the detector at t=8 for all three angle seeds and persist to t=48 at all three thresholds. End solvent fractions after two-site erosion average about 0.968 inside and 0.960 outside. No driven S3 runs. This is seeded gap closure at one resolution, not spontaneous vesicle nucleation.

To replay the primary experiment use git worktree add --detach ../s2b s2b-model then run uv run python -m viva_autopoiesis.s2b there. Follow-ups use the released source with original inputs. long_arc.py writes t=48.8..144 with channels M, theta. weak_arc.py writes t=0..48 with M weak, M strong, theta weak. Both scripts overwrite derived follow-ups so use a disposable copy. Only the original screen is engine graded. Read protocol.md before interpreting reduced units or orientation arrows (headless axes). The source model's metabolism and ellipse integral are not reproduced.
# Viva Autopoiesis v0.3.0 · S2

[Replay all six pairs](workspace/investigations/autopoiesis/studies/s2-assembly/reference.html) · [Design](workspace/investigations/autopoiesis/studies/s2-assembly/protocol.md) · [Grades](workspace/investigations/autopoiesis/studies/s2-assembly/study.yaml)

S2 passed 24 numerical and morphological checks. The engine selected S3 next. This is a conserved mesoscale order parameter model with rapidly relaxing polarization. The composition field can be negative. It is not a concentration. Solvent pockets in a patterned matrix are insufficient evidence of a bilayer or self-production. Across grids the area changed by less than 0.4 percentage points and the tracer advantage by about one percentage point. The zero control is a missing-mask convention. The tracer comparison uses the same coupled frozen geometry with and without a prescribed diffusion barrier.

Run uv sync --locked then uv run python -m viva_autopoiesis.check_s2. To rerun from scratch use a separate git worktree at s2-model and run uv run python -m viva_autopoiesis.s2 there. Each NPZ stores 61 paired frames in time, condition, y, x order. SQLite stores replicated run summaries, not instantaneous measurements. To regenerate the viewer with Viva Chat 0.2.0 installed, run

    viva-chat spatial workspace/investigations/autopoiesis/studies/s2-assembly/stores/*.npz --labels 'Polarization coupled,Uncoupled control' --unit 'reduced units' --quantity composition > replay.html

The investigation remains open. Study-level gates do not settle the broader claim. Draft report lint warnings remain.

# Viva Autopoiesis · v0.2.0

[Executed notebook](S1_Equilibrium.ipynb) · [HTML](workspace/investigations/autopoiesis/studies/s1-equilibrium/reference.html) · [Frozen criteria](workspace/investigations/autopoiesis/studies/s1-equilibrium/protocol.md) · [Engine priorities](workspace/reports/frontier.txt)

**S1 supported.** The Discovery Engine selected equilibrium. The local runner executed four process-bigraph conditions and registered their SQLite records. The engine graded 24/24 checks PASS. Six studies remain unassessed. Next is S2, assembly. The study verdict is numerical. The higher-level claim evaluation has no separately formalized investigation criterion. Report lint still warns about draft narratives, status and acceptance-band metadata.

Use Python 3.12 and uv sync --locked. Open the notebook with the resulting .venv interpreter from this directory. It reads committed data, checks all fields and recomputes outcomes in a temporary copy. For a fresh simulation without overwriting evidence use

    git worktree add --detach ../s1-replay s1-model
    cd ../s1-replay
    uv run --locked python -m viva_autopoiesis.s1

The engine selected S1 and graded it. Model design and orchestration were performed locally. Parameters are dimensionless and illustrative. No cell, membrane or experimental calibration. The time-step comparison is post hoc. The SQLite files contain scalar diagnostics, NPZ files contain full fields ordered by time, species, y and x. Record new experiments with distinct IDs. There is no GitHub remote.

## Historical v0.1.0 notes (superseded)

# Viva Autopoiesis

Can a spatial individual arise from molecular interactions, replace its constituents and adapt to a changing environment?

[Investigation and cycle state](workspace/investigations/autopoiesis/investigation.yaml) · [Resources](workspace/references/catalog.yaml) · [Engine priorities](workspace/reports/frontier.txt) · [First plot](workspace/investigations/autopoiesis/studies/s1-equilibrium/reference.html)

## Progress · 2027-01-01

Seven study designs, zero graded verdicts. The engine chose S1. Its numerical reference passed locally. The engine's workflow indicators describe project metadata and cannot establish scientific adequacy.

| Study | Decision before moving forward |
|---|---|
| S1 Equilibrium | Verify passive dissipation and conservation. Extend to 2D and reversible chemistry. |
| S2 Assembly | Detect solvent-filled enclosures without prescribed compartments. Reject droplets and grid artifacts. |
| S3 Driving | Account for chemical work, stored energy and entropy production during fuel withdrawal. |
| S4 Closure | Test both directions of the synthesis–retention dependency against sham and passive controls. |
| S5 Individuality | Track unseeded enclosure, retention and material replacement with an observer that never feeds back. |
| S6 Disintegration | Separate repair from a newly formed enclosure after depletion. |
| S7 Adaptation | Test survival on rechallenge against randomized matched histories, counting conditioning deaths. |

Each study directory has a study.yaml and a design.yaml linking sources and proposed prerequisites. The latter are planning notes, not engine-enforced dependencies. All plots show the same verified passive reference only. Source links are cataloged, not vendored or calibrated.

## Repeat locally

From the unzipped repository with uv installed, run

    uv sync --locked --python 3.12
    uv run python -m discovery_engine.discover status autopoiesis
    uv run python -m discovery_engine.discover crank autopoiesis
    uv run python -m viva_autopoiesis.equilibrium
    uv run python -m discovery_engine.discover lint

The benchmark uses a 32-site periodic ring with unit spacing and timestep, reduced ideal energy sum(c log c - c + 1), and explicit nearest-neighbor diffusion. It checks positivity, conserved mass, nonincreasing energy and agreement with the discrete Fourier mode at every step. The wave decays while uniform and immobile controls remain fixed. [CSV](workspace/reports/s1-check.csv) is regenerated by the benchmark. The reference factory requires PassiveDiffusion registration as in benchmark(). No chemical reaction, physical parameter calibration or individual is present yet.

## Next cycle

1. Connect the reference to the Viva run recorder, define engine-readable tests for the three cases and register the runs. The CSV is currently separate from the engine. Resolve study metadata and narrative warnings before publication.
2. Commit the prediction, thresholds, units, seeds and controls before each new run. Preserve failed trials. For each result record the model commit, lockfile, study, run ID and evidence path. Never infer a verdict from a successful command.
3. Run the engine after recording evidence and review its proposed next test.

       uv run python -m discovery_engine.discover cycle autopoiesis
       uv run python -m discovery_engine.discover crank autopoiesis > workspace/reports/frontier.txt
       git diff
       git log --oneline --decorate

4. Commit changes with the study slug and decision. Tag reviewed milestones. Keep raw data immutable under run-specific names. Use the passive check as a regression test throughout.

## GitHub when ready

This repository has local history and no remote. After creating an empty repository, use git remote add origin URL followed by git push -u origin main and git push origin --tags. The included Actions workflow will run checks on pushes and pull requests. It has not run on GitHub.
