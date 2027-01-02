# Roadmap

## Goal

One membrane-enclosed individual that meets all four at once:

1. **An inside.** A closed fluid membrane, with retention measured from leakage.
2. **Continual self-construction.** Every lipid replaced at least five times while it stays closed.
3. **Thermodynamic realism.** Every reaction reversible and balanced; no net flux when the drive is zero.
4. **Emergence.** A dispersed start, and no rule that names an inside, a boundary or retention.

The individual is a single vesicle. A lineage that grows and divides is a later question.

## Rules learned from the S-series

- A persistence claim must show a steady state: the same size from a small and a large start, and no
  drift over several component lifetimes. Surviving to the end of a window is not persistence.
- Every negative needs a control showing the test could have succeeded.
- Every arm gets the same time between its last perturbation and scoring.
- Seeds must change something that matters, not add one percent noise to one placed object.

## Studies

Order: m4, then m5; m6, then m7; m8 can run alongside. Costs are for one core at pilot speed.

| Study | What it decides | Depends on | Stop or change course if | Cost (core-hours) |
|---|---|---|---|---|
| m1-membrane | Closed, fluid, retains solutes | | graded: closure from a dispersed start failed | done |
| m3-turnover | No drive, no flux; fate of a vesicle fed from outside | m1 | graded: fed from outside, it does not stay closed | done |
| **m4-closure** | Does the vesicle set its own size, J/k, from both sides, and hold it through five replacements? | m3 | the lumen clumps or catalyst is lost: change the catalyst before running anything larger | about 15 |
| m5-precarious | Is there a size below which returning the fuel cannot save it? | m4 | the unperturbed arm is not steady | about 18 |
| m6-closing | How large must a sheet be to close, and does a dispersed start get there? | m1 | critical size above 8,000 lipids: change the lipid, not the system size | about 30 |
| m7-genesis | Do dispersed parts give a vesicle that then maintains itself? All four requirements | m4, m6 | either parent fails | about 50 or more |
| m8-ledger | Is the vesicle balanced at zero drive, and what does holding it cost? | m3 | net cycle at zero drive: fix the solver before any claim | graded: balanced at zero drive, ledger margin failed |
| s7-adaptation | Parked until m4 and m7 pass | m7 | | parked |

## What the pilots taught (one seed each, not graded)

- **Unlimited fuel gives no steady size.** Crowding in the lumen slows the catalyst most in small vesicles,
  so small ones shrink faster than large ones. Predictions for three starts are in
  `workspace/reports/audit/m4_drift_predictions.txt`; the middle one failed and is kept there.
- **A finite fuel feed can.** Aimed at 1,300 lipids, a vesicle started at 1,700 came to 1,278 over the last
  quarter with its lumen open. Target is feed over breakdown, J/k, with nothing fitted.
- **There is a size window.** Aimed at 1,800, a vesicle grew to 1,453, clumped inside and shrank back. In a
  large lumen new lipid clumps before it reaches the membrane. "One body"
  does not catch this, so openness (lumen over that of a clean vesicle) is now a test.
- **Flip-flop limits growth from inside.** Lipid made inside enters the inner leaflet and must flip.
  Measured flip is about 4.3e-4 per inner lipid per unit time at T = 1.1 and 1.1e-3 at T = 1.2; supply at
  breakdown rate k needs 2.3 k. At T = 1.2 and k = 2e-4 there is room to spare.

## First full-length runs (seed 101; m4 is not graded until all nine runs are in)

- **m4.** Starts at 1,650 and 1,050 lipids average 1,308 and 1,280 over the last quarter against a target of
  1,300, with five replacements, one body and all catalysts kept. Openness fell to 0.55 once in the small
  start, close to the 0.5 mark. With the catalyst outside, the largest body shrinks.
- **m8.** No cycle without drive. With a 2 kT drive the event counts show 1.15 to 1.49 kT; the gap is in the
  fuel reaction. Lipid is in balance with the membrane at an activity near 5.5e-5 (T = 1.2), so nearly all of the
  55 kT drive used in m4 goes into making breakdown one-way.

## Known obstacles

- **Membrane insertion.** Whether new lipid joins the membrane or clumps depends on lumen size. A catalyst
  bound to the membrane is the fallback.
- **Closure size.** A flat patch of 2,600 lipids stayed flat to t = 2,600 in a pilot.
- **Timed fuel.** The solver now takes `gap_start` and `gap_end`, for m5.
