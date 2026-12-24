"""
Root-level MHD verification (compatibility wrapper).

Verifies exact Maxwell skin depth (1.5005 m at 25 kHz, sigma = 4.5 S/m),
Rm ~ 1.13e-4 << 1 (Doss & Geyer 1993), Ha = 120, and DC MHD bounding thrust 110.0 kN.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.mhd_solver import verify_mhd_parameters  # noqa: E402,F401

if __name__ == '__main__':
    verify_mhd_parameters()
