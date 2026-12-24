"""
Full verification suite for the marine seawater DC MHD bounding & composite audit package.

Canonical specification: data/transmedium_verification_metrics.json (Version 4.0.0):
  - Seawater conductivity (20 C, SP = 35): sigma = 4.7918 S/m (Lewis 1980 / Pawlowicz 2008)
  - Exact Maxwell skin depth @ 25 kHz: delta = 1.4541 m
  - Magnetic Reynolds number: Rm = 1.2043e-4 << 1 (AC inductive null result; Doss & Geyer 1993)
  - 1D Faraday DC MHD channel model benchmarked against Yamato-1 (4 T, 2,000 A -> 4 kN/thruster, 8 kN total)
    and evaluated at the 20-ton 10 T REBCO concept point (40.0 kN Lorentz, 38.09 kN net, 2.070 MW elec)
  - Compressible abyssal hydrostatic pressure @ 4,000 m: 40.6619 MPa (40.3086 MPa incompressible)
  - WWFE AS4/3501-6 Tsai-Wu failure criterion (Soden et al. 1998) with F12 = -0.5*sqrt(F11*F22) < 0
    and exact quadratic safety factor FOS = 1.9208 at Quadrant III (-158.5, -110.0, 0.0) MPa
  - Roache GCI_12 (observed order p) = 0.3595% <= 0.50%
  - Gross vehicle mass closure = 20,000.0 kg (100.00%)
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
    ("Seawater MHD propulsion & null-result solver (src)", [sys.executable, "-m", "src.mhd_solver"]),
    ("Hydrostatics & composite structural solver (src)", [sys.executable, "-m", "src.structural_solver"]),
    ("MHD verification (root wrapper)", [sys.executable, "verify_mhd.py"]),
    ("Structural verification (root wrapper)", [sys.executable, "verify_structural.py"]),
    ("Mass ledger audit", [sys.executable, "verify_mass_ledger.py"]),
    ("System closure", [sys.executable, "system_closure_verifier.py"]),
]


def load_spec():
    with open(SPEC_PATH) as f:
        return json.load(f)


def check_against_spec():
    """Cross-checks solver outputs and ledgers against the canonical v4.0.0 JSON specification."""
    from src.mhd_solver import (
        compute_magnetic_reynolds_number,
        compute_skin_depth,
        evaluate_rebco_design_point,
        evaluate_yamato1_benchmark,
    )
    from src.structural_solver import (
        compute_factor_of_safety,
        compute_fea_gci,
        compute_hydrostatic_pressure,
        compute_tsai_wu_metric,
        get_material_tsai_wu_coefficients,
    )
    import system_closure_verifier
    import verify_mass_ledger

    spec = load_spec()
    veh = spec["vehicle_architecture"]
    mhd = spec["mhd_propulsion"]
    st = spec["structural_composite"]

    delta = float(compute_skin_depth(mhd["rf_induction_frequency_kHz"]))
    rm = compute_magnetic_reynolds_number()
    yamato = evaluate_yamato1_benchmark()
    rebco = evaluate_rebco_design_point()
    p_comp = compute_hydrostatic_pressure(veh["operating_depth_m"], include_compressibility=True)
    coeffs = get_material_tsai_wu_coefficients(st["material"])
    s1, s2, t12 = st["quadrant_iii_stress_state_MPa"]
    f_tw = float(compute_tsai_wu_metric(s1, s2, t12, coeffs=coeffs))
    fos = float(compute_factor_of_safety(s1, s2, t12, coeffs=coeffs))
    gci = compute_fea_gci()
    total_mass, _ = system_closure_verifier.verify_closure()
    ledger_mass = float(verify_mass_ledger.load_mass_ledger()["Mass_kg"].sum())

    checks = [
        ("Skin depth @ 25 kHz (m)", delta, mhd["electromagnetic_skin_depth_m"], 1e-3),
        ("Magnetic Reynolds number Rm", rm, mhd["magnetic_reynolds_number_Rm"], 1e-6),
        ("Yamato-1 total Lorentz thrust (kN)", yamato["total_lorentz_thrust_kN"], mhd["yamato1_benchmark"]["total_lorentz_thrust_kN"], 1e-3),
        ("Yamato-1 ideal EM efficiency", yamato["ideal_em_efficiency"], mhd["yamato1_benchmark"]["ideal_em_efficiency"], 1e-3),
        ("REBCO DC MHD net thrust (kN)", rebco["total_net_thrust_kN"], mhd["rebco_concept_design_point"]["total_net_thrust_kN"], 1e-2),
        ("REBCO DC MHD elec power (MW)", rebco["total_electrical_power_MW"], mhd["rebco_concept_design_point"]["total_electrical_power_MW"], 1e-3),
        ("Hydrostatic pressure @ 4 km (MPa)", p_comp, veh["hydrostatic_pressure_compressible_MPa"], 1e-2),
        ("Tsai-Wu interaction F12 (MPa^-2)", coeffs["F12"], st["tsai_wu_coefficients"]["F12"], 1e-9),
        ("Tsai-Wu failure index f_TW", f_tw, st["tsai_wu_failure_index_f_TW"], 1e-3),
        ("Exact quadratic FOS", fos, st["exact_quadratic_factor_of_safety_FOS"], 1e-3),
        ("FEA GCI12 (%)", gci, st["fea_grid_convergence_index_gci12_pct"], 1e-2),
        ("Gross vehicle mass, closure (kg)", total_mass, veh["gross_vehicle_mass_kg"], 1e-6),
        ("Gross vehicle mass, ledger (kg)", ledger_mass, veh["gross_vehicle_mass_kg"], 1e-6),
    ]

    print("=== CANONICAL SPECIFICATION CROSS-CHECK (data/transmedium_verification_metrics.json, v4.0.0) ===")
    all_ok = True
    for name, value, target, tol in checks:
        ok = bool(np.isclose(value, target, atol=tol, rtol=0))
        all_ok &= ok
        print(f"  {name:<36}: {value:>12.6g}  (spec {target})  {'PASS' if ok else 'FAIL'}")
    if not all_ok:
        raise AssertionError("One or more canonical specification checks FAILED.")
    print(f"ALL {len(checks)}/{len(checks)} CANONICAL SPECIFICATION CHECKS PASSED.\n")


def run_all():
    print("Executing complete verification suite...\n")
    for label, cmd in SUITE_STEPS:
        print(f"--- {label}: {' '.join(os.path.basename(c) for c in cmd)} ---")
        subprocess.run(cmd, check=True, cwd=REPO_ROOT)
    check_against_spec()
    from scripts import check_peer_benchmarks
    if check_peer_benchmarks.main() != 0:
        raise AssertionError("Peer-benchmark check FAILED.")
    print("ALL VERIFICATION SUITES COMPLETED SUCCESSFULLY.\n")


if __name__ == "__main__":
    run_all()
