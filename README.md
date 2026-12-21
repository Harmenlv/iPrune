iPrune
![Status](https://img.shields.io/badge/status-reproducibility%20package-informational) ![Manuscript](https://img.shields.io/badge/manuscript-source%20available-success)
Reproducibility package for the iPrune manuscript: the LaTeX sources, the archived experimental records, and the scripts used to re-check every numerical result reported in the paper.
The package is designed for saved-record verification and recomputation: given the archived inputs, each reported quantity (tables, statistics, certificates, selected figures) can be re-derived and compared against the value printed in the manuscript. It deliberately makes no claim that every historical training run can be regenerated from scratch on a clean machine — see Scope and limitations.
Contents
experiments/reviewer_1/, experiments/reviewer_2/ — the twelve reproducibility checks. Each item is self-contained: its own README.md, run.py, verification code, inputs, and generated results.
experiments/original/ — selected original experiment records retained for traceability.
scripts/index.json — index mapping each check to its directory and to the historical input paths reconstructed by the runner.
verification/, figures/ — shared verification utilities, saved records, and figure-generation code.
manuscript/ — clean and highlighted manuscript sources, supplementary-material source, response-letter sources, and figures.
reproduce.py — command-line entry point for the reproducibility checks.
build.py — LaTeX build and PDF-text comparison helper.
requirements.txt — pinned Python dependencies for the Python utilities.
Quick start
Use a virtual environment and install the pinned dependencies from the repository root (the directory containing requirements.txt):
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

Then run one check, all twelve checks, or all checks plus the additional TFIM verification:
python reproduce.py R2.7      # a single check
python reproduce.py           # all twelve checks
python reproduce.py --full    # all twelve checks + verification/certificate/tfim/replay.py and verification/certificate/independent.py

Notes:
The scripts use the active Python interpreter. Do not run Python with optimization enabled (-O): the verification code intentionally relies on assert statements.
The runner depends on the repository-relative directory structure. Do not move individual experiment folders or their input files independently.
Reproducibility checks
Check
Topic
Related manuscript location
Entry point
R1.1 · Magnetization and spin correlations
Observable-level comparison and figure/table checks
Appendix F, Table 19 and Fig. 9
run.py
R1.2 · Actual deleted-gate sets at fixed thresholds
Threshold-dependent gate-selection checks
Tables 6 and 20
run.py
R1.3 · MNIST held-out audit and distributional bounds
Certificate and held-out-data checks
Tables 13 and 21
run.py
R1.4 · Data encoding and molecular-experiment checks
Encoding and molecular-data reproducibility
Table 2, Table 8, and Sections 3.7–3.8
run.py
R2.1 · Certificate tightness and grouped ablations
Certificate tightness and ablation checks
Eq. (7), Table 5(b), Tables 12 and 13
run.py
R2.2 · Finite sampling and noise
Sampling- and noise-related checks
Tables 9–11
run.py
R2.3 · Scale, depth, and cross-task validation
Scalability and cross-task checks
Fig. 3, Tables 14–16, and Supplementary Tables S5–S9
run.py
R2.4 · Paired differences and statistical interpretation
Paired statistical comparisons
Section 3.1 and Table 1
run.py
R2.5 · QFI truncation sensitivity
QFI truncation checks
Tables 3 and 23
run.py
R2.6 · Convergence criteria and pruning ratios
Convergence and pruning-ratio checks
Table 2
run.py
R2.7 · Matched-budget, matched-error, and additional baselines
Baseline-comparison checks
Tables 1, 17, 18, and Supplementary Table S10
run.py
R2.8 · Before/after recovery-training comparison
Recovery-training comparison
Tables 7 and 22
run.py

The R1.* / R2.* labels are the item IDs under which these checks were organized during peer review; they are retained here so that the directory layout, the response letters in manuscript/response/, and any earlier correspondence stay aligned. The numbers themselves are renamed to match the numbering of the final manuscript.
Outputs
Each check writes a report to its own results/verification.txt. Some checks also produce additional CSV files or figures; consult the corresponding item-level README.md for its exact outputs. The shared certificate/table checks write under verification/certificate/results, and the Fig. 9 script writes to figures/figure9/.
The optional --full mode additionally runs verification/certificate/tfim/replay.py and verification/certificate/independent.py. These are supporting verification steps; they should not be described as a fresh end-to-end training run.
Manuscript build and PDF comparison
The manuscript sources are:
Clean manuscript
Highlighted manuscript
Supplementary material
Reviewer 1 response source
Reviewer 2 response source
build.py compiles the clean manuscript, highlighted manuscript, supplementary material, and both response TeX files with pdflatex, then runs manuscript/response/response.py and compares the text of selected generated PDFs against the corresponding reference PDFs. The comparison is a text-token comparison, not a visual or pixel-level PDF comparison; pagination and rendering may differ across TeX distributions even when the extracted text is identical.
Requirements: a LaTeX distribution providing pdflatex and the packages required by the TeX sources. The script also expects a reference-document directory matching ../01_* to exist next to the code directory, containing the reference PDFs.
python build.py

Build artifacts are written to build/.
Integrity verification
The package is checksummed through verification/SHA256.txt. A full run verifies every file listed in the manifest; a single-item run verifies the relevant subset together with the shared verification and manuscript-section files.
If a checksum fails, the file differs from the recorded package version — this is not a numerical discrepancy. Do not edit files in place and then interpret a failed checksum as a mismatch in the reported results.
Scope and limitations
The main workflow verifies saved records and recomputes reported quantities from the archived inputs. It supports inspection of the numerical tables, statistics, certificates, and selected figures; it does not imply that every historical exploratory script, original training pipeline, or external-data workflow runs without additional setup.
Some historical scripts may require extra packages, datasets, legacy directory layouts, or local-path adjustments. requirements.txt covers the listed verification utilities and is not a complete environment specification for every archived script.
No quantum-hardware experiment is claimed by this package. Any hardware numbers discussed in the manuscript are not part of the archived verification records.
Data and code availability
All inputs needed by the twelve checks are included in this repository under experiments/ (and, for the certificate/table checks, under verification/). The repository contains no third-party data that could not be redistributed.
Citation
If you use this code or the accompanying records, please cite the associated paper. Bibliographic details and the archival release DOI will be added here once the paper and the release are finalized.

@article{duan2026iprune,
  title   = {Realized-Path State-Change Certificates for Task-Conditioned Quantum-Circuit Pruning},
  author  = {Duan, T. and Deng, X. and Liu, W. and Shao, H. and Yao, Q. and Jiang, Y.},
  journal = {Physica Scripta},
  year    = {2026},
  note    = {Revision submitted}
}

Author's Google Scholar profile: https://scholar.google.com/citations?user=d3mvChQAAAAJ&hl=en
Contact
Questions about the code, the records, or the reproduction workflow are welcome — please open an issue in this repository.
