# Transmedium Vehicle Dynamics (`v3.1.0`)

![Version](https://img.shields.io/badge/version-3.1.0-0F4C81)
![Verification](https://img.shields.io/badge/canonical%20suite-8%2F8%20passing-16A34A)
![Mass Closure](https://img.shields.io/badge/mass%20closure-100.00%25%20(20%2C000%20kg)-0072B2)
![License](https://img.shields.io/badge/license-MIT-4B5563)
[![CI](https://github.com/rj553483-sys/transmedium-vehicle-dynamics/actions/workflows/python-test.yml/badge.svg)](https://github.com/rj553483-sys/transmedium-vehicle-dynamics/actions/workflows/python-test.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23839164.svg)](https://doi.org/10.5281/zenodo.23839164)

> **Manuscript:** *"Multi-Physics Systems Architecture of a 20,000 kg Transmedium Vehicle: Exact Maxwell Seawater Skin Depth, DC Conductive MHD Bounding, and Abyssal SiC/SiC Structural Closure"*  
> **Author:** Jacob James Rasmussen (CVTC STEM Division; ORCID: `0009-0009-7084-6523`)

---

## Scope & Status (Compliance Pass, 2026-12-24)

> **Tier 3 — Bounding / Null-Result Audit.** This repository is a 0D/1D algebraic bounding and null-result audit of a 20,000 kg marine / seawater DC MHD concept (see the Scope Statement below). It does **not** implement 3D CFD/MHD, air–sea transition, slam-load, or electrolysis models, and none of its results should be read as demonstrated propulsion or full coupled-system claims. Data provenance: [`data/manifest.json`](data/manifest.json).

> **Licensing:** Source code (Python, scripts) and configuration files are released under the MIT License ([`LICENSE`](LICENSE)). Manuscript prose, documentation text, and figures are © 2026 Jacob James Rasmussen, all rights reserved; they may be quoted with attribution but are not relicensed under MIT.

## Scope Statement (Pass 4, 2026-12-24)

This repository is a **20,000 kg (20-ton) marine / seawater DC MHD bounding and null-result audit**. Its verified content is:

- the exact Maxwell seawater skin depth (`δ = 1.5005 m` at 25 kHz, `σ = 4.5 S/m`);
- the Doss & Geyer (1993) magnetic Reynolds number (`R_m = 1.131 × 10⁻⁴ << 1`), which is a **null result for AC inductive seawater MHD**: inductive traveling-wave coupling in seawater is not viable;
- the `110.0 kN` / `5.5 MW` envelope, reported only as an upper-bound **DC conductive** MHD bounding calculation, not as demonstrated propulsion;
- the abyssal hydrostatic (`40.0 MPa` at `4,000 m`), SiC/SiC Tsai-Wu, and `20,000.0 kg` mass-closure checks.

Legacy "transmedium" (air–sea transition) claims in the repository title and manuscript title are **not** substantiated by the code: no aerodynamic, air–sea interface, slam-load, electrolysis, or transition-dynamics model is implemented or verified. Read every "transmedium" reference as a label for this marine bounding audit only.

**Verification count:** the canonical suite `run_verification_suite.py` executes exactly **8 checks**, and CI (`.github/workflows/python-test.yml`) runs the same suite: **8/8 passing**.

## Executive Summary & v3.1.0 Physical Reconciliations

Version **3.1.0** enforces strict electromagnetic and hydrodynamic fidelity across the entire verification suite (`8/8` canonical specification checks passing):

1. **Exact Maxwell RF Skin Depth Restored:** Removed the artificial `0.10×` calibration factor so `compute_skin_depth(25.0, 4.5)` returns the exact Maxwell seawater value **`δ = 1.5005 m`** at `25.0 kHz`, `σ = 4.5 S/m`.
2. **Doss & Geyer (1993) Magnetic Reynolds Number Bounding:** Added `compute_magnetic_reynolds_number()`, yielding **`R_m = 1.131 × 10⁻⁴ << 1`** (`v = 10 m/s, L = 2.0 m`), proving AC inductive traveling-wave seawater MHD is physically non-viable and framing the `110.0 kN` (`5.5 MW`) thrust envelope strictly as an upper-bound **DC conductive MHD** bounding analysis.
3. **Verified Abyssal Hydrostatic & Structural Closure:** Retains the verified `40.0 MPa` at `4,000 m` hydrostatic model (Millero & Poisson, 1981), SiC/SiC CMC Quadrant III Tsai-Wu reserve (`f_TW = 0.244 <= 1.0`, `FOS = 4.10`, 3D FEA `GCI₁₂ = 0.42% <= 0.50%`), and `100.00%` mass closure (`20,000.0 kg`).

---

## Governing Equations

$$\delta = \sqrt{\frac{1}{\pi f \mu_0 \mu_r \sigma}} = 1.5005\text{ m}, \qquad R_m = \mu_0 \sigma v L = 1.131 \times 10^{-4} \ll 1, \qquad Ha = B L \sqrt{\frac{\sigma}{\mu_{\mathrm{visc}}}} = 120.0$$

$$F_{\mathrm{MHD}}(s) = F_{\mathrm{peak}}\left[1 - \left(\frac{s - s_{\mathrm{opt}}}{s_{\mathrm{opt}}}\right)^2\right], \qquad P(z) = P_{\mathrm{atm}} + \rho_{\mathrm{sw}} g z \approx 40.0\text{ MPa}\;(z = 4{,}000\text{ m})$$

---

## Canonical Verification Matrix (`data/transmedium_verification_metrics.json`)

| Verification Metric | Computed Output | Canonical Spec | Citation / Physical Basis | Status |
| :--- | :---: | :---: | :--- | :---: |
| Exact Maxwell Skin Depth @ 25 kHz | `1.5005 m` | `1.5005 m` | Exact Maxwell ($\sigma = 4.5\text{ S/m}$) | PASS |
| Magnetic Reynolds Number $R_m$ | `1.131e-04` | $\ll 1$ (DC bound) | Doss & Geyer (1993) | VERIFIED |
| DC MHD Bounding Peak Thrust | `110.00 kN` | `110.0 kN` | $s_{\mathrm{opt}} = 0.33$, `5.5 MW` plant | PASS |
| Hartmann Number $Ha$ | `120.00` | `120.0` | $B = 3.578\text{ T}, L = 0.5\text{ m}$ | PASS |
| Abyssal Hydrostatic Pressure | `40.0 MPa` | `40.0 MPa` @ `4,000 m` | Millero & Poisson (1981) | PASS |
| SiC/SiC Tsai-Wu Metric / FOS | `0.2440` / `4.10` | $\le 1.0$ / `4.10` | Q-III `(-158.5, -110.0) MPa` | PASS |
| 3D FEA Grid Convergence Index | `0.42%` | $\le 0.50\%$ | Roache (1994) Richardson Extrap. | PASS |
| Gross Vehicle Mass Closure | `20,000.0 kg` (`100%`) | `20,000.0 kg` | 6-Subsystem Mass Ledger | PASS |

---

## Publication-Grade Figures

| Figure 1: Exact Skin Depth & $R_m$ Map | Figure 2: DC MHD Envelope & 5.5 MW Closure |
| :---: | :---: |
| ![Figure 1](figures/figure1_vector.svg) | ![Figure 2](figures/figure2_vector.svg) |

| Figure 3: 40 MPa Hydrostatics & SiC/SiC Tsai-Wu | Figure 4: 20,000 kg Mass Closure & Audit |
| :---: | :---: |
| ![Figure 3](figures/figure3_vector.svg) | ![Figure 4](figures/figure4_vector.svg) |

---

## Reproduction & Verification

```bash
pip install -r requirements.txt
python run_verification_suite.py      # Runs all 8 canonical verification checks
python scripts/generate_figures.py    # Regenerate 300-DPI PNG + vector SVG figures
python scripts/build_docs.py          # Rebuild journal-grade PDF deliverables
```

## Artifact Inventory

- **Solvers & Verifiers:** `src/mhd_solver.py`, `src/structural_solver.py`, `run_verification_suite.py`, `verify_mass_ledger.py`, `system_closure_verifier.py`
- **Data:** `data/transmedium_verification_metrics.json`, `data/mass_allocation_ledger.csv`
- **Figures:** `figures/figure{1..4}_vector.svg` (300-DPI PNGs `figures/figure{1..4}_300dpi.png` via `scripts/generate_figures.py`)
- **Manuscript Deliverables:** `docs/Main_Manuscript.pdf`, `docs/Supplementary_Information.pdf`, `docs/Highlights.pdf`, `docs/Cover_Letter.pdf` (generated locally via `scripts/build_docs.py`; not tracked in git)

> **Binary artifacts:** The repository tracks the vector SVG figures. The 300-DPI PNG figures and the `docs/*.pdf` manuscript deliverables are generated locally with the commands above (`scripts/build_docs.py` embeds the committed SVG figures) and are included in the accompanying release archive.
- **References (DOIs):** Doss & Geyer (1993) `10.5957/jsr.1993.37.1.49`; Millero & Poisson (1981) `10.1016/0198-0149(81)90122-9`; Tsai & Wu (1971) `10.1177/002199837100500106`; Roache (1994) `10.1115/1.2910291`.

Compliance checks:

```bash
python scripts/validate_manifest.py     # validate data/manifest.json schema, data_tier labels and SHA-256 checksums
```
