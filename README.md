
# iPrune

![Status](https://img.shields.io/badge/status-reproducibility%20package-informational)
![Manuscript](https://img.shields.io/badge/manuscript-source%20available-success)

**Reproducibility package for:**

*Realized-path State-Change Certificates for Task-Conditioned Quantum-Circuit Pruning*

T. Duan, X. Deng, W. Liu, H. Shao, Q. Yao, and Y. Jiang  
*Physica Scripta* (revision submitted)

---

## Overview

This repository provides the reproducibility package for **iPrune**, including the LaTeX manuscript sources, archived experimental records, and verification scripts used to re-check the numerical results reported in the associated paper.

The package is designed for **saved-record verification and numerical recomputation**. Given the archived inputs, the reported quantities—including tables, statistics, certificates, and selected figures—can be re-derived and compared against the corresponding manuscript values.

Importantly, this package does not claim that every historical training run can be regenerated from scratch on a clean machine. See [Scope and Limitations](#scope-and-limitations) for details.

## Repository Structure

```text
iPrune/
│
├── experiments/
│   ├── reviewer_1/
│   │   ├── 01_observables/
│   │   ├── 02_threshold/
│   │   ├── 03_certificate/
│   │   └── 04_reproducibility/
│   │
│   ├── reviewer_2/
│   │   ├── 01_certificate/
│   │   ├── 02_noise/
│   │   ├── 03_scalability/
│   │   ├── 04_statistics/
│   │   ├── 05_qfi/
│   │   ├── 06_convergence/
│   │   ├── 07_baselines/
│   │   └── 08_recovery/
│   │
│   └── original/
│
├── scripts/
│   └── index.json
│
├── verification/
│
├── figures/
│
├── manuscript/
│   ├── clean/
│   ├── highlighted/
│   └── response/
│
├── reproduce.py
├── build.py
└── requirements.txt
```

**Directory descriptions:**

| Directory / File | Description |
|---|---|
| `experiments/reviewer_1/` | Reproducibility checks associated with Reviewer 1 |
| `experiments/reviewer_2/` | Reproducibility checks associated with Reviewer 2 |
| `experiments/original/` | Selected original experimental records retained for traceability |
| `scripts/index.json` | Index mapping each check to its directory and reconstructed historical input paths |
| `verification/` | Shared verification utilities, saved records, and supporting verification scripts |
| `figures/` | Figure-generation code and associated outputs |
| `manuscript/` | Manuscript sources, supplementary material, response letters, and figures |
| `reproduce.py` | Main command-line entry point for reproducibility checks |
| `build.py` | LaTeX compilation and PDF text-comparison utility |
| `requirements.txt` | Pinned Python dependencies for the verification utilities |

## Quick Start

### 1. Environment Setup

Python 3 with the dependencies specified in `requirements.txt` is required.

Create and activate a virtual environment:

**Linux / macOS**

```bash
python -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Run Reproducibility Checks

The main entry point supports three execution modes:

```bash
# Run a single reproducibility check
python reproduce.py R2.7

# Run all twelve reproducibility checks
python reproduce.py

# Run all twelve checks plus additional TFIM verification
python reproduce.py --full
```

The `--full` option additionally executes:

```text
verification/certificate/tfim/replay.py
verification/certificate/independent.py
```

These additional scripts provide supporting verification and should not be interpreted as a fresh end-to-end training run.

### 3. Important Execution Notes

- The scripts use the active Python interpreter.
- **Do not run Python with optimization enabled (`-O`).** The verification code intentionally relies on Python `assert` statements.
- The runner depends on the repository-relative directory structure. Do not move individual experiment folders or their input files independently.
- Run commands from the repository root, where `reproduce.py` and `requirements.txt` are located.

## Reproducibility Checks

The repository contains twelve reproducibility checks organized according to the two rounds of peer review.

### Reviewer 1

| ID | Reproducibility Check | Manuscript Reference |
|---|---|---|
| R1.1 | Magnetization and spin correlations | Appendix F, Table 19, Fig. 9 |
| R1.2 | Actual deleted-gate sets at fixed thresholds | Tables 6 and 20 |
| R1.3 | MNIST held-out audit and distributional bounds | Tables 13 and 21 |
| R1.4 | Data encoding and molecular-experiment checks | Table 2, Table 8, Sections 3.7–3.8 |

### Reviewer 2

| ID | Reproducibility Check | Manuscript Reference |
|---|---|---|
| R2.1 | Certificate tightness and grouped ablations | Eq. (7), Table 5(b), Tables 12 and 13 |
| R2.2 | Finite sampling and noise | Tables 9–11 |
| R2.3 | Scale, depth, and cross-task validation | Fig. 3, Tables 14–16, Supplementary Tables S5–S9 |
| R2.4 | Paired differences and statistical interpretation | Section 3.1, Table 1 |
| R2.5 | QFI truncation sensitivity | Tables 3 and 23 |
| R2.6 | Convergence criteria and pruning ratios | Table 2 |
| R2.7 | Matched-budget, matched-error, and additional baselines | Tables 1, 17, 18, Supplementary Table S10 |
| R2.8 | Before/after recovery-training comparison | Tables 7 and 22 |

Each check has its own directory containing the corresponding `README.md`, `run.py`, verification code, inputs, and generated results.

The `R1.*` and `R2.*` identifiers are retained from the peer-review process to maintain consistency with the directory structure, response letters in `manuscript/response/`, and previous correspondence.

### Outputs

Each reproducibility check generates a report at:

```text
experiments/<reviewer>/<check>/results/verification.txt
```

Some checks additionally generate CSV files and figures. The exact outputs are documented in the corresponding item-level `README.md` files.

Shared verification outputs are written to:

```text
verification/certificate/results/
figures/figure9/
```

## Manuscript Build and PDF Comparison

The repository includes the LaTeX sources for the manuscript and its associated revision materials.

### Available Sources

| Document | Source File |
|---|---|
| Clean manuscript | `manuscript/clean/main.tex` |
| Highlighted manuscript | `manuscript/highlighted/main.tex` |
| Supplementary material | `manuscript/clean/supplement.tex` |
| Reviewer 1 response | `manuscript/response/response-reviewer1.tex` |
| Reviewer 2 response | `manuscript/response/response-reviewer2.tex` |

### Build Requirements

The build process requires:

- A LaTeX distribution providing `pdflatex`.
- All LaTeX packages required by the manuscript sources.
- The reference-document directory matching `../01_*`, located next to the code directory and containing the reference PDFs.

### Build Command

From the repository root:

```bash
python build.py
```

The script performs the following operations:

1. Compiles the clean manuscript.
2. Compiles the highlighted manuscript.
3. Compiles the supplementary material.
4. Compiles both reviewer response documents.
5. Executes `manuscript/response/response.py`.
6. Compares extracted PDF text against the corresponding reference PDFs.

**Comparison limitation:** The PDF comparison is based on extracted text tokens, not visual rendering or pixel-level differences. Pagination and visual appearance may vary across LaTeX distributions even when the extracted text is identical.

Build artifacts are written to:

```text
build/
```

## Integrity Verification

The package includes a SHA-256 checksum manifest:

```text
verification/SHA256.txt
```

The integrity verification process checks the files listed in this manifest.

- A full run verifies every file included in the manifest.
- A single-item run verifies the relevant subset together with shared verification and manuscript-section files.

If a checksum fails, the corresponding file differs from the recorded package version. This indicates a file-integrity discrepancy, not necessarily a numerical discrepancy in the experimental results.

**Do not modify files in place and subsequently interpret checksum failures as numerical verification failures.**

## Scope and Limitations

This repository is intended to support transparent verification of the numerical results reported in the associated manuscript.

The following limitations should be noted:

1. **Saved-record verification:** The primary workflow verifies archived experimental records and recomputes reported quantities from the included inputs. It supports inspection of numerical tables, statistical results, certificates, and selected figures.

2. **Historical experiment reconstruction:** The package does not guarantee that every historical exploratory script, original training pipeline, or external-data workflow can be executed without additional configuration.

3. **Environment dependencies:** Some historical scripts may require additional packages, datasets, legacy directory structures, or local-path adjustments. The provided `requirements.txt` covers the listed verification utilities and is not a complete environment specification for every archived script.

4. **Quantum hardware:** No quantum-hardware experiment is claimed by this package. Any hardware-related numerical values discussed in the manuscript are not part of the archived verification records.

## Data and Code Availability

All inputs required by the twelve reproducibility checks are included in this repository under `experiments/` and, where applicable, `verification/`.

The repository does not contain third-party datasets that cannot be redistributed.

The source code, archived records, and verification scripts are provided to facilitate independent inspection and numerical verification of the reported results.

## Citation

If you use this code or the accompanying experimental records, please cite the associated paper:

> T. Duan, X. Deng, W. Liu, H. Shao, Q. Yao, and Y. Jiang,  
> "Realized-path state-change certificates for task-conditioned quantum-circuit pruning,"  
> *Physica Scripta* (revision submitted).

### BibTeX

```bibtex
@article{duan2026iprune,
  title   = {Realized-Path State-Change Certificates for Task-Conditioned Quantum-Circuit Pruning},
  author  = {Duan, T. and Deng, X. and Liu, W. and Shao, H. and Yao, Q. and Jiang, Y.},
  journal = {Physica Scripta},
  year    = {2026},
  note    = {Revision submitted}
}
```

The volume, page numbers, and DOI will be added once the article is accepted and typeset.

**Corresponding author:** Xing Deng  
**Email:** xdeng@just.edu.cn

👨‍🔬 **Academic Homepage**
For publications, citations, and research updates, please visit my Google Scholar profile:
🔗 https://scholar.google.com/citations?user=d3mvChQAAAAJ&hl=en

If you find this project useful in your research, I would greatly appreciate it if you cite my related publications.
Thank you for your support and citations!

❤️ Have a nice day! (English)

🌸 素敵な一日を！ (Japanese)

✨ Bonne journée ! (French)

😊 ¡Que tengas un buen día! (Spanish)

🌿 Einen schönen Tag noch! (German)

☕ 좋은 하루 보내세요! (Korean)

🚀 Желаю хорошего дня! (Russian)

🍃 愿你此行如风，自有繁花相送。 (Chinese)

## Contact

For questions regarding the code, archived experimental records, or reproducibility workflow, please open an issue in this GitHub repository.

