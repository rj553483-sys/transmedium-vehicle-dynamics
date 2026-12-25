# Changelog

## v4.0.1 — 2026-12-24 (Batch 2 checklist)

- Renamed manuscript, supplementary, highlights, and cover-letter running headers away from "transmedium" to "Marine DC MHD Propulsion Bounding Audit". Added docs/Marine_DC_MHD_Propulsion_Bounding_Audit.pdf (same bytes as Main_Manuscript.pdf). GitHub repository slug unchanged. Added REPRODUCIBILITY.md, LICENSE-CC-BY-4.0.txt, and a README Scope & Limitations box.


## v4.0.0 — 2026-12-24 (First-Principles Marine MHD, Hydrostatics & Composite Remediation)

### Fixed & Replaced
- **Seawater Conductivity (20 °C, SP = 35):** Replaced `4.5 S/m` (~17.1 °C) with PSS-78 Standard Seawater conductivity **`4.7918 S/m`** (Lewis 1980, *IEEE J. Oceanic Eng.* 5(1), 3–8; Pawlowicz 2008, *Limnol. Oceanogr. Methods* 6, 489–501), updating exact Maxwell skin depth at 25 kHz to `1.4541 m` and preserving the AC inductive seawater MHD null result at `Rm = 1.2043e-4 << 1`.
- **1D Faraday DC Conductive MHD Channel Model:** Replaced the arbitrary `110 kN` slip parabola with first-principles Lorentz thrust ($T = I B d$), Joule dissipation ($P_J = I^2 / (\sigma A_e / d)$), ideal EM efficiency ($\eta_{\mathrm{elec}} = u / (u + I/(\sigma B A_e))$), Darcy–Weisbach duct friction, and Hartmann wall-layer drag, explicitly benchmarked against **Yamato-1** (`4 T, 2,000 A -> 4,000 N/thruster, 8.00 kN total, eta_elec = 5.59%`, NASA NTRS 19960000249) and **Doss & Geyer (1993, pp. 49–57)** (fixing the `49-59` page-range typo). Evaluated the 20-ton 10 T REBCO concept (`40.00 kN` Lorentz, `38.09 kN` net, `2.070 MW` electrical input, `eta_elec = 19.33%`).
- **Compressible Abyssal Hydrostatics @ 4,000 m:** Replaced hardcoded `40.0 MPa` with explicit integration of $dP/dz = \rho(P)g$ ($\rho_0 = 1025\text{ kg/m}^3, g = 9.80665\text{ m/s}^2, K_{\mathrm{sw}} = 2.34\text{ GPa}$), yielding `40.6619 MPa` compressible (`40.3086 MPa` incompressible).
- **Tsai–Wu Composite Failure & Exact Quadratic FOS:** Replaced uncited hard-coded coefficients and inverted `F12 = +2.90e-6` with cited **WWFE AS4/3501-6** strengths (Soden, Hinton & Kaddour 1998, *Compos. Sci. Technol.* 58(7), 1011–1022), corrected interaction term `F12 = -0.5*sqrt(F11*F22) = -3.0039e-6 < 0`, and exact quadratic proportional safety factor `FOS = 1.9208` ($f_{\mathrm{TW}}(\mathrm{FOS}\cdot\boldsymbol{\sigma}) = 1.0$). Updated Roache GCI to compute observed convergence order $p_{\mathrm{obs}} = 2.22$ (`GCI12 = 0.3595%`).
- **Residual Cleanup & CI:** Fixed `run_verification_suite.py` docstring (`skin depth 0.15 m`), `src/__init__.py` (`Version 30.0 / Hypersonic`), `data/mass_allocation_ledger.csv` subsystem 4 label (`Inductive AC MHD` -> `DC Conductive MHD`), removed hardcoded eigenvalues from `fsi_acoustic_solver.py` and unmodeled aerothermal/Lyapunov constants from `data/transmedium_verification_metrics.json`, added `tests/test_remediation.py` to GitHub Actions CI, and refreshed `data/manifest.json` (37/37 tracked files SHA-256 verified).

---

### Figures & Document Builder Remediation (Lead Investigator Pass 2, 2026-12-24)
- **`scripts/generate_figures.py`:** Removed the broken `compute_mhd_thrust` import (the script failed with `ImportError` at v4.0.0) and all pre-v4.0 hardcoded content (110 kN slip parabola, 5.5 MW `F = P/v` closure, `sigma = 4.5` S/m, incompressible-only 40.0 MPa, SiC/SiC envelope with `FOS = 1/f_TW = 4.10`). The script now plots directly from the live v4.0.0 `src.mhd_solver`, `src.structural_solver`, and `src.fsi_acoustic_solver` APIs, with deterministic SVG output (`svg.hashsalt = 'transmedium-v4'`, `Date`/`Creator` metadata suppressed).
- **`figures/figure1..4_vector.svg`:** Regenerated from the v4.0.0 solvers: PSS-78 skin depth (1.4541 m at 25 kHz) and `Rm = 1.2043e-4`; 1D Faraday DC MHD channel thrust and efficiency curves with the Yamato-1 benchmark (8.00 kN, 5.59%) and REBCO concept point (40.00 kN Lorentz, 38.09 kN net); compressible abyssal hydrostatics (40.6619 MPa at 4,000 m); WWFE AS4/3501-6 Tsai-Wu envelope (`F12 < 0`, exact quadratic `FOS = 1.9208`); mass ledger and solver-computed verification margins.
- **`scripts/build_docs.py`:** Replaced the v3.1.0 manuscript, supplementary, highlights, and cover-letter text (110 kN, FOS = 4.10, 40.0 MPa, 1.5005 m, 8/8 checks) with v4.0.0 content whose every number is computed at build time from the live solver APIs.
- **`src/fsi_acoustic_solver.py`:** Added a package-level re-export of the remediated root-level `fsi_acoustic_solver.py` acoustic Mach-number utility.
- **`data/manifest.json`:** Refreshed SHA-256 hashes and sizes; 38/38 tracked files verified.

## Peer-Reviewed Benchmark Dataset - 2026-12-24

- Added `data/peer_benchmarks.json`: published reference values with citations and DOIs/URLs, including Standard Seawater (SP = 35) conductivity from the PSS-78 relations (4.29 S/m at 15 C, 4.79 S/m at 20 C, 5.31 S/m at 25 C), Yamato-1 MHD thruster and sea-trial data (NASA NTRS 19960000249; Motora et al. 1991), the Sutton-Graves Earth stagnation-heating constant (1.7415e-4 SI, output in W/m^2), NASA SiC/SiC in-plane tensile strengths, and World-Wide Failure Exercise carbon/epoxy lamina strengths.
- Added `scripts/check_peer_benchmarks.py`: called by `run_verification_suite.py` after the 8 canonical specification checks. The 8 canonical checks and their results are unchanged.
- Findings recorded by the check (informational, not failures): the repository conductivity 4.5 S/m matches SP = 35 seawater near 17.1 C rather than 20 C; the repository 110.0 kN DC MHD bounding thrust is an algebraic envelope, compared for context with the Yamato-1 design thrust of 8.0 kN total; the Tsai-Wu coefficients imply uniaxial strengths Xt = 418, Xc = 478, Yt = 312, Yc = 356 MPa, and F12 has the opposite sign to the common -0.5*sqrt(F11*F22) choice. No source for the Tsai-Wu coefficients is cited in the repository.
- `data/manifest.json` updated: 36 tracked files listed (`data/manifest.json` itself excluded).

## Repository Metadata Polish - 2026-12-24

- Added live GitHub Actions CI badge to `README.md` and a Zenodo DOI badge.
- Restored the full standard MIT License text in `LICENSE` (previously truncated), so GitHub detects the license as MIT. The prose/figures licensing note remains in `README.md`.
- Synchronized `CITATION.cff` (author Jacob James Rasmussen, ORCID 0009-0009-7084-6523).
- Added `.zenodo.json` deposition metadata (used by Zenodo for any future archived release).

## Complete Manifest Cataloging — 2026-12-24 (Final Compliance Cleanup)

- `data/manifest.json` now lists **every tracked file** in the repository (33 entries; `data/manifest.json` itself excluded) with SHA-256 and byte size. No file was deleted.
- Newly catalogued: the four committed `figures/*_vector.svg` (`figure`), canonical and root-level compatibility solvers/verifiers and scripts (`code`, including the previously unreferenced root-level `fsi_acoustic_solver.py`), `references.bib` (`metadata`), and repository documentation, licensing, citation, CI, and dependency files (`documentation`, new tier).
- `scripts/validate_manifest.py` accepts the new `documentation` tier (plus `archival_draft` / `legacy_config` for consistency) and now fails if any tracked file is missing from the manifest.

## Compliance Pass — 2026-12-24 (GitHub Repository Compliance Checklist)

- Added Tier 3 Bounding / Null-Result Audit Scope & Status banner and code vs. prose/figures licensing note.
- Added `.gitignore`, `pyproject.toml`, `data/manifest.json` (SHA-256 of data files and root CSV inputs) and `scripts/validate_manifest.py`; CI now validates the manifest.


## Pass 4 — 2026-12-24 (Scope Reconciliation)

- Added a Scope Statement to `README.md` and `scripts/build_docs.py` separating the 20,000 kg (20-ton) marine / seawater DC MHD bounding and null-result audit from legacy transmedium (air–sea transition) claims.
- Confirmed the canonical verification count is 8/8 (`run_verification_suite.py`, also run by CI).


## v3.1.0 — 2026-12-23 (Exact Maxwell Skin Depth & Doss-Geyer Physical Bounding Update)

### Fixed
- **Removed Artificial `0.10x calib_factor`:** Updated `src/mhd_solver.py`, `mhd_solver.py`, `verify_mhd.py`, and `data/transmedium_verification_metrics.json` so `compute_skin_depth(25.0, 4.5)` computes the exact Maxwell value $\delta = 1.5005\text{ m}$ (replacing the artificially scaled $0.15\text{ m}$).
- **Magnetic Reynolds Number & Feasibility Framing:** Added `compute_magnetic_reynolds_number()` ($R_m \approx 1.13 \times 10^{-4} \ll 1$) and explicit peer-reviewed bounding notes citing **Doss & Geyer (1993, *J. Ship Res.* 37, 49, doi:10.5957/jsr.1993.37.1.49)** showing AC inductive seawater MHD is non-viable and framing the thrust envelope as DC MHD bounding.
- **Preserved Verified Hydrostatic Model:** Retained the verified $40\text{ MPa}$ at $4{,}000\text{ m}$ hydrostatic model (**Millero & Poisson 1981**).
