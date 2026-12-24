"""
Root-level MHD verification (compatibility wrapper).

The previous version verified a superseded parameter set (skin depth 1.5005 m, Ha = 288,
100 kN thrust -> 5.0 MW). It now runs the canonical src/mhd_solver verification, which checks
against data/transmedium_verification_metrics.json: peak thrust 110.0 kN, skin depth 0.15 m,
Hartmann number 120.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.mhd_solver import verify_mhd_parameters  # noqa: E402,F401

if __name__ == '__main__':
    verify_mhd_parameters()
