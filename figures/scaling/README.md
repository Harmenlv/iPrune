---
experiment_id: FIG-R2-SCALING-261217
status: completed
backend: python-matplotlib
figures:
  - figures/fig_width_scaling_v26.pdf
  - figures/fig_depth_scaling_v26.pdf
source: plot_scaling_figures.py
---

# New scaling figures

These are the first figure drafts for the added width/depth stress tests.  The
visual language follows the manuscript's existing four-panel QFI/iPrune figure:
Times/STIX-style serif text, blue iPrune curves, restrained grey comparators,
thin black spines and inward ticks.  The compact comparison layout is also
inspired by the scikit-learn permutation-importance example, but no plotting
code or data were copied from that example.

## What each figure establishes

`fig_width_scaling_v26` asks whether the fixed TFIM protocol remains executable
and informative as the width grows from 4 to 14 qubits.  Panels (a) and (b)
show, respectively, the converged-checkpoint coverage and the fraction of
iPrune paths with a non-saturated pair certificate (`B₂ < 1`).  Panels (c) and
(d) compare recovered energy gaps for iPrune, the static probe and the dynamic
probe at 12.5% and 25% deletion.  Open markers are the exploratory 14-qubit
extension; filled markers are the archived 4--12-qubit range.  Error bars are
seed standard deviations.

`fig_depth_scaling_v26` asks the same bounded question along depth for the
10-qubit TFIM.  The archived depth-4/depth-6 runs are compared with the new
depth-8 extension.  The depth validation archive contains iPrune and dynamic
probe records (not a static-probe record), so panels (c,d) intentionally show
only those two methods.  The depth-8 point is open and has two converged seeds
out of three attempts.

## Data provenance

The plotting script reads the archived JSON records directly and writes the
flattened rows used in the figure to `width_records_used.csv` and
`depth_records_used.csv`.  Aggregates and denominators are written to
`width_aggregates.csv`, `width_coverage.csv`, `depth_aggregates.csv` and
`depth_coverage.csv`.

- Width 4--12: `../r2_3_extension/tfim_records/*.json`.
- Width 14: `../r2_3_scaling_extension_20261216/results/*.json` plus
  `../r2_3_scaling_extension_20261216_n14extra/results/*.json`.
- Depth 4/6: `../r2_3_depth_validation/records/n10_d*.json`.
- Depth 8: `../r2_3_depth8_extension_20261216/results/*.json`.

For 12 qubits, the denominator is eight attempted checkpoints (six converged
records are retained and two plateau failures are documented in the protocol).
For 14 qubits, four of six attempts converged.  For depth 8, two of three
attempts converged.  No non-converged checkpoint is silently treated as a
successful output.

## Reproduction

```powershell
$py = 'C:\Users\duan5\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
& $py .\plot_scaling_figures.py
```

The run also writes PDF/SVG/TIFF/PNG exports and the panel-alignment JSON/SVG
diagnostics.  The source preflight, PDF glyph-size audit, panel-alignment gate
and rendered collision audit all pass for both figures.

## Interpretation boundary

These plots are diagnostic scaling evidence, not an asymptotic scalability
claim.  They show that the simulator/protocol can reach 14 qubits and depth 8
under the tested settings, while also making the boundary visible: aggressive
25% deletion saturates the certificate, and task gaps are mixed across probes.
The 14-qubit and depth-8 points therefore belong in an extension or limitation
discussion unless the manuscript adds a pre-registered larger-scale study.
