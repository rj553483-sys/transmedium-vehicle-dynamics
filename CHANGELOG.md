# Changelog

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
