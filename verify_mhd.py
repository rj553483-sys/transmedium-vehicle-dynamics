"""
Root-level MHD verification (compatibility wrapper).

Verifies PSS-78 20 C seawater conductivity (4.7918 S/m), exact Maxwell skin depth
(1.4541 m at 25 kHz), Rm = 1.204e-4 << 1 (Doss & Geyer 1993), Yamato-1 4 T / 8 kN
benchmark, and 20-ton REBCO DC MHD channel model.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.mhd_solver import verify_mhd_parameters  # noqa: E402,F401

if __name__ == "__main__":
    verify_mhd_parameters()
