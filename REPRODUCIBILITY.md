# Reproducibility Map — Marine DC MHD Propulsion Bounding Audit v4.0.1

Repository slug (archival): `transmedium-vehicle-dynamics`. The manuscript and release PDF are packaged as `docs/Marine_DC_MHD_Propulsion_Bounding_Audit.pdf`.

Author: Jacob J. Rasmussen — Independent Researcher, Wisconsin, USA (ORCID 0009-0009-7084-6523)

## Environment

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python scripts/validate_manifest.py
```

## Artifact map

| Artifact | Generator | Inputs | Command |
|---|---|---|---|
| `figures/figure1_vector.svg` — Figure 1, skin depth and Rm | `scripts/generate_figures.py` | `src/mhd_solver.py` | `python scripts/generate_figures.py` |
| `figures/figure2_vector.svg` — Figure 2 | `scripts/generate_figures.py` | `src/mhd_solver.py`, `mhd_thrust_data.csv` | `python scripts/generate_figures.py` |
| `figures/figure3_vector.svg` — Figure 3 | `scripts/generate_figures.py` | `src/structural_solver.py` | `python scripts/generate_figures.py` |
| `figures/figure4_vector.svg` — Figure 4 | `scripts/generate_figures.py` | `src/fsi_acoustic_solver.py`, `aerothermal_envelope_data.csv` | `python scripts/generate_figures.py` |
| Manuscript tables (computed at build time) | `scripts/build_docs.py` | `src/mhd_solver.py`, `src/structural_solver.py`, `src/fsi_acoustic_solver.py`, `data/mass_allocation_ledger.csv` | `python scripts/build_docs.py` |
| `docs/Main_Manuscript.pdf` and `docs/Marine_DC_MHD_Propulsion_Bounding_Audit.pdf` (identical bytes) | `scripts/build_docs.py` | `figures/*_vector.svg` | `python scripts/build_docs.py && cp docs/Main_Manuscript.pdf docs/Marine_DC_MHD_Propulsion_Bounding_Audit.pdf` |

v4.0.1 renames manuscript running headers and the release artifact away from "transmedium"; numerical content is unchanged.
