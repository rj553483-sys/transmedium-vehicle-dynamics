"""
Root-level MHD solver (compatibility module).

Reconciled with the canonical specification in data/transmedium_verification_metrics.json
(peak_thrust_kN = 110.0, electromagnetic_skin_depth_m = 0.15). This legacy copy previously
used F_peak = 100.0 kN and an uncalibrated skin depth of 1.5005 m, contradicting src/mhd_solver.py.
It now delegates to the canonical src implementation so both locations agree.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.mhd_solver import (  # noqa: E402,F401
    compute_mhd_thrust,
    compute_skin_depth as _compute_skin_depth_khz,
    compute_hartmann_number,
)

PEAK_THRUST_KN = 110.0  # canonical peak_thrust_kN


def compute_skin_depth(f_hz=25000.0, sigma=4.5, mu_r=1.0):
    """Legacy signature (frequency in Hz); returns the calibrated canonical skin depth (m)."""
    return _compute_skin_depth_khz(np.asarray(f_hz) / 1e3, conductivity_S_m=sigma, mu_r=mu_r)


def compute_thrust(s, F_peak=PEAK_THRUST_KN, s_opt=0.33):
    """Legacy signature; traveling-wave thrust parabola (kN), peak 110.0 kN at s = 0.33."""
    return compute_mhd_thrust(s, peak_thrust_kN=F_peak, optimal_slip=s_opt)


if __name__ == '__main__':
    print(f"Skin Depth: {float(compute_skin_depth()):.4f} m")
    print(f"Peak Thrust: {float(compute_thrust(0.33)):.1f} kN")
