"""
Root-level structural solver (compatibility module).

Delegates to src/structural_solver.py (v4.0.0): compressible abyssal hydrostatics
at 4,000 m (~40.66 MPa), WWFE AS4/3501-6 Tsai-Wu failure criterion with corrected
F12 = -0.5*sqrt(F11*F22) and exact quadratic safety factor, and Roache GCI.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.structural_solver import (  # noqa: E402,F401
    compute_factor_of_safety,
    compute_fea_gci,
    compute_hydrostatic_pressure,
    compute_tsai_wu_coefficients,
    compute_tsai_wu_metric,
    get_material_tsai_wu_coefficients,
)


def compute_tsai_wu(s1=-158.5, s2=-110.0, tau12=0.0):
    """Returns (f_TW, FOS) for WWFE AS4/3501-6 under Quadrant III biaxial compression."""
    f_tw = float(compute_tsai_wu_metric(s1, s2, tau12))
    fos = float(compute_factor_of_safety(s1, s2, tau12))
    return f_tw, fos


if __name__ == "__main__":
    p_mpa = compute_hydrostatic_pressure(4000.0)
    f_tw, fos = compute_tsai_wu()
    print(f"Hydrostatic pressure @ 4,000 m: {p_mpa:.4f} MPa")
    print(f"WWFE AS4/3501-6 Tsai-Wu index: {f_tw:.4f}, Exact FoS: {fos:.4f}")
