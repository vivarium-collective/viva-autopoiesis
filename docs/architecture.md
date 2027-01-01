# Architecture

How the pieces fit together.

## Layers

```
            research question  (investigation.yaml: question + hypothesis)
                    │
   Discovery Engine │  selects the next study, grades runs against frozen criteria,
   (viva-discovery- │  maintains the cycle state + frontier
    engine 0.9.11)  │
                    ▼
            Studies  (workspace/investigations/autopoiesis/studies/s1…s2g)
                    │  each: design.yaml → study.yaml (composites + Tests) → runs → verdict.json
                    ▼
     process-bigraph composites  (viva_autopoiesis.*.initial / .run)
                    │  typed Steps/Processes wiring parameters → a run
                    ▼
        C++17 MD kernels  (*.cpp, compiled at run time, driven from Python)
                    │  BAOAB / rigid-body integrators, implicit solvent, reduced units
                    ▼
            stores/  (*.npz full fields/coords · *.db + runs.db SQLite summaries)
```

## The package — `viva_autopoiesis/`

Python modules grouped by role:

- **Composites / run entry points** — `domain.py`, `assembly.py`, `vesicles.py`,
  `polar.py`, `particles.py`, `phase.py`, `isolation.py`, `reference.py`, `equilibrium.py`.
  These expose the `initial` / `run` / `passive_reference` callables referenced as
  `composite:` in each study's `study.yaml` and in the investigation's `model_versions`.
- **Per-study run drivers** — `s1.py`, `s2.py`, `s2b.py`, `s2c.py`, `s2d.py` …
- **Graders / checks** — `grade_phase.py`, `grade_isolation.py`, `grade_reference.py`,
  `grade_isolation.py`, `check.py`, `check_s2.py`, `check_s2c.py`, `calcheck.py`,
  `test_polar.py`, `test_shell.py`. These compile a run into engine-readable outcomes.
- **C++ kernels** — `beads.cpp`, `calibration.cpp`, `flexible.cpp`, `reference.cpp`. Small,
  self-contained C++17 integrators compiled on demand (g++/clang) and invoked from the
  Python drivers. There is no build artifact committed — the kernel source is the source
  of truth and compiles in seconds.
- **Exploratory / follow-up** — `reference_sweep.py`, `repair.py`, `polar_scan.py`,
  `long_arc.py`, `weak_arc.py`, `dilute.py`, `replicate_e.py`, `track_f.py`, `view_*.py`.
  Not engine-graded; they produce derived follow-up data and must run in a disposable copy.

## The workspace — `workspace/`

Layout is declared in [`workspace.yaml`](../workspace.yaml):

| Path | Holds |
|---|---|
| `investigations/autopoiesis/` | `investigation.yaml` (question, hypothesis, `model_versions`, `cycle_state`, `cycle_proposals`) |
| `investigations/autopoiesis/studies/<slug>/` | one study's design, composites, protocol, stores, verdict |
| `references/catalog.yaml` | cited sources (definitions, prior models) — inputs, not observations generated here |
| `reports/` | `frontier.txt`, `evaluation.txt`, per-study `*-before.txt` snapshots, `s1-check.csv` |
| `composites/`, `datasets/` | reserved for shared composites / external datasets (currently empty) |

## Data shapes

- `*.npz` — full fields / coordinates, time-ordered. Spatial studies store
  `time × condition × y × x`; particle studies store `time × molecule × bead × xy`.
- `*.db`, `runs.db` — SQLite summaries of *registered runs* (registration timestamps, not
  simulation duration); replicated summaries, not instantaneous measurements.
- `verdict.json` — the engine's graded verdict for the study.
- `reference.html` — a self-contained replay / figure for the dashboard and for reading
  offline.

## Reproducibility contract

`uv.lock` pins the exact toolchain; each study has a `s<N>-model` tag pinning the model
source used for its primary run. A run is reproducible from `(lockfile, model tag, seeds,
params)` alone. See [reproduce.md](reproduce.md).
