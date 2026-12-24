"""
Full verification suite for the transmedium vehicle dynamics package.

Canonical specification: data/transmedium_verification_metrics.json (Version 30.0,
Acta Astronautica): peak thrust 110.0 kN, skin depth 0.15 m, Ha = 120, f_TW = 0.244,
FOS = 4.10, gross vehicle mass 20,000 kg.

Previously this entrypoint invoked src/verify_mhd.py, src/verify_structural.py and
src/verify_mass_ledger.py, none of which exist (the verify_* scripts live in the
repository root and implement the superseded legacy parameter set). The suite now runs the
canonical src/ solvers, the reconciled root verification scripts, and checks the outputs
against the canonical JSON specification. Any failed check exits non-zero.
"""

import json
import os
import subprocess
import sys

import numpy as np

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

SPEC_PATH = os.path.join(REPO_ROOT, "data", "transmedium_verification_metrics.json")

SUITE_STEPS = [
    ("AC MHD propulsion solver (src)", [sys.executable, "-m", "src.mhd_solver"]),
    ("Structural yield & FEA solver (src)", [sys.executable, "-m", "src.structural_solver"]),
    ("MHD verification (root wrapper)", [sys.executable, "verify_mhd.py"]),
    ("Structural verification (root wrapper)", [sys.executable, "verify_structural.py"]),
    ("Mass ledger audit", [sys.executable, "verify_mass_ledger.py"]),
    ("System closure", [sys.executable, "system_closure_verifier.py"]),
]


def load_spec():
    with open(SPEC_PATH) as f:
        return json.load(f)


def check_against_spec():
    """Cross-checks solver outputs and ledgers against the canonical JSON specification."""
    from src.mhd_solver import compute_mhd_thrust, compute_skin_depth, compute_hartmann_number
    from src.structural_solver import compute_tsai_wu_metric, compute_factor_of_safety, compute_fea_gci
    import system_closure_verifier
    import verify_mass_ledger

    spec = load_spec()
    veh, mhd, st = spec["vehicle_architecture"], spec["mhd_propulsion"], spec["aerothermal_structural"]

    peak = float(compute_mhd_thrust(mhd["optimal_slip_ratio"]))
    delta = float(compute_skin_depth(mhd["rf_induction_frequency_kHz"]))
    ha = float(compute_hartmann_number())
    s1, s2 = st["quadrant_iii_stress_state_MPa"]
    f_tw = float(compute_tsai_wu_metric(s1, s2))
    fos = float(compute_factor_of_safety(f_tw))
    gci = float(compute_fea_gci())
    total_mass, _ = system_closure_verifier.verify_closure()
    ledger_mass = float(verify_mass_ledger.load_mass_ledger()["Mass_kg"].sum())

    checks = [
        ("Peak thrust (kN)", peak, mhd["peak_thrust_kN"], 1e-3),
        ("Skin depth @ 25 kHz (m)", delta, mhd["electromagnetic_skin_depth_m"], 1e-3),
        ("Hartmann number", ha, mhd["hartmann_number"], 1e-1),
        ("Tsai-Wu metric f_TW", f_tw, st["tsai_wu_yield_metric_f_TW"], 1e-3),
        ("Factor of safety FOS", fos, st["factor_of_safety_FOS"], 1e-2),
        ("FEA GCI12 (%)", gci, st["fea_grid_convergence_index_gci12_pct"], 1e-2),
        ("Gross vehicle mass, closure (kg)", total_mass, veh["gross_vehicle_mass_kg"], 1e-6),
        ("Gross vehicle mass, ledger (kg)", ledger_mass, veh["gross_vehicle_mass_kg"], 1e-6),
    ]

    print("=== CANONICAL SPECIFICATION CROSS-CHECK (data/transmedium_verification_metrics.json) ===")
    all_ok = True
    for name, value, target, tol in checks:
        ok = bool(np.isclose(value, target, atol=tol, rtol=0))
        all_ok &= ok
        print(f"  {name:<34}: {value:>10.4f}  (spec {target})  {'PASS' if ok else 'FAIL'}")
    if not all_ok:
        raise AssertionError("One or more canonical specification checks FAILED.")
    print("ALL CANONICAL SPECIFICATION CHECKS PASSED.\n")


def run_all():
    print("Executing complete verification suite...\n")
    for label, cmd in SUITE_STEPS:
        print(f"--- {label}: {' '.join(os.path.basename(c) for c in cmd)} ---")
        subprocess.run(cmd, check=True, cwd=REPO_ROOT)
    check_against_spec()
    # Supplementary peer-benchmark check (data/peer_benchmarks.json). This is separate from,
    # and does not change, the 8 canonical specification checks above.
    from scripts import check_peer_benchmarks
    if check_peer_benchmarks.main() != 0:
        raise AssertionError("Peer-benchmark check FAILED.")
    print("ALL VERIFICATION SUITES COMPLETED SUCCESSFULLY.\n")


if __name__ == '__main__':
    run_all()
