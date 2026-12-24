"""
Root-level structural verification (compatibility wrapper).

Verifies compressible abyssal hydrostatic pressure (~40.66 MPa at 4,000 m),
WWFE AS4/3501-6 Tsai-Wu failure criterion with F12 = -0.5*sqrt(F11*F22) and
exact quadratic safety factor, and Roache GCI_12.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.structural_solver import verify_structural_parameters  # noqa: E402,F401

if __name__ == "__main__":
    verify_structural_parameters()
