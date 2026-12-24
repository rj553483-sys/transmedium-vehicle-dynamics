"""
Seawater acoustic Mach number utility (package-level API, v4.0.0).

Loads the remediated root-level module `fsi_acoustic_solver.py` by file path (so the lookup can
never resolve to this package module itself) and re-exports its public API. That module computes
only the exact underwater acoustic Mach number M_w = v / c_w in 20 C, SP = 35 surface seawater
(c_w = 1521.5 m/s; Mackenzie 1981, JASA 70(3), 807-812). The fabricated legacy "eigenvalues"
previously returned by the root module remain removed.
"""

import importlib.util as _ilu
import os as _os

_ROOT_MODULE_PATH = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "fsi_acoustic_solver.py")
_spec = _ilu.spec_from_file_location("_root_fsi_acoustic_solver", _ROOT_MODULE_PATH)
_root = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_root)

SEAWATER_SOUND_SPEED_20C_M_S = _root.SEAWATER_SOUND_SPEED_20C_M_S
compute_water_mach = _root.compute_water_mach

__all__ = ["SEAWATER_SOUND_SPEED_20C_M_S", "compute_water_mach"]
