# S2g · 2D reference · 0.3.6

[Replay](workspace/investigations/autopoiesis/studies/s2g-reference/reference.html) · [Protocol](workspace/investigations/autopoiesis/studies/s2g-reference/protocol.md)

A Cooke–Deserno implicit-solvent force-law adaptation in two dimensions. Cold: reduced temperature 0.15 and angular gap 0.16 radians. Baseline: 0.70 and 0.44. Both width 1.6. Seed 23 and 37 cold arcs close, seed 11 does not. Every cold ring passes at the end, while no dispersed or attraction-off case does. Cold and baseline arcs differ in two parameters. The original 5-unit head proximity test rejects even the designed initial annulus. The 7-unit test was specified in advance for longer lipids. Neither successful cold arc passes at 5. No nucleation demonstrated. Static geometry does not measure permeability.

Use a fresh worktree at s2g-model with g++ and uv run python -m viva_autopoiesis.reference then uv run python -m viva_autopoiesis.grade_reference to reproduce the engine-graded primary runs. The recorded 12 primary outcomes are all negative. Emitter records use the last six frames only. Each stores JSON has all frames as cluster fraction, bounded area, ray count, isolation streak, original-cutoff flag. Particle NPZ arrays are time × molecule × bead × coordinate. For follow-ups run modules reference_sweep, repair, calcheck from release in a disposable copy. They overwrite derived calibration data. The 12-point seed-11 sweep includes one duplicate cold ring with the three-seed check. Summary JSON holds initial and last six observations. Post hoc runs were checked separately, not promoted to engine claims. S3 has not run.
# S2f · Isolation · 0.3.5
[Replay](workspace/investigations/autopoiesis/studies/s2f-isolation/reference.html) · [Design](workspace/investigations/autopoiesis/studies/s2f-isolation/protocol.md)

The engine selected S2f. A local batch drove the solver. Computed verdicts cover every stored frame. No isolated shell over six samples. Seed 53 at head contact 1.20 reproduced S2e and retained an overlapping cavity until t108. An exploratory Jaccard ≥0.4 tracker lost it at 109. This does not establish physical rupture. At rigid 3.2 / 0 seed 41 the t49 wall met every ray yet remained attached. Each grid cell shows the average largest cluster over three seeds and the last six samples or the best score across seeds and times. Long controls reuse four original seeds. They are not independent replicates.

The angle coordinate changes half the fork opening about its rest angle atan2(.48,.9), with spring 8 and reflecting bounds −.32 to +.55 relative to rest. Hinge torque comes from bead forces. Tails on the same molecule do not repel and may overlap. Tail attraction sets an energetic cost of losing contacts. A neighboring tail pair adds K sin²(angle difference) (1−r/2)² for r<2. K models local axis alignment. Neither parameter is a calibrated continuum modulus. The model uses implicit solvent and overdamped reduced units. No S3 simulations.

Run from a fresh worktree at s2f-model using uv run python -m viva_autopoiesis.isolation with g++ available. Copy grade_isolation.py from this release for registration and regrading. The cached primary run used S2e's original kernel for extensions and flexible.cpp for the 24 contrasts. Both use the same rigid baseline equations. Each JSON has cluster fraction, largest free area, radial hits and isolation streak. NPZ holds unquantized coordinates. To regenerate replay use viva_chat.forks.render on the stores directory. Display time is reduced, with uneven subsampling in chat.
# S2e · finite-time vesicle map · 0.3.4
[Interactive replay](workspace/investigations/autopoiesis/studies/s2e-phase/reference.html) · [Protocol](workspace/investigations/autopoiesis/studies/s2e-phase/protocol.md)

Viva Chat invoked Discovery Engine crank to select S2e. A project-local parallel sweep ran the compiled S2d kernel directly. The engine graded six terminal observations per run, recorded in SQLite (registration times, not simulation duration). Each JSON contains all 61 frames of largest cluster fraction, largest bounded area and best ray score. The adjacent NPZ contains all bead positions. The engine rejected all 48 primary runs. Top two settings selected by terminal minimum then peak received three new seeds each, independently rescored by the same geometric function. None met the sustained gate. Seed 53 at contact 1.20 had a bounded cavity at every sample 49–60 and a connected extension, with terminal scores 11,10,11,11,10,13. No demonstrated isolated vesicle. This is a sparse kinetic screen, not a thermodynamic phase boundary.

Map summaries exclude follow-ups. Cluster is the mean over three seeds and six terminal frames. Scores use the best primary seed. Periodic display origin shifted by (18,3) to center the follow-up cavity. Replay uses quantized head coordinates and rotation. Grades use full precision. All times reduced.

Reproduce the primary sweep with g++ in a fresh worktree at s2e-model using uv run python -m viva_autopoiesis.phase. For grading copy grade_phase.py from this release and run uv run python -m viva_autopoiesis.grade_phase once there. For exploratory runs see replicate_e.py. Detector assumptions and soft-overlap caveats carry over from S2d. No S3 runs.
# S2d · Connected particles · 0.3.3

[Replay](workspace/investigations/autopoiesis/studies/s2d-particles/reference.html) · [Study](workspace/investigations/autopoiesis/studies/s2d-particles/study.yaml) · [Protocol](workspace/investigations/autopoiesis/studies/s2d-particles/protocol.md)

No sustained shell in nine primary runs. Summary columns are name, saved frames, mean largest cluster fraction over last six frames, maximum bounded area, maximum radial hits, and minimum bead separation over final six frames. Short, linear and forked geometries averaged 12.3%, 23.0% and 99.8% in the largest cluster. Soft interactions allow overlaps, particularly for linear and short molecules. Initial positions are uniform random and can overlap. Network loops are not vesicles. Nine exploratory 48-fork repeats also failed the closure criterion. They are separate from engine verdicts.

One process-bigraph batch invokes a C++17 periodic rigid-body solver. dt 0.002, 500 steps per saved interval. Unit translation and rotation mobilities. Contact spring 100 with cutoff 1.08 for head contacts or 1 for tail pairs. Tail attraction force magnitude 2.2 sin(π(r−1)) from 1 to 2. Implicit solvent. HT and HTT bond length 1. Fork displacements (0.9, ±0.48). Matched random centers, orientations and Brownian increments. NPZ coordinates ordered time, molecule, bead, xy. Display coordinates quantized to 1/8 unit. No transport claim.

Reproduce in a new worktree at s2d-model with g++ available and uv run python -m viva_autopoiesis.s2d. Run uv run python -m viva_autopoiesis.test_shell at the release to check detector fixtures. To repeat the separate dilute screen use a fresh worktree at the commit introducing dilute.py. Replay builder view_d.py needs viva-chat 0.2.3 on PYTHONPATH.
# Viva Autopoiesis 0.3.2 · S2c
[Replay](workspace/investigations/autopoiesis/studies/s2c-polar/reference.html) · [Protocol](workspace/investigations/autopoiesis/studies/s2c-polar/protocol.md)

Original source https://github.com/eagmon/co-construction_base potential_ellipse.m. The binary reduction integrates all eight original sectors for every angular state and includes same-site and membrane self terms. No A or F pool. In place of a single rotating director we evolve eight fractions with ideal mixing, nematic preference and solvent-seeking heads. Each step relaxes orientations toward the Boltzmann weights and exchanges mass with four neighbors using forward and reverse logistic weights. This is a new reduced kinetic model. Time is in iterations. Sampled energy monotonicity is empirical.

For reproduction create a worktree at s2c-model and run uv run python -m viva_autopoiesis.s2c there. At release run uv run python -m viva_autopoiesis.test_polar and uv run python -m viva_autopoiesis.check_s2c. Stored channels are M polar, M apolar, Px and Py. Arrowheads denote the direction of the local first angular moment where M is above the viewer threshold. Arrow lengths do not show strength. Morphology lines report terminal spatial SD, peak qualifying cavities by arm and terminal sum of local polarization magnitudes divided by total M. Raw angular populations are regenerated by replay. The optional post hoc h=6,8,12 seed 11 trials in polar_scan.py did not produce qualifying cavities either. S3 has not run.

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
