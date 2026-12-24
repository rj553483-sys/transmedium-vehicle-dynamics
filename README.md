# Full-Volume Magnetohydrodynamic Trans-Medium Propulsion Dynamics
**Open-Source Numerical Solvers and Verification Suite**

- **Author**: Mr. Jacob James Rasmussen
- **ORCID**: 0009-0009-7084-6523
- **Affiliation**: STEM Transfer Student, Chippewa Valley Technical College (CVTC)
- **OSF DOI**: 10.17605/OSF.IO/D3NT6
- **Repository**: rj553483-sys/transmedium-vehicle-dynamics

## Quick Start
```bash
pip install -r requirements.txt
python3 run_verification_suite.py
```

---

## Peer-Reviewed Physical Feasibility & Bounding Scope Note (v3.1.0)

1. **Exact Maxwell RF Skin Depth:** The artificial `0.10x calib_factor` has been removed from `src/mhd_solver.py`. At $f = 25\text{ kHz}$ and seawater conductivity $\sigma = 4.5\text{ S/m}$, Maxwell's equations yield the exact electromagnetic skin depth $\delta = (\pi f \mu_0 \sigma)^{-1/2} = 1.5005\text{ m}$ (not $0.15\text{ m}$).
2. **AC Inductive vs. DC Conductive MHD Regime:** For seawater ($\sigma = 4.5\text{ S/m}$, $v = 10\text{ m/s}$, $L = 2.0\text{ m}$), the magnetic Reynolds number is $R_m = \mu_0 \sigma v L \approx 1.13 \times 10^{-4} \ll 1$. Per **Doss & Geyer (1993, *Journal of Ship Research*, 37(1), 49–59, doi:10.5957/jsr.1993.37.1.49)**, $R_m \ll 1$ renders AC inductive traveling-wave seawater MHD propulsion physically non-viable due to negligible inductive coupling. The propulsion envelope in this repository is therefore framed strictly as a **DC conductive MHD bounding analysis**.
3. **Verified Hydrostatic Model:** The $40\text{ MPa}$ hydrostatic pressure boundary at $4{,}000\text{ m}$ ocean depth remains verified against the international seawater equation of state (**Millero & Poisson 1981, *Deep Sea Research Part A*, 28(6), 625–629**).
