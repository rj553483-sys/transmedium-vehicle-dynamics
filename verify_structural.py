"""
Root-level structural verification (compatibility wrapper).

The previous version verified a superseded state (f_TW = 0.1851, FoS = 2.32). It now runs the
canonical src/structural_solver verification, which checks against
data/transmedium_verification_metrics.json: f_TW = 0.244, FOS = 4.10, GCI12 = 0.42%.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.structural_solver import verify_structural_parameters  # noqa: E402,F401

if __name__ == '__main__':
    verify_structural_parameters()
