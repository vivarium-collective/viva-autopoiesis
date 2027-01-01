# Contributing

This is a scientific investigation, not just a codebase. The rules exist to keep every
claim honest and reproducible.

## The prime directive: pre-register, then run

For any new study or run:

1. **Freeze the plan before running.** Commit the prediction, thresholds, units, seeds and
   controls in the study's `design.yaml` / `study.yaml` (and its Tests) *before* the run.
2. **Run with distinct IDs.** Record each experiment under a distinct run ID; keep raw data
   immutable under run-specific names. **Preserve failed trials** — negatives are results.
3. **Never infer a verdict from a successful command.** A verdict comes only from engine
   grading of recorded evidence (`discover` / the study's grader), never from "it ran".
4. **Mark exploratory work.** Post-hoc, follow-up and sweep runs are clearly separated from
   engine claims and must not be promoted to them.

## Development loop

```bash
uv sync --locked --python 3.12
bash scripts/build-kernels.sh      # toolchain check (needs g++/clang)
uv run --with pytest python -m pytest   # fast smoke tests (ephemeral, lockfile untouched)
bash scripts/check.sh              # the full CI checks locally
```

Then drive the engine:

```bash
uv run python -m discovery_engine.discover cycle autopoiesis
uv run python -m discovery_engine.discover crank autopoiesis > workspace/reports/frontier.txt
```

## Git & releases

- Work on a branch / worktree; open a PR; **squash-merge** to `main`.
- CI (`.github/workflows/check.yml`) must be green. The Pages dashboard republishes from
  `main` automatically (it never gates a merge).
- Tag reviewed milestones as `vX.Y.Z`, and pin the model source for a study's primary run
  as `s<N>-model`.
- The README is hand-maintained as the front door. `CHANGELOG.md` gets one section per
  release. Do not overwrite the README with `vwb gen-readme`.

## House style

- Reduced, dimensionless units unless a study explicitly calibrates. Say so in `protocol.md`.
- Keep display/rendering precision separate from grading precision.
- New kernels: self-contained C++17, compiled on demand; don't commit build artifacts.
- Cite sources in `workspace/references/catalog.yaml` — they are inputs, not observations
  generated here.

## No AI attribution

Do not add `Co-Authored-By` tool trailers to commits, or tool footers to PRs.
