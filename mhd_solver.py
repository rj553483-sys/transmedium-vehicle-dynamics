"""
Root-level MHD solver (compatibility module).

Delegates to src/mhd_solver.py using the exact Maxwell skin depth
(delta = 1.5005 m at 25 kHz, sigma = 4.5 S/m) and DC MHD bounding envelope
(Rm ~ 1.13e-4 << 1 per Doss & Geyer 1993).
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.mhd_solver import (  # noqa: E402,F401
    compute_mhd_thrust,
    compute_skin_depth as _compute_skin_depth_khz,
    compute_magnetic_reynolds_number,
    compute_hartmann_number,
)

PEAK_THRUST_KN = 110.0


def compute_skin_depth(f_hz=25000.0, sigma=4.5, mu_r=1.0):
    """Legacy signature (frequency in Hz); returns exact Maxwell skin depth (m)."""
    return _compute_skin_depth_khz(np.asarray(f_hz) / 1e3, conductivity_S_m=sigma, mu_r=mu_r)


def compute_thrust(s, F_peak=PEAK_THRUST_KN, s_opt=0.33):
    """Legacy signature; DC MHD bounding thrust envelope (kN), peak 110.0 kN at s = 0.33."""
    return compute_mhd_thrust(s, peak_thrust_kN=F_peak, optimal_slip=s_opt)


if __name__ == '__main__':
    print(f"Exact Maxwell Skin Depth: {float(compute_skin_depth()):.4f} m")
    print(f"Magnetic Reynolds Number Rm: {compute_magnetic_reynolds_number():.3e}")
    print(f"DC Bounding Peak Thrust: {float(compute_thrust(0.33)):.1f} kN")
