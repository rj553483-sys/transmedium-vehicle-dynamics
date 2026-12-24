"""Unit & physical-invariant test suite for v4.0.0 marine MHD & composite remediation."""

import math

from src.mhd_solver import (
    SEAWATER_CONDUCTIVITY_20C_S_M,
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


def test_seawater_conductivity_and_ac_null_result():
    assert math.isclose(SEAWATER_CONDUCTIVITY_20C_S_M, 4.7918, rel_tol=1e-4)
    delta = float(compute_skin_depth(25.0))
    assert math.isclose(delta, 1.4541, abs_tol=1e-3)
    rm = compute_magnetic_reynolds_number(v_m_s=10.0, L_m=2.0)
    assert math.isclose(rm, 1.2043e-4, rel_tol=1e-3)
    assert rm < 1e-3  # AC inductive seawater MHD null result (Doss & Geyer 1993)


def test_dc_mhd_channel_yamato1_benchmark():
    yam = evaluate_yamato1_benchmark()
    assert math.isclose(yam["lorentz_thrust_per_thruster_N"], 4000.0, rel_tol=1e-9)
    assert math.isclose(yam["total_lorentz_thrust_kN"], 8.0, rel_tol=1e-9)
    expected_pj = (2000.0 ** 2) / (SEAWATER_CONDUCTIVITY_20C_S_M * 1.5 / 0.5) / 1e6
    assert math.isclose(yam["joule_power_per_thruster_MW"], expected_pj, rel_tol=1e-12)
    expected_eta = 4.1156 / (4.1156 + 2000.0 / (SEAWATER_CONDUCTIVITY_20C_S_M * 4.0 * 1.5))
    assert math.isclose(yam["ideal_em_efficiency"], expected_eta, rel_tol=1e-12)
    assert 0.01 < yam["overall_duct_efficiency"] < yam["ideal_em_efficiency"] < 0.10


def test_dc_mhd_rebco_design_point_and_drag_losses():
    rebco = evaluate_rebco_design_point()
    assert math.isclose(rebco["total_lorentz_thrust_kN"], 40.0, rel_tol=1e-9)
    assert rebco["friction_drag_per_thruster_N"] > 0.0
    assert rebco["hartmann_drag_per_thruster_N"] > 0.0
    assert rebco["total_net_thrust_kN"] < rebco["total_lorentz_thrust_kN"]
    assert rebco["total_electrical_power_MW"] < 4.0  # Fits within 4 MW powerplant budget


def test_hydrostatic_pressure_at_4000m():
    p_incomp = compute_hydrostatic_pressure(4000.0, include_compressibility=False)
    p_comp = compute_hydrostatic_pressure(4000.0, include_compressibility=True)
    assert math.isclose(p_incomp, 40.3086, abs_tol=1e-3)
    assert 40.5 <= p_comp <= 41.0
    assert p_comp > p_incomp  # Compressibility increases abyssal density and pressure


def test_tsai_wu_sign_stability_and_exact_quadratic_fos():
    for mat_key in ("AS4_3501_6", "T300_BSL914C"):
        c = get_material_tsai_wu_coefficients(mat_key)
        assert c["F12"] < 0.0
        assert math.isclose(c["F12"], -0.5 * math.sqrt(c["F11"] * c["F22"]), rel_tol=1e-12)
        assert c["F11"] * c["F22"] - c["F12"] ** 2 > 0.0

        s1, s2, t12 = -158.5, -110.0, 15.0
        fos = float(compute_factor_of_safety(s1, s2, t12, coeffs=c))
        assert fos > 0.0
        f_at_limit = float(compute_tsai_wu_metric(fos * s1, fos * s2, fos * t12, coeffs=c))
        assert math.isclose(f_at_limit, 1.0, abs_tol=1e-9)


def test_roache_gci_observed_order():
    gci = compute_fea_gci()
    assert 0.0 < gci <= 0.50
