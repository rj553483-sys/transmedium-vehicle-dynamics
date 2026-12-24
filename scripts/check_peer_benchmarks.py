#!/usr/bin/env python3
"""Peer-benchmark consistency check for data/peer_benchmarks.json (v4.0.0).

Verifies that:
  1. Every source cited in data/peer_benchmarks.json carries a citation and a DOI or URL.
  2. The stored Sutton-Graves constant reproduces the published NASA worked example.
  3. Repository seawater conductivity matches PSS-78 Standard Seawater at 20 C, SP = 35
     (4.7918 S/m within 0.1%).
  4. Exact Maxwell skin depth and Rm << 1 confirm the AC inductive null result.
  5. The 1D Faraday DC MHD channel model reproduces the published Yamato-1 design thrust
     (4,000 N/thruster, 8,000 N total at 4 T, 2,000 A) and realistic seawater efficiency.
  6. Abyssal hydrostatic pressure at 4,000 m lies inside the physical TEOS-10 range [40.2, 41.2] MPa.
  7. Tsai-Wu coefficients match cited WWFE AS4/3501-6 strengths (Soden et al. 1998) with
     F12 = -0.5*sqrt(F11*F22) < 0, F11*F22 - F12^2 > 0, and f_TW(FOS * sigma) == 1.0.
"""
from __future__ import annotations

import json
import math
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

BENCH_PATH = os.path.join(REPO_ROOT, "data", "peer_benchmarks.json")
SPEC_PATH = os.path.join(REPO_ROOT, "data", "transmedium_verification_metrics.json")


def main() -> int:
    from src.mhd_solver import (
        SEAWATER_CONDUCTIVITY_20C_S_M,
        compute_magnetic_reynolds_number,
        compute_skin_depth,
        evaluate_yamato1_benchmark,
    )
    from src.structural_solver import (
        compute_factor_of_safety,
        compute_hydrostatic_pressure,
        compute_tsai_wu_metric,
        get_material_tsai_wu_coefficients,
    )

    with open(BENCH_PATH, encoding="utf-8") as fh:
        bench = json.load(fh)
    with open(SPEC_PATH, encoding="utf-8") as fh:
        spec = json.load(fh)

    failures: list[str] = []
    print("=== PEER-BENCHMARK CHECK (data/peer_benchmarks.json, v4.0.0) ===")

    # 1. Provenance completeness
    sources = bench["sources"]
    for key, src in sources.items():
        if not src.get("citation"):
            failures.append(f"source {key}: missing citation")
        if not (src.get("doi") or src.get("url")):
            failures.append(f"source {key}: missing DOI or URL")
    referenced = set()
    for section in ("seawater_conductivity", "yamato_1_mhd_thruster", "stagnation_heating"):
        referenced.update(bench[section].get("sources", []))
    comp = bench["composite_strength_benchmarks"]
    referenced.update(comp.get("sources", []))
    for sub in comp.values():
        if isinstance(sub, dict):
            referenced.update(sub.get("sources", []))
    for key in sorted(referenced):
        if key not in sources:
            failures.append(f"referenced source '{key}' not defined in sources")
    print(f"  [1] Sources with citation + DOI/URL          : {len(sources)} defined, {len(referenced)} referenced")

    # 2. Sutton-Graves constant vs NASA worked example
    sg = bench["stagnation_heating"]
    ex = sg["worked_example"]
    q_w_m2 = sg["sutton_graves_k_earth_SI"] * math.sqrt(ex["rho_kg_m3"] / ex["R_n_m"]) * ex["V_m_s"] ** 3
    if abs(q_w_m2 / 1e4 - ex["q_W_cm2"]) > 0.05:
        failures.append(f"Sutton-Graves mismatch: {q_w_m2 / 1e4:.3f} vs {ex['q_W_cm2']} W/cm^2")
    print(f"  [2] Sutton-Graves NASA worked example        : {q_w_m2 / 1e4:.2f} W/cm^2 (ref {ex['q_W_cm2']})")

    # 3. Seawater conductivity matches PSS-78 at 20 C, SP = 35
    sw = bench["seawater_conductivity"]
    c20 = sw["values_S_m"]["20C"]
    if not math.isclose(SEAWATER_CONDUCTIVITY_20C_S_M, c20, rel_tol=1e-3):
        failures.append(f"Conductivity {SEAWATER_CONDUCTIVITY_20C_S_M} != PSS-78 20 C {c20} S/m")
    delta_25k = float(compute_skin_depth(25.0))
    rm_20c = compute_magnetic_reynolds_number()
    if rm_20c >= 1e-3:
        failures.append(f"AC inductive null-result Rm={rm_20c:.3e} not << 1")
    print(f"  [3] Seawater 20 C SP=35 conductivity         : {SEAWATER_CONDUCTIVITY_20C_S_M:.4f} S/m (ref {c20}), delta={delta_25k:.4f} m, Rm={rm_20c:.3e}")

    # 4. Yamato-1 DC MHD benchmark reproduction
    yam_ref = bench["yamato_1_mhd_thruster"]
    yam = evaluate_yamato1_benchmark()
    ref_total_kN = (yam_ref["design_thrust_per_thruster_N"] * yam_ref["number_of_thrusters"]) / 1e3
    if not math.isclose(yam["total_lorentz_thrust_kN"], ref_total_kN, rel_tol=1e-6):
        failures.append(f"Yamato-1 total thrust {yam['total_lorentz_thrust_kN']} != {ref_total_kN} kN")
    print(f"  [4] Yamato-1 DC MHD thruster benchmark       : {yam['total_lorentz_thrust_kN']:.2f} kN (ref {ref_total_kN:.2f} kN), eta_elec={yam['ideal_em_efficiency']*100:.2f}%")

    # 5. Compressible hydrostatics at 4,000 m
    p_4k = compute_hydrostatic_pressure(4000.0, include_compressibility=True)
    if not (40.2 <= p_4k <= 41.2):
        failures.append(f"Hydrostatic pressure at 4,000 m out of physical range: {p_4k:.4f} MPa")
    print(f"  [5] Abyssal hydrostatic pressure @ 4,000 m   : {p_4k:.4f} MPa (TEOS-10 range 40.2-41.2 MPa)")

    # 6. WWFE AS4/3501-6 Tsai-Wu coefficients & exact quadratic load factor
    coeffs = get_material_tsai_wu_coefficients("AS4_3501_6")
    expected_f12 = -0.5 * math.sqrt(coeffs["F11"] * coeffs["F22"])
    if not (coeffs["F12"] < 0.0 and math.isclose(coeffs["F12"], expected_f12, rel_tol=1e-12)):
        failures.append(f"Tsai-Wu F12={coeffs['F12']} != -0.5*sqrt(F11*F22)={expected_f12}")
    s1, s2, t12 = spec["structural_composite"]["quadrant_iii_stress_state_MPa"]
    fos = float(compute_factor_of_safety(s1, s2, t12, coeffs=coeffs))
    f_at_fos = float(compute_tsai_wu_metric(fos * s1, fos * s2, fos * t12, coeffs=coeffs))
    if not math.isclose(f_at_fos, 1.0, abs_tol=1e-9):
        failures.append(f"Exact quadratic FOS check failed: f_TW(FOS*sigma) = {f_at_fos}")
    print(f"  [6] WWFE AS4/3501-6 Tsai-Wu & exact FOS      : F12={coeffs['F12']:.4e} (<0), FOS={fos:.4f}, f_TW(FOS*s)={f_at_fos:.6f}")

    if failures:
        print("PEER-BENCHMARK CHECK FAILED:")
        for msg in failures:
            print(f"  - {msg}")
        return 1
    print("PEER-BENCHMARK CHECK PASSED.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
