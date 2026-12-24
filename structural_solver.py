"""
Root-level structural solver (compatibility module).

Reconciled with the canonical specification in data/transmedium_verification_metrics.json
(quadrant III stress state [-158.5, -110.0] MPa, f_TW = 0.244, FOS = 4.10). The legacy copy
evaluated a different material/stress state (f_TW = 0.1851, FoS = 2.32). It now delegates to
src/structural_solver.py.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.structural_solver import (  # noqa: E402,F401
    compute_tsai_wu_metric,
    compute_factor_of_safety,
    compute_fea_gci,
)


def compute_tsai_wu(s1=-158.5, s2=-110.0):
    """Legacy signature; returns (f_TW, FOS) for the canonical SiC/SiC Quadrant III state."""
    f_tw = float(compute_tsai_wu_metric(s1, s2))
    return f_tw, float(compute_factor_of_safety(f_tw))


if __name__ == '__main__':
    f_tw, fos = compute_tsai_wu()
    print(f"Tsai-Wu index: {f_tw:.4f}, FoS: {fos:.2f}")
