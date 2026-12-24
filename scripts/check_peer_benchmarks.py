#!/usr/bin/env python3
"""Peer-benchmark consistency check for data/peer_benchmarks.json.

This check is SEPARATE from the 8 canonical specification checks in
run_verification_suite.py. It does not change, add to, or relax any canonical check.
It verifies that:

  1. every source cited in data/peer_benchmarks.json carries a citation and a DOI or URL;
  2. the stored Sutton-Graves constant reproduces the published NASA worked example;
  3. the repository seawater conductivity lies inside the published Standard Seawater
     (SP = 35) conductivity range from 15 C to 25 C;
  4. the exact Maxwell skin depth and magnetic Reynolds number recomputed with the
     repository conductivity and with the published 20 C / SP = 35 conductivity are
     reported side by side (informational);
  5. the repository 110 kN DC MHD bounding thrust is reported against the Yamato-1
     design thrust (informational comparison, different vehicles);
  6. the uniaxial strengths implied by the repository Tsai-Wu coefficients are reported
     against published SiC/SiC in-plane tensile strengths (informational).

Informational comparisons never fail the build; structural/arithmetic inconsistencies do.
Exit status 0 = check passed, 1 = failed.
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


def implied_uniaxial_strengths(f_lin: float, f_quad: float) -> tuple[float, float]:
    """Solve f_lin = 1/Xt - 1/Xc and f_quad = 1/(Xt*Xc) for (Xt, Xc) in MPa."""
    product = 1.0 / f_quad
    diff = f_lin * product  # Xc - Xt
    total = math.sqrt(4.0 * product + diff * diff)  # Xc + Xt
    return (total - diff) / 2.0, (total + diff) / 2.0


def main() -> int:
    from src.mhd_solver import compute_skin_depth, compute_magnetic_reynolds_number

    with open(BENCH_PATH, encoding="utf-8") as fh:
        bench = json.load(fh)
    with open(SPEC_PATH, encoding="utf-8") as fh:
        spec = json.load(fh)

    failures: list[str] = []
    print("=== PEER-BENCHMARK CHECK (data/peer_benchmarks.json; separate from the 8 canonical checks) ===")

    # 1. Provenance completeness.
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

    # 2. Sutton-Graves constant vs published NASA worked example.
    sg = bench["stagnation_heating"]
    ex = sg["worked_example"]
    q_cm2 = sg["sutton_graves_k_earth_SI"] * math.sqrt(ex["rho_kg_m3"] / ex["R_n_m"]) * ex["V_m_s"] ** 3
    ok = abs(q_cm2 / 1e4 - ex["q_W_cm2"]) <= 0.05
    if not ok:
        failures.append(f"Sutton-Graves worked example mismatch: {q_cm2 / 1e4:.3f} vs {ex['q_W_cm2']} W/cm^2")
    if not math.isclose(sg["sutton_graves_k_earth_SI_for_W_cm2"], sg["sutton_graves_k_earth_SI"] * 1e-4, rel_tol=1e-12):
        failures.append("Sutton-Graves W/cm^2 constant is not 1e-4 x the W/m^2 constant")
    print(f"  [2] Sutton-Graves k={sg['sutton_graves_k_earth_SI']:.4e} (W/m^2)  : example {q_cm2:.4g} W/m^2 = {q_cm2/1e4:.2f} W/cm^2"
          f" (published {ex['q_W_cm2']})  {'PASS' if ok else 'FAIL'}")
    print("      Legacy aerothermal_envelope_data.csv is not checked: it is not referenced by the canonical suite.")

    # 3. Repository conductivity inside published Standard Seawater range.
    sw = bench["seawater_conductivity"]
    sigma_repo = float(spec["mhd_propulsion"]["seawater_conductivity_S_m"])
    lo, hi = sw["values_S_m"]["15C"], sw["values_S_m"]["25C"]
    ok = lo <= sigma_repo <= hi
    if not ok:
        failures.append(f"repository conductivity {sigma_repo} S/m outside published range [{lo}, {hi}]")
    if not math.isclose(sigma_repo, sw["repo_value_S_m"], rel_tol=0, abs_tol=1e-12):
        failures.append("peer_benchmarks repo_value_S_m does not match canonical spec conductivity")
    print(f"  [3] Seawater conductivity                    : repo {sigma_repo} S/m; SP=35 published"
          f" {lo} (15 C) - {hi} (25 C) S/m; 20 C = {sw['values_S_m']['20C']} S/m  {'PASS' if ok else 'FAIL'}")
    print(f"      Note: {sigma_repo} S/m corresponds to SP=35 at about"
          f" {sw['temperature_C_at_which_SP35_conductivity_equals_4p5_S_m']} C, not 20 C.")

    # 4. Skin depth and Rm at repository vs published 20 C conductivity (informational).
    f_khz = float(spec["mhd_propulsion"]["rf_induction_frequency_kHz"])
    sigma_20 = sw["values_S_m"]["20C"]
    d_repo = float(compute_skin_depth(f_khz, conductivity_S_m=sigma_repo))
    d_20 = float(compute_skin_depth(f_khz, conductivity_S_m=sigma_20))
    rm_repo = compute_magnetic_reynolds_number(conductivity_S_m=sigma_repo)
    rm_20 = compute_magnetic_reynolds_number(conductivity_S_m=sigma_20)
    ok = math.isclose(d_repo, float(spec["mhd_propulsion"]["electromagnetic_skin_depth_m"]), abs_tol=1e-3)
    if not ok:
        failures.append("skin depth recomputed at repository conductivity does not match canonical spec")
    print(f"  [4] Skin depth @ {f_khz:g} kHz                     : {d_repo:.4f} m (repo sigma) vs {d_20:.4f} m"
          f" (20 C sigma)  {'PASS' if ok else 'FAIL'}")
    print(f"      Rm (v=10 m/s, L=2 m)                     : {rm_repo:.3e} (repo sigma) vs {rm_20:.3e} (20 C sigma);"
          f" both << 1 (AC inductive null result unchanged)")

    # 5. Thrust envelope vs Yamato-1 (informational).
    y = bench["yamato_1_mhd_thruster"]
    thrust_repo_kn = float(spec["mhd_propulsion"]["peak_thrust_kN"])
    yamato_total_kn = y["number_of_thrusters"] * y["design_thrust_per_thruster_N"] / 1e3
    print(f"  [5] DC MHD bounding thrust (informational)   : repo {thrust_repo_kn:.1f} kN vs Yamato-1 design"
          f" {yamato_total_kn:.1f} kN total ({y['number_of_thrusters']} x {y['design_thrust_per_thruster_N']/1e3:.1f} kN,"
          f" {y['design_field_at_duct_center_T']:.1f} T, {y['ship_displacement_t']} t ship)")

    # 6. Tsai-Wu implied strengths vs published SiC/SiC tension data (informational).
    from src.structural_solver import compute_tsai_wu_metric  # noqa: F401  (import verifies module availability)
    c = comp["repo_tsai_wu_coefficients"]
    x_t, x_c = implied_uniaxial_strengths(c["F1"], c["F11"])
    y_t, y_c = implied_uniaxial_strengths(c["F2"], c["F22"])
    sic = comp["sic_sic_2d_woven_in_plane_tension_RT"]
    uts_vals = [v[0] for v in sic["bhatt_kiser_2021_UTS_MPa"].values()] + list(sic["dicarlo_2004_UTS_20C_MPa"].values())
    f12_typical = -0.5 * math.sqrt(c["F11"] * c["F22"])
    print(f"  [6] Tsai-Wu implied strengths (informational): Xt={x_t:.1f}, Xc={x_c:.1f}, Yt={y_t:.1f}, Yc={y_c:.1f} MPa")
    print(f"      Published SiC/SiC in-plane UTS range     : {min(uts_vals)}-{max(uts_vals)} MPa (NASA TM/report data)")
    print(f"      F12 = {c['F12']:.4e}; typical -0.5*sqrt(F11*F22) = {f12_typical:.4e} (opposite sign; undocumented)")

    if failures:
        print("PEER-BENCHMARK CHECK FAILED:")
        for f in failures:
            print("  - " + f)
        return 1
    print("PEER-BENCHMARK CHECK PASSED.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
