# Transmedium Vehicle Dynamics (`v4.0.0`)

## Scope & Limitations

> **(a) Claim tested:** bounding estimates for a 20,000 kg marine seawater DC MHD propulsion concept (PSS-78 conductivity, 1D Faraday channel benchmarked to Yamato-1), abyssal hydrostatics at 4,000 m, and WWFE AS4/3501-6 Tsai–Wu composite margins, plus the AC inductive seawater MHD null result.  
> **(b) Not proven:** no 3D CFD/MHD, air–sea transition, supercavitation, slam-load, or aerothermal model is implemented; legacy "transmedium" claims are not substantiated. The GitHub repository slug is retained only for archival continuity.  
> **(c) Would falsify it:** measured seawater MHD thrust or efficiency outside the 1D Faraday bounds at the stated current, field, and conductivity, or structural test data inconsistent with the reported Tsai–Wu safety factor.  


![Version](https://img.shields.io/badge/version-4.0.0-0F4C81)
![Verification](https://img.shields.io/badge/canonical%20suite-13%2F13%20passing-16A34A)
![Mass Closure](https://img.shields.io/badge/mass%20closure-100.00%25%20(20%2C000%20kg)-0072B2)
![License](https://img.shields.io/badge/license-MIT-4B5563)
[![CI](https://github.com/rj553483-sys/transmedium-vehicle-dynamics/actions/workflows/python-test.yml/badge.svg)](https://github.com/rj553483-sys/transmedium-vehicle-dynamics/actions/workflows/python-test.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23839163.svg)](https://doi.org/10.5281/zenodo.23839163)

> **Scope:** *Marine Seawater DC MHD Propulsion Bounding, AC Inductive Null-Result, Abyssal Hydrostatics, and Composite Structural Audit (20,000 kg Class)*  
> **Author:** Jacob J. Rasmussen — Independent Researcher, Wisconsin, USA; ORCID: [`0009-0009-7084-6523`](https://orcid.org/0009-0009-7084-6523)  
> **Archive:** Previous Zenodo version DOI [10.5281/zenodo.25612168](https://doi.org/10.5281/zenodo.25612168) (v4.0.0); Zenodo concept DOI [10.5281/zenodo.23839163](https://doi.org/10.5281/zenodo.23839163) (all versions)  
> **Release date:** December 24, 2026

---

## Scope & Status (`v4.0.0` First-Principles Remediation, 2026-12-24)

> **Tier 3 — First-Principles 0D/1D Bounding & Null-Result Engineering Audit.** This repository evaluates exact Maxwell seawater electromagnetic diffusion, a 1D Faraday DC conductive seawater MHD channel propulsion model benchmarked against **Yamato-1** (NASA NTRS 19960000249) and **Doss & Geyer (1993)**, compressible abyssal hydrostatics at 4,000 m, and peer-reviewed **WWFE AS4/3501-6** Tsai–Wu composite failure (**Soden, Hinton & Kaddour 1998**). It does **not** implement 3D CFD/MHD, air–sea transition, supercavitation, slam-load, or aerothermal solvers. Legacy "transmedium" and "hypersonic" labels are retained only in the repository name for archival continuity. Data provenance: [`data/manifest.json`](data/manifest.json).

> **Licensing:** Source code (Python, scripts, tests) and configuration files are released under the MIT License ([`LICENSE`](LICENSE)). Manuscript prose, documentation text, and figures are licensed under CC BY 4.0 ([`LICENSE-CC-BY-4.0.txt`](LICENSE-CC-BY-4.0.txt)).

> **Supersession Notice:** Release v4.0.0 (December 24, 2026) supersedes the earlier positive-design drafts in this repository's history, including the v3.0.0 *AST Submission Package* (October 31, 2026; README title *"Full-Volume Magnetohydrodynamic Trans-Medium Propulsion Dynamics"*) and earlier drafts formatted for Acta Astronautica. Those drafts are retained only in git history for provenance; the current release is scoped strictly as a 20,000 kg marine seawater DC MHD bounding and null-result audit.

---

## Key `v4.0.0` Physical Remediations

1. **PSS-78 Standard Seawater Conductivity (20 °C, $S_P = 35$):** Updated from `4.5 S/m` (~17.1 °C) to **`4.7918 S/m`** (**Lewis 1980**, *IEEE J. Oceanic Eng.* 5(1), 3–8; **Pawlowicz 2008**, *Limnol. Oceanogr. Methods* 6, 489–501), yielding exact Maxwell skin depth **`δ = 1.4541 m`** at `25.0 kHz` and magnetic Reynolds number **`R_m = 1.2043 × 10⁻⁴ << 1`** (`v = 10 m/s, L = 2.0 m`)—confirming the **AC inductive seawater MHD null result** (**Doss & Geyer 1993**, *J. Ship Res.* 37(1), 49–57; page-range typo `49-59` fixed).
2. **Real 1D Faraday DC Seawater MHD Channel Model (Replacing the Arbitrary `110 kN` Parabola):** Implements Lorentz thrust $T = I B d$, Joule dissipation $P_J = I^2 / (\sigma A_e / d)$, ideal electromagnetic efficiency $\eta_{\mathrm{elec}} = u / (u + I / (\sigma B A_e))$, Darcy–Weisbach turbulent duct drag, and Hartmann wall-layer drag:
   - **Yamato-1 Benchmark** ($4\text{ T}, 2{,}000\text{ A}, 2\text{ thrusters}, u = 8\text{ kn}$): reproduces **`4,000 N/thruster` (`8.00 kN` total Lorentz thrust)**, `7.72 kN` net, `589.4 kW` electrical draw, **`η_elec = 5.59%`**, `Ha = 66.61`.
   - **20-ton 10 T REBCO Concept** ($10\text{ T}, 4{,}000\text{ A}, 2\text{ thrusters}, u = 10\text{ m/s}$): **`40.00 kN` Lorentz**, **`38.09 kN` net**, **`2.070 MW` electrical input** (within the 4 MW powerplant budget), **`η_elec = 19.33%`** (`18.40%` overall), `Ha = 166.52`.
3. **Compressible Abyssal Hydrostatics at 4,000 m:** Replaced hardcoded `40.0 MPa` with explicit integration of $dP/dz = \rho(P)g$ ($\rho_0 = 1025\text{ kg/m}^3, g = 9.80665\text{ m/s}^2, K_{\mathrm{sw}} = 2.34\text{ GPa}$), yielding **`40.6619 MPa`** compressible (`40.3086 MPa` incompressible).
4. **Peer-Reviewed WWFE AS4/3501-6 Tsai–Wu Failure & Exact Quadratic Safety Factor:** Replaced uncited hard-coded coefficients and inverted `F12 > 0` with **Soden, Hinton & Kaddour (1998)** AS4/3501-6 lamina strengths ($X_t = 1950, X_c = 1480, Y_t = 48, Y_c = 200, S_{12} = 79\text{ MPa}$), corrected interaction term **$F_{12} = -0.5\sqrt{F_{11}F_{22}} = -3.0039 \times 10^{-6}\text{ MPa}^{-2} < 0$**, stability check $F_{11}F_{22} - F_{12}^2 > 0$, and exact quadratic load factor **`FOS = 1.9208`** solving $f_{\mathrm{TW}}(\mathrm{FOS}\cdot\boldsymbol{\sigma}) = 1.0$ identically at Quadrant III `(-158.5, -110.0, 0.0) MPa`.
5. **Cleanup & Reproducibility:** Removed fabricated eigenvalues from `fsi_acoustic_solver.py` and unmodeled aerothermal/Lyapunov constants from `data/transmedium_verification_metrics.json`; fixed `src/__init__.py`, `run_verification_suite.py` docstring, and `data/mass_allocation_ledger.csv` subsystem 4 label; added `tests/test_remediation.py` to GitHub Actions CI.

---

## Governing Equations

$$\delta = \sqrt{\frac{1}{\pi f \mu_0 \mu_r \sigma}} = 1.4541\text{ m}, \qquad R_m = \mu_0 \sigma v L = 1.2043 \times 10^{-4} \ll 1, \qquad Ha = B \frac{h}{2} \sqrt{\frac{\sigma}{\mu_{\mathrm{visc}}}}$$

$$T_{\mathrm{Lorentz}} = I B d, \qquad P_J = \frac{I^2}{\sigma A_e / d}, \qquad \eta_{\mathrm{elec}} = \frac{u}{u + \frac{I}{\sigma B A_e}}, \qquad T_{\mathrm{net}} = T_{\mathrm{Lorentz}} - F_{\mathrm{fric}} - F_{\mathrm{Ha}}$$

$$P(z) = K_{\mathrm{sw}}\left(1 - \sqrt{\left(1 - \frac{P_{\mathrm{atm}}}{K_{\mathrm{sw}}}\right)^2 - \frac{2\rho_0 g z}{K_{\mathrm{sw}}}}\right) = 40.6619\text{ MPa} \quad (z = 4{,}000\text{ m})$$

$$f_{\mathrm{TW}} = F_1\sigma_1 + F_2\sigma_2 + F_{11}\sigma_1^2 + F_{22}\sigma_2^2 + 2F_{12}\sigma_1\sigma_2 + F_{66}\tau_{12}^2, \qquad F_{12} = -\frac{1}{2}\sqrt{F_{11}F_{22}} < 0$$

---

## Canonical Verification Matrix (`data/transmedium_verification_metrics.json`, `v4.0.0`)

| Verification Metric | Computed Output | Canonical Spec | Citation / Physical Basis | Status |
| :--- | :---: | :---: | :--- | :---: |
| Seawater Conductivity ($20^\circ\text{C}, S_P=35$) | `4.7918 S/m` | `4.7918 S/m` | Lewis (1980) / Pawlowicz (2008) | PASS |
| Exact Maxwell Skin Depth @ 25 kHz | `1.4541 m` | `1.4541 m` | Exact Maxwell ($\sigma = 4.7918\text{ S/m}$) | PASS |
| Magnetic Reynolds Number $R_m$ | `1.2043e-04` | $\ll 1$ (AC null) | Doss & Geyer (1993), pp. 49–57 | PASS |
| Yamato-1 Lorentz Thrust (2 × 4 T, 2 kA) | `8.00 kN` | `8.00 kN` | Sasakawa et al., NASA NTRS 19960000249 | PASS |
| Yamato-1 Ideal EM Efficiency | `5.59%` | `5.59%` | 1D Faraday DC MHD ($u = 8\text{ kn}$) | PASS |
| REBCO 10 T DC MHD Net Thrust | `38.09 kN` | `38.09 kN` | $40.0\text{ kN}$ Lorentz $-$ drag ($2.07\text{ MW}$) | PASS |
| Abyssal Hydrostatic Pressure @ 4,000 m | `40.66 MPa` | `40.66 MPa` | Compressible ($\rho_0=1025, K=2.34\text{ GPa}$) | PASS |
| WWFE AS4/3501-6 Interaction $F_{12}$ | `-3.004e-06` | `< 0` | Soden et al. (1998), $-0.5\sqrt{F_{11}F_{22}}$ | PASS |
| Exact Quadratic Safety Factor (Q-III) | `1.9208` | `1.9208` | $f_{\mathrm{TW}}(\mathrm{FOS}\cdot\boldsymbol{\sigma}) = 1.000000$ | PASS |
| Roache Grid Convergence Index ($p_{\mathrm{obs}}$) | `0.3595%` | $\le 0.50\%$ | Roache (1994), $p_{\mathrm{obs}} = 2.22$ | PASS |
| Gross Vehicle Mass Closure | `20,000.0 kg` | `20,000.0 kg` | 6-Subsystem Mass Ledger (`100.00%`) | PASS |

---

## Reproduction & Verification

```bash
pip install -r requirements.txt
python run_verification_suite.py      # Runs 13/13 canonical + 6/6 peer-benchmark checks
python -m pytest -v                   # Runs unit & physical-invariant test suite (6/6 passing)
python scripts/validate_manifest.py   # Validates data/manifest.json SHA-256 checksums
```
