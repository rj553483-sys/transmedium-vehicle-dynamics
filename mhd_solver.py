"""
Root-level MHD solver (compatibility module).

Delegates to src/mhd_solver.py (v4.0.0): PSS-78 20 C seawater conductivity
(4.7918 S/m), exact Maxwell skin depth (1.4541 m at 25 kHz), Rm = 1.204e-4 << 1
AC inductive null result (Doss & Geyer 1993), and 1D Faraday DC MHD channel model
benchmarked against Yamato-1 (NASA NTRS 19960000249).
"""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.mhd_solver import (  # noqa: E402,F401
    SEAWATER_CONDUCTIVITY_20C_S_M,
    compute_dc_mhd_channel,
    compute_hartmann_number,
    compute_magnetic_reynolds_number,
    compute_skin_depth as _compute_skin_depth_khz,
    evaluate_rebco_design_point,
    evaluate_yamato1_benchmark,
)


def compute_skin_depth(f_hz=25000.0, sigma=SEAWATER_CONDUCTIVITY_20C_S_M, mu_r=1.0):
    """Legacy signature (frequency in Hz); returns exact Maxwell skin depth [m]."""
    return _compute_skin_depth_khz(np.asarray(f_hz) / 1e3, conductivity_S_m=sigma, mu_r=mu_r)


if __name__ == "__main__":
    yamato = evaluate_yamato1_benchmark()
    rebco = evaluate_rebco_design_point()
    print(f"Exact Maxwell Skin Depth (25 kHz, 4.7918 S/m): {float(compute_skin_depth()):.4f} m")
    print(f"Magnetic Reynolds Number Rm: {compute_magnetic_reynolds_number():.4e}")
    print(f"Yamato-1 Benchmark Thrust: {yamato['total_lorentz_thrust_kN']:.2f} kN (eta_elec={yamato['ideal_em_efficiency']*100:.2f}%)")
    print(f"20-ton REBCO DC MHD Net Thrust: {rebco['total_net_thrust_kN']:.2f} kN (P_elec={rebco['total_electrical_power_MW']:.3f} MW)")
