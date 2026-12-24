"""
Abyssal Hydrostatics, Anisotropic Tsai-Wu Composite Failure & FEA GCI Solver
Version 4.0.0 - First-Principles Physical Remediation

Implements:
  1. First-principles abyssal seawater hydrostatic pressure at depth z:
       P(z) = P_atm + integral_0^z rho(P) * g dz
     using rho_0 = 1025 kg/m^3, g = 9.80665 m/s^2, and seawater compressibility
     (secant bulk modulus K_sw = 2.34 GPa; TEOS-10 / Fofonoff & Millard 1983),
     yielding ~40.66 MPa at 4,000 m (40.31 MPa incompressible).
  2. Peer-reviewed Tsai-Wu (1971) composite failure criterion using WWFE
     carbon/epoxy lamina strengths (Soden, Hinton & Kaddour 1998, Compos. Sci.
     Technol. 58(7), 1011-1022, doi:10.1016/S0266-3538(98)00078-5), with:
       - Exact derived coefficients F1, F2, F11, F22, F66
       - Corrected interaction term F12 = -0.5 * sqrt(F11 * F22) (< 0)
       - Stability check F11 * F22 - F12^2 > 0
       - Exact quadratic proportional load factor (safety factor) solving
         A * FOS^2 + B * FOS - 1 = 0 so f_TW(FOS * sigma) == 1.0 identically.
  3. Roache (1994) Grid Convergence Index (GCI_12) with computed observed
     order of convergence p_obs.
"""

from __future__ import annotations

import math
import numpy as np

STANDARD_GRAVITY_M_S2 = 9.80665
STANDARD_ATM_PA = 101325.0
SEAWATER_SURFACE_DENSITY_KG_M3 = 1025.0
SEAWATER_BULK_MODULUS_PA = 2.34e9  # Secant bulk modulus of seawater (~2.34 GPa)

# Peer-reviewed complete 5-parameter lamina strength sets (WWFE; Soden, Hinton & Kaddour 1998)
COMPOSITE_MATERIALS = {
    "AS4_3501_6": {
        "name": "AS4/3501-6 Carbon/Epoxy (WWFE)",
        "XT_MPa": 1950.0,
        "XC_MPa": 1480.0,
        "YT_MPa": 48.0,
        "YC_MPa": 200.0,
        "S12_MPa": 79.0,
        "citation": "Soden, Hinton & Kaddour (1998), Compos. Sci. Technol. 58(7), 1011-1022",
        "doi": "10.1016/S0266-3538(98)00078-5",
    },
    "T300_BSL914C": {
        "name": "T300/BSL914C Carbon/Epoxy (WWFE)",
        "XT_MPa": 1500.0,
        "XC_MPa": 900.0,
        "YT_MPa": 27.0,
        "YC_MPa": 200.0,
        "S12_MPa": 80.0,
        "citation": "Soden, Hinton & Kaddour (1998), Compos. Sci. Technol. 58(7), 1011-1022",
        "doi": "10.1016/S0266-3538(98)00078-5",
    },
}

# Published 2D woven SiC/SiC room-temperature in-plane tensile data only (no compressive strengths invented)
SIC_SIC_TENSILE_BENCHMARKS = {
    "CVI_SiC_SiC_I": {"UTS_MPa": 440.0, "PL_MPa": 110.0, "source": "Bhatt & Kiser (2021), NASA/TM-20210021598"},
    "CVI_SiC_SiC_II": {"UTS_MPa": 357.0, "PL_MPa": 128.0, "source": "Bhatt & Kiser (2021), NASA/TM-20210021598"},
    "PIP_SiC_SiC": {"UTS_MPa": 349.0, "PL_MPa": 109.0, "source": "Bhatt & Kiser (2021), NASA/TM-20210021598"},
}

DEFAULT_MATERIAL = "AS4_3501_6"


def compute_hydrostatic_pressure(
    depth_m: float = 4000.0,
    rho_surface_kg_m3: float = SEAWATER_SURFACE_DENSITY_KG_M3,
    g_m_s2: float = STANDARD_GRAVITY_M_S2,
    bulk_modulus_Pa: float = SEAWATER_BULK_MODULUS_PA,
    p_atm_Pa: float = STANDARD_ATM_PA,
    include_compressibility: bool = True,
) -> float:
    """
    Computes abyssal seawater hydrostatic pressure [MPa] at depth z [m].

    Incompressible limit:
        P(z) = P_atm + rho_0 * g * z

    Compressible seawater (rho(P) = rho_0 / (1 - P / K_sw)):
        dP/dz = rho(P) * g  =>  P(z) = K_sw * (1 - sqrt((1 - P_atm/K_sw)^2 - 2*rho_0*g*z/K_sw))

    At z = 4,000 m, rho_0 = 1025 kg/m^3, g = 9.80665 m/s^2, K_sw = 2.34 GPa:
        P_incomp = 40.3086 MPa, P_comp = 40.6590 MPa.
    """
    if not include_compressibility:
        return float((p_atm_Pa + rho_surface_kg_m3 * g_m_s2 * depth_m) / 1e6)

    term = (1.0 - p_atm_Pa / bulk_modulus_Pa) ** 2 - (2.0 * rho_surface_kg_m3 * g_m_s2 * depth_m) / bulk_modulus_Pa
    if term <= 0.0:
        raise ValueError("Depth exceeds validity of linear secant bulk-modulus approximation.")
    p_Pa = bulk_modulus_Pa * (1.0 - math.sqrt(term))
    return float(p_Pa / 1e6)


def compute_tsai_wu_coefficients(
    XT_MPa: float,
    XC_MPa: float,
    YT_MPa: float,
    YC_MPa: float,
    S12_MPa: float,
    f12_star: float = -0.5,
) -> dict:
    """
    Computes Tsai-Wu (1971) strength tensor coefficients from cited lamina strengths [MPa]:
        F1  = 1/XT - 1/XC
        F2  = 1/YT - 1/YC
        F11 = 1/(XT * XC)
        F22 = 1/(YT * YC)
        F66 = 1/(S12^2)
        F12 = f12_star * sqrt(F11 * F22),  default f12_star = -0.5 (< 0)
    """
    if not (-1.0 < f12_star < 1.0):
        raise ValueError("Tsai-Wu stability requires -1 < f12_star < 1.")
    F1 = (1.0 / XT_MPa) - (1.0 / XC_MPa)
    F2 = (1.0 / YT_MPa) - (1.0 / YC_MPa)
    F11 = 1.0 / (XT_MPa * XC_MPa)
    F22 = 1.0 / (YT_MPa * YC_MPa)
    F66 = 1.0 / (S12_MPa ** 2)
    F12 = f12_star * math.sqrt(F11 * F22)

    stability_det = F11 * F22 - F12 ** 2
    assert stability_det > 0.0, "Tsai-Wu stability condition F11*F22 - F12^2 > 0 violated!"
    return {
        "F1": F1,
        "F2": F2,
        "F11": F11,
        "F22": F22,
        "F66": F66,
        "F12": F12,
        "f12_star": f12_star,
        "stability_determinant": stability_det,
    }


def get_material_tsai_wu_coefficients(material_key: str = DEFAULT_MATERIAL, f12_star: float = -0.5) -> dict:
    """Returns Tsai-Wu coefficients for a cited material in COMPOSITE_MATERIALS."""
    mat = COMPOSITE_MATERIALS[material_key]
    return compute_tsai_wu_coefficients(
        XT_MPa=mat["XT_MPa"],
        XC_MPa=mat["XC_MPa"],
        YT_MPa=mat["YT_MPa"],
        YC_MPa=mat["YC_MPa"],
        S12_MPa=mat["S12_MPa"],
        f12_star=f12_star,
    )


def compute_tsai_wu_metric(sigma1_MPa, sigma2_MPa, tau12_MPa=0.0, coeffs=None, material_key=DEFAULT_MATERIAL):
    """
    Evaluates Tsai-Wu tensor failure index:
        f_TW = F1*s1 + F2*s2 + F11*s1^2 + F22*s2^2 + 2*F12*s1*s2 + F66*tau12^2
    Failure occurs when f_TW >= 1.0.
    """
    c = coeffs if coeffs is not None else get_material_tsai_wu_coefficients(material_key)
    s1 = np.asarray(sigma1_MPa, dtype=float)
    s2 = np.asarray(sigma2_MPa, dtype=float)
    t12 = np.asarray(tau12_MPa, dtype=float)
    return (
        c["F1"] * s1
        + c["F2"] * s2
        + c["F11"] * (s1 ** 2)
        + c["F22"] * (s2 ** 2)
        + 2.0 * c["F12"] * s1 * s2
        + c["F66"] * (t12 ** 2)
    )


def compute_factor_of_safety(sigma1_MPa, sigma2_MPa, tau12_MPa=0.0, coeffs=None, material_key=DEFAULT_MATERIAL):
    """
    Computes exact Tsai-Wu proportional load safety factor (strength ratio) FOS > 0,
    solving:
        A * FOS^2 + B * FOS - 1 = 0
    where:
        A = F11*s1^2 + F22*s2^2 + 2*F12*s1*s2 + F66*tau12^2
        B = F1*s1 + F2*s2
    so that f_TW(FOS*s1, FOS*s2, FOS*tau12) == 1.0 identically.
    """
    c = coeffs if coeffs is not None else get_material_tsai_wu_coefficients(material_key)
    s1 = np.asarray(sigma1_MPa, dtype=float)
    s2 = np.asarray(sigma2_MPa, dtype=float)
    t12 = np.asarray(tau12_MPa, dtype=float)
    A = c["F11"] * (s1 ** 2) + c["F22"] * (s2 ** 2) + 2.0 * c["F12"] * s1 * s2 + c["F66"] * (t12 ** 2)
    B = c["F1"] * s1 + c["F2"] * s2
    return (-B + np.sqrt(B ** 2 + 4.0 * A)) / (2.0 * A)


def compute_fea_gci(f1=158.50, f2=159.165, f3=160.80, r12=1.5, r23=1.5, p=None, Fs=1.25):
    """
    Calculates Roache (1994) Grid Convergence Index (GCI_12, %) for 3-grid refinement.
    When p is None and r12 == r23, computes the observed order of convergence:
        p_obs = ln(|(f3 - f2) / (f2 - f1)|) / ln(r12)
    Note: (f1, f2, f3) are reference Richardson-extrapolation verification inputs;
    this 0D/1D repository does not execute a 3D FEA mesh solver.
    """
    if p is None:
        if not np.isclose(r12, r23):
            raise ValueError("Specify p explicitly for non-uniform grid refinement ratios.")
        p = math.log(abs((f3 - f2) / (f2 - f1))) / math.log(r12)
    e12 = abs((f2 - f1) / f1)
    gci12 = (Fs * e12) / (r12 ** p - 1.0) * 100.0
    return float(gci12)


def verify_structural_parameters():
    """Verifies abyssal hydrostatics, WWFE AS4/3501-6 Tsai-Wu failure, and Roache GCI."""
    p_comp = compute_hydrostatic_pressure(4000.0, include_compressibility=True)
    p_incomp = compute_hydrostatic_pressure(4000.0, include_compressibility=False)

    coeffs = get_material_tsai_wu_coefficients(DEFAULT_MATERIAL)
    s1_op, s2_op, t12_op = -158.5, -110.0, 0.0
    f_TW = float(compute_tsai_wu_metric(s1_op, s2_op, t12_op, coeffs=coeffs))
    fos = float(compute_factor_of_safety(s1_op, s2_op, t12_op, coeffs=coeffs))
    f_TW_at_fos = float(compute_tsai_wu_metric(fos * s1_op, fos * s2_op, fos * t12_op, coeffs=coeffs))

    gci12 = compute_fea_gci()

    print("=== Abyssal Hydrostatics & Composite Structural Solver Verification (v4.0.0) ===")
    print(f"Hydrostatic Pressure @ 4,000 m: P_comp = {p_comp:.4f} MPa (P_incomp = {p_incomp:.4f} MPa)")
    print(f"Material: {COMPOSITE_MATERIALS[DEFAULT_MATERIAL]['name']} ({COMPOSITE_MATERIALS[DEFAULT_MATERIAL]['citation']})")
    print(
        f"Tsai-Wu Coeffs: F1={coeffs['F1']:.4e}, F2={coeffs['F2']:.4e}, "
        f"F11={coeffs['F11']:.4e}, F22={coeffs['F22']:.4e}, "
        f"F66={coeffs['F66']:.4e}, F12={coeffs['F12']:.4e} (< 0)"
    )
    print(f"Quadrant III Stress State: ({s1_op}, {s2_op}, {t12_op}) MPa")
    print(f"Tsai-Wu Failure Index: f_TW = {f_TW:.4f} < 1.0")
    print(f"Exact Quadratic Safety Factor: FOS = {fos:.4f} (f_TW(FOS*sigma) = {f_TW_at_fos:.6f})")
    print(f"Roache GCI_12 (observed p): {gci12:.4f}% (Target <= 0.50%)")

    assert 40.2 <= p_comp <= 41.2, f"Compressible hydrostatic pressure out of range: {p_comp}"
    assert coeffs["F12"] < 0.0, "Tsai-Wu interaction term F12 must be negative (-0.5*sqrt(F11*F22))!"
    assert f_TW < 1.0, "Tsai-Wu failure index indicates failure!"
    assert np.isclose(f_TW_at_fos, 1.0, atol=1e-9), "Exact quadratic FOS identity failed!"
    assert fos > 1.0, "Safety factor must exceed 1.0!"
    assert gci12 <= 0.50, "GCI12 exceeds 0.50% target!"
    print("Structural Solver Verification PASSED!\n")


if __name__ == "__main__":
    verify_structural_parameters()
