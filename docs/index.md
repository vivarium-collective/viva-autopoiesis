# Viva Autopoiesis — documentation

An index to the docs. Start with the [README](../README.md) for the question, the study
spine, and status.

- **[roadmap.md](roadmap.md)** — the forward plan: the next study (S3 · Driving) in
  detail, and the S3→S7 spine with pre-registered decisions.
- **[reproduce.md](reproduce.md)** — how to set up the environment, build the C++ kernels,
  reproduce a graded study from scratch, and drive the discovery-engine loop.
- **[architecture.md](architecture.md)** — how the package, the workspace, the MD kernels
  and the engine fit together; where evidence lives on disk.
- **[../CHANGELOG.md](../CHANGELOG.md)** — per-release notes, every threshold and caveat.

## The thesis in one paragraph

An **autopoietic** system is a network of processes that produces the components that
produce the network — a cell makes the boundary that contains the chemistry that makes the
boundary. Its identity is *precarious* (it dissipates without continuous self-production),
*self-produced* (the boundary is a product, not an imposed compartment label), and
*operationally closed* (everything it needs, it makes, except nutrients and energy). This
investigation asks whether such an identity can **emerge from the molecular domain** in
simulation, rather than being supplied by the simulator — and measures every claim against
criteria frozen before the run, keeping the negatives.

## Reading the evidence

Each study under
[`workspace/investigations/autopoiesis/studies/`](../workspace/investigations/autopoiesis/studies)
carries:

| File | What it is |
|---|---|
| `design.yaml` | the frozen plan: sources, proposed prerequisites, intent |
| `study.yaml` | baseline/variant composites, params, embedded visualizations, graded Tests |
| `protocol.md` | reduced-unit conventions, detector assumptions, how to interpret |
| `stores/*.npz` | full fields/coordinates (time-ordered) — the immutable raw data |
| `stores/*.db` · `runs.db` | SQLite run summaries (registration records, not instantaneous measurements) |
| `verdict.json` | the engine's graded outcome |
| `reference.html` | a self-contained replay/figure |

Units are reduced and dimensionless. There is no cell, membrane or experimental
calibration yet — the value of the work is its rigor and provenance, not physical
realism (which is a planned grounding track, see the roadmap).
