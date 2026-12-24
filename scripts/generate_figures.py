#!/usr/bin/env python3
"""
Publication-Grade Figure Generator for Transmedium Vehicle Dynamics (v4.0.0)

Every curve and annotation is evaluated at run time from the live v4.0.0 solver APIs:
  - src.mhd_solver:            PSS-78 Standard Seawater conductivity (4.7918 S/m at 20 C, SP = 35),
                               exact Maxwell skin depth, magnetic Reynolds number, and the
                               1D Faraday DC conductive seawater MHD channel model
                               (compute_dc_mhd_channel) at the Yamato-1 benchmark and the
                               20-ton 10 T REBCO concept design point.
  - src.structural_solver:     compressible abyssal hydrostatics, WWFE AS4/3501-6 Tsai-Wu
                               coefficients (F12 < 0), exact quadratic safety factor, Roache GCI.
  - src.fsi_acoustic_solver:   underwater acoustic Mach number (Mackenzie 1981 sound speed).
  - data/mass_allocation_ledger.csv: six-subsystem 20,000 kg mass ledger.

SVG output is deterministic: svg.hashsalt is fixed and the SVG Date/Creator metadata are suppressed.
"""
import csv
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src import __version__ as PACKAGE_VERSION  # noqa: E402
from src.mhd_solver import (  # noqa: E402
    REBCO_CONCEPT_DESIGN_POINT,
    SEAWATER_CONDUCTIVITY_20C_S_M,
    YAMATO_1_BENCHMARK,
    compute_dc_mhd_channel,
    compute_magnetic_reynolds_number,
    compute_skin_depth,
    evaluate_rebco_design_point,
    evaluate_yamato1_benchmark,
)
from src.structural_solver import (  # noqa: E402
    COMPOSITE_MATERIALS,
    DEFAULT_MATERIAL,
    compute_factor_of_safety,
    compute_fea_gci,
    compute_hydrostatic_pressure,
    compute_tsai_wu_metric,
    get_material_tsai_wu_coefficients,
)
from src.fsi_acoustic_solver import (  # noqa: E402
    SEAWATER_SOUND_SPEED_20C_M_S,
    compute_water_mach,
)

FIG_DIR = os.path.join(REPO_ROOT, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

SVG_HASHSALT = "transmedium-v4"
SVG_METADATA = {"Date": None, "Creator": None}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.labelweight": "bold",
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "svg.fonttype": "none",
    "svg.hashsalt": SVG_HASHSALT,
})

C_BLUE = "#0072B2"
C_RED = "#D55E00"
C_GREEN = "#009E73"
C_ORANGE = "#E69F00"
C_PURPLE = "#CC79A7"
C_DARK = "#1F2937"
C_GRAY = "#6B7280"

SIGMA = SEAWATER_CONDUCTIVITY_20C_S_M


def save_fig(fig, stem):
    fig.savefig(os.path.join(FIG_DIR, f"{stem}_300dpi.png"), dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(
        os.path.join(FIG_DIR, f"{stem}_vector.svg"),
        bbox_inches="tight",
        facecolor="white",
        metadata=SVG_METADATA,
    )
    plt.close(fig)
    print(f"Saved transmedium {stem} (.png & .svg)")


def _channel_sweep(cfg, currents_A=None, velocities_m_s=None, fields_T=None):
    """Evaluates compute_dc_mhd_channel over a sweep of one input for a reference configuration."""
    n = len(currents_A if currents_A is not None else (velocities_m_s if velocities_m_s is not None else fields_T))
    out = []
    for i in range(n):
        out.append(compute_dc_mhd_channel(
            B_Tesla=float(fields_T[i]) if fields_T is not None else cfg["B_Tesla"],
            current_A=float(currents_A[i]) if currents_A is not None else cfg["current_A"],
            electrode_spacing_m=cfg["electrode_spacing_m"],
            channel_height_m=cfg["channel_height_m"],
            electrode_length_m=cfg["electrode_length_m"],
            flow_velocity_m_s=float(velocities_m_s[i]) if velocities_m_s is not None else cfg["flow_velocity_m_s"],
            n_thrusters=cfg["n_thrusters"],
        ))
    return out


def make_figure1():
    """Figure 1: Exact Maxwell seawater skin depth (PSS-78 sigma) and magnetic Reynolds number regime."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.6), gridspec_kw={"wspace": 0.30})

    f_kHz = np.logspace(0, 3, 250)
    delta = compute_skin_depth(f_kHz)
    d25 = float(compute_skin_depth(25.0))

    ax1.loglog(f_kHz, delta, color=C_BLUE, lw=2.5,
               label=rf"Exact Maxwell $\delta = (\pi f \mu_0 \sigma)^{{-1/2}}$ ($\sigma = {SIGMA:.4f}$ S/m, PSS-78)")
    ax1.axvline(25.0, color=C_GRAY, ls=":", lw=1.2)
    ax1.scatter([25.0], [d25], color=C_GREEN, s=90, zorder=5, edgecolor="black")
    ax1.annotate(f"25.0 kHz, $\\sigma = {SIGMA:.4f}$ S/m\n$\\delta = {d25:.4f}$ m\n(v{PACKAGE_VERSION}, 20 °C, $S_P = 35$)",
                 xy=(25.0, d25), xytext=(60.0, 5.2), fontsize=8.2,
                 bbox=dict(boxstyle="round,pad=0.35", fc="#F0FDF4", ec=C_GREEN),
                 arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.3))
    ax1.set_xlabel("Electromagnetic Frequency $f$ (kHz, log scale)")
    ax1.set_ylabel(r"Seawater Skin Depth $delta$ (m, log scale)")
    ax1.set_title("(a) Exact Maxwell RF Skin Depth")
    ax1.legend(loc="lower left", fontsize=7.6, frameon=True, framealpha=0.92)

    v_grid = np.logspace(0, 2.5, 200)
    Rm_L2 = [compute_magnetic_reynolds_number(v, 2.0) for v in v_grid]
    Rm_L10 = [compute_magnetic_reynolds_number(v, 10.0) for v in v_grid]
    Rm_nom = compute_magnetic_reynolds_number(10.0, 2.0)

    ax2.loglog(v_grid, Rm_L2, color=C_BLUE, lw=2.4, label=rf"Channel scale ($L = 2.0$ m, $\sigma = {SIGMA:.4f}$ S/m)")
    ax2.loglog(v_grid, Rm_L10, color=C_PURPLE, lw=2.0, ls="--", label="Hull scale ($L = 10.0$ m)")
    ax2.axhline(1.0, color=C_RED, ls=":", lw=1.8, label=r"AC Inductive Coupling Threshold ($R_m \sim 1$)")
    ax2.axhspan(1e-6, 1.0, color=C_RED, alpha=0.08, label="AC Inductive Non-Viable (Doss & Geyer 1993)")
    ax2.scatter([10.0], [Rm_nom], color=C_ORANGE, s=95, zorder=5, edgecolor="black")
    ax2.annotate(f"Operating Point ($v = 10$ m/s, $L = 2$ m)\n$R_m = {Rm_nom:.4e} \\ll 1$\n"
                 f"$M_w = v/c_w = {compute_water_mach(10.0):.5f}$ ($c_w = {SEAWATER_SOUND_SPEED_20C_M_S:.1f}$ m/s)\n"
                 "-> DC Conductive MHD Channel Model",
                 xy=(10.0, Rm_nom), xytext=(1.6, 0.02), fontsize=8.0,
                 bbox=dict(boxstyle="round,pad=0.35", fc="#FFFBEB", ec=C_ORANGE),
                 arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.3))
    ax2.set_xlabel("Characteristic Seawater Velocity $v$ (m/s, log scale)")
    ax2.set_ylabel(r"Magnetic Reynolds Number $R_m = \mu_0 \sigma v L$")
    ax2.set_title("(b) Seawater $R_m$ Regime & Doss–Geyer (1993) Null Result")
    ax2.set_ylim(1e-6, 10)
    ax2.legend(loc="lower right", fontsize=7.4, frameon=True, framealpha=0.92)

    fig.suptitle(f"Figure 1: Exact Maxwell Seawater Skin Depth & Magnetic Reynolds Number (v{PACKAGE_VERSION}, "
                 f"$\\sigma = {SIGMA:.4f}$ S/m)", fontsize=12, fontweight="bold", y=1.02)
    save_fig(fig, "figure1")


def make_figure2():
    """Figure 2: 1D Faraday DC MHD channel thrust and efficiency, benchmarked to Yamato-1."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.6), gridspec_kw={"wspace": 0.28})

    yam = evaluate_yamato1_benchmark()
    reb = evaluate_rebco_design_point()
    yc, rc = YAMATO_1_BENCHMARK, REBCO_CONCEPT_DESIGN_POINT

    # (a) Thrust vs electrode current at each configuration's design field and flow speed
    I_y = np.linspace(0.0, 3000.0, 121)
    I_r = np.linspace(0.0, 6000.0, 121)
    sy = _channel_sweep(yc, currents_A=I_y)
    sr = _channel_sweep(rc, currents_A=I_r)

    ax1.plot(I_y / 1e3, [s["total_lorentz_thrust_kN"] for s in sy], color=C_BLUE, lw=2.4,
             label=rf"Yamato-1 geometry: Lorentz $T = n I B d$ ($B = {yc['B_Tesla']:.0f}$ T, $n = {yc['n_thrusters']}$)")
    ax1.plot(I_y / 1e3, [s["total_net_thrust_kN"] for s in sy], color=C_BLUE, lw=1.8, ls="--",
             label=rf"Yamato-1 geometry: net ($u = {yc['flow_velocity_m_s']:.4f}$ m/s)")
    ax1.plot(I_r / 1e3, [s["total_lorentz_thrust_kN"] for s in sr], color=C_RED, lw=2.4,
             label=rf"REBCO concept: Lorentz ($B = {rc['B_Tesla']:.0f}$ T, $n = {rc['n_thrusters']}$)")
    ax1.plot(I_r / 1e3, [s["total_net_thrust_kN"] for s in sr], color=C_RED, lw=1.8, ls="--",
             label=rf"REBCO concept: net ($u = {rc['flow_velocity_m_s']:.1f}$ m/s)")

    ax1.scatter([yc["current_A"] / 1e3], [yam["total_lorentz_thrust_kN"]], color=C_GREEN, s=95, zorder=6, edgecolor="black")
    ax1.scatter([rc["current_A"] / 1e3], [reb["total_lorentz_thrust_kN"]], color=C_ORANGE, s=95, zorder=6,
                edgecolor="black", marker="D")
    ax1.annotate(f"Yamato-1 Benchmark\n$I = {yc['current_A']:,.0f}$ A, $B = {yc['B_Tesla']:.0f}$ T\n"
                 f"$T_L = {yam['lorentz_thrust_per_thruster_N']:,.0f}$ N/thruster\n"
                 f"= {yam['total_lorentz_thrust_kN']:.2f} kN total; net {yam['total_net_thrust_kN']:.2f} kN",
                 xy=(yc["current_A"] / 1e3, yam["total_lorentz_thrust_kN"]), xytext=(0.15, 36.0), fontsize=7.9,
                 bbox=dict(boxstyle="round,pad=0.35", fc="#F0FDF4", ec=C_GREEN),
                 arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.3))
    ax1.annotate(f"REBCO Concept Point\n$I = {rc['current_A']:,.0f}$ A, $B = {rc['B_Tesla']:.0f}$ T\n"
                 f"$T_L = {reb['total_lorentz_thrust_kN']:.2f}$ kN; net {reb['total_net_thrust_kN']:.2f} kN\n"
                 f"$P_{{\\mathrm{{elec}}}} = {reb['total_electrical_power_MW']:.3f}$ MW",
                 xy=(rc["current_A"] / 1e3, reb["total_lorentz_thrust_kN"]), xytext=(4.25, 20.0), fontsize=7.9,
                 bbox=dict(boxstyle="round,pad=0.35", fc="#FFFBEB", ec=C_ORANGE),
                 arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.3))
    ax1.set_xlabel("Electrode Current $I$ (kA)")
    ax1.set_ylabel("Total Thrust, Both Thrusters (kN)")
    ax1.set_title("(a) 1D Faraday DC MHD Channel Thrust vs Current")
    ax1.set_xlim(0, 6.0)
    ax1.set_ylim(0, 62)
    ax1.legend(loc="upper left", fontsize=7.2)

    # (b) Efficiencies vs flow velocity
    u_y = np.linspace(0.5, 15.0, 146)
    u_r = np.linspace(0.5, 15.0, 146)
    ey = _channel_sweep(yc, velocities_m_s=u_y)
    er = _channel_sweep(rc, velocities_m_s=u_r)
    ax2.plot(u_y, [100 * s["ideal_em_efficiency"] for s in ey], color=C_BLUE, lw=2.4,
             label=rf"Yamato-1: ideal EM $\eta_{{\mathrm{{elec}}}}$ ($B = {yc['B_Tesla']:.0f}$ T, $I = {yc['current_A']:,.0f}$ A)")
    ax2.plot(u_y, [100 * s["overall_duct_efficiency"] for s in ey], color=C_BLUE, lw=1.8, ls="--",
             label="Yamato-1: overall duct $\\eta$ (net thrust)")
    ax2.plot(u_r, [100 * s["ideal_em_efficiency"] for s in er], color=C_RED, lw=2.4,
             label=rf"REBCO: ideal EM $\eta_{{\mathrm{{elec}}}}$ ($B = {rc['B_Tesla']:.0f}$ T, $I = {rc['current_A']:,.0f}$ A)")
    ax2.plot(u_r, [100 * s["overall_duct_efficiency"] for s in er], color=C_RED, lw=1.8, ls="--",
             label="REBCO: overall duct $\\eta$ (net thrust)")
    ax2.scatter([yc["flow_velocity_m_s"]], [100 * yam["ideal_em_efficiency"]], color=C_GREEN, s=95, zorder=6, edgecolor="black")
    ax2.scatter([rc["flow_velocity_m_s"]], [100 * reb["ideal_em_efficiency"]], color=C_ORANGE, s=95, zorder=6,
                edgecolor="black", marker="D")
    ax2.annotate(f"Yamato-1 @ {yc['flow_velocity_m_s']:.4f} m/s (8 kn)\n"
                 f"$\\eta_{{\\mathrm{{elec}}}} = {100 * yam['ideal_em_efficiency']:.2f}\\%$, "
                 f"overall {100 * yam['overall_duct_efficiency']:.2f}%\n"
                 f"$P_{{\\mathrm{{elec}}}} = {1e3 * yam['total_electrical_power_MW']:.1f}$ kW, $Ha = {yam['hartmann_number']:.2f}$",
                 xy=(yc["flow_velocity_m_s"], 100 * yam["ideal_em_efficiency"]), xytext=(5.6, 3.0), fontsize=7.9,
                 bbox=dict(boxstyle="round,pad=0.35", fc="#F0FDF4", ec=C_GREEN),
                 arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.3))
    ax2.annotate(f"REBCO @ {rc['flow_velocity_m_s']:.1f} m/s\n"
                 f"$\\eta_{{\\mathrm{{elec}}}} = {100 * reb['ideal_em_efficiency']:.2f}\\%$, "
                 f"overall {100 * reb['overall_duct_efficiency']:.2f}%\n$Ha = {reb['hartmann_number']:.2f}$",
                 xy=(rc["flow_velocity_m_s"], 100 * reb["ideal_em_efficiency"]), xytext=(10.6, 12.0), fontsize=7.9,
                 bbox=dict(boxstyle="round,pad=0.35", fc="#FFFBEB", ec=C_ORANGE),
                 arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.3))
    ax2.set_xlabel("Channel Flow Velocity $u$ (m/s)")
    ax2.set_ylabel("Efficiency (%)")
    ax2.set_title("(b) DC MHD Efficiency vs Flow Velocity")
    ax2.set_xlim(0.5, 15.0)
    ax2.set_ylim(0, 32)
    ax2.legend(loc="upper left", fontsize=7.2)

    fig.suptitle(f"Figure 2: 1D Faraday DC Conductive Seawater MHD Channel Model (v{PACKAGE_VERSION}): "
                 "Yamato-1 Benchmark & REBCO Concept", fontsize=12, fontweight="bold", y=1.02)
    save_fig(fig, "figure2")


def make_figure3():
    """Figure 3: Compressible abyssal hydrostatics and WWFE AS4/3501-6 Tsai-Wu envelope."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.6), gridspec_kw={"wspace": 0.28})

    depth_m = np.linspace(0.0, 4500.0, 226)
    P_comp = np.array([compute_hydrostatic_pressure(float(z), include_compressibility=True) for z in depth_m])
    P_inc = np.array([compute_hydrostatic_pressure(float(z), include_compressibility=False) for z in depth_m])
    p4_comp = compute_hydrostatic_pressure(4000.0, include_compressibility=True)
    p4_inc = compute_hydrostatic_pressure(4000.0, include_compressibility=False)

    ax1.plot(depth_m, P_comp, color=C_BLUE, lw=2.5,
             label=r"Compressible: $dP/dz = \rho(P)\,g$ ($K_{\mathrm{sw}} = 2.34$ GPa)")
    ax1.plot(depth_m, P_inc, color=C_GRAY, lw=1.8, ls="--", label=r"Incompressible: $P_{\mathrm{atm}} + \rho_0 g z$")
    ax1.axvline(4000.0, color=C_RED, ls=":", lw=1.3)
    ax1.scatter([4000.0], [p4_comp], color=C_GREEN, s=90, zorder=5, edgecolor="black")
    ax1.annotate(f"4,000 m Abyssal Depth\n$P_{{\\mathrm{{comp}}}} = {p4_comp:.4f}$ MPa\n"
                 f"$P_{{\\mathrm{{incomp}}}} = {p4_inc:.4f}$ MPa",
                 xy=(4000.0, p4_comp), xytext=(900.0, 33.0), fontsize=8.2,
                 bbox=dict(boxstyle="round,pad=0.35", fc="#F0FDF4", ec=C_GREEN),
                 arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.3))
    ax1.set_xlabel("Submerged Depth $z$ (m)")
    ax1.set_ylabel("External Hydrostatic Pressure $P$ (MPa)")
    ax1.set_title("(a) Abyssal Seawater Hydrostatic Loading")
    ax1.set_xlim(0, 4500)
    ax1.set_ylim(0, 48)
    ax1.legend(loc="upper left", fontsize=7.6)

    mat = COMPOSITE_MATERIALS[DEFAULT_MATERIAL]
    coeffs = get_material_tsai_wu_coefficients(DEFAULT_MATERIAL)
    s1_op, s2_op, t12_op = -158.5, -110.0, 0.0
    f_op = float(compute_tsai_wu_metric(s1_op, s2_op, t12_op, coeffs=coeffs))
    fos_op = float(compute_factor_of_safety(s1_op, s2_op, t12_op, coeffs=coeffs))
    f_at_fos = float(compute_tsai_wu_metric(fos_op * s1_op, fos_op * s2_op, fos_op * t12_op, coeffs=coeffs))
    gci12 = compute_fea_gci()

    s1_lim = 1.08 * max(mat["XT_MPa"], mat["XC_MPa"])
    s2_lim = 1.25 * max(mat["YT_MPa"], mat["YC_MPa"])
    S1, S2 = np.meshgrid(np.linspace(-s1_lim, s1_lim, 600), np.linspace(-s2_lim, s2_lim, 600))
    F_TW = compute_tsai_wu_metric(S1, S2, 0.0, coeffs=coeffs)

    cs = ax2.contour(S1, S2, F_TW, levels=[0.0, 0.5, 1.0], colors=[C_GREEN, C_ORANGE, C_RED],
                     linewidths=[1.2, 1.4, 2.4], linestyles=["dotted", "dashdot", "solid"])
    ax2.clabel(cs, fmt={0.0: "$f_{TW}=0$", 0.5: "0.5", 1.0: "Failure ($f_{TW}=1$)"}, fontsize=7.6)
    ax2.axhline(0, color=C_GRAY, lw=0.8)
    ax2.axvline(0, color=C_GRAY, lw=0.8)
    # Proportional loading ray from the origin through the operating state to the failure boundary
    ax2.plot([0.0, fos_op * s1_op], [0.0, fos_op * s2_op], color=C_PURPLE, lw=1.6, ls="--",
             label="Proportional load path to failure")
    ax2.scatter([fos_op * s1_op], [fos_op * s2_op], color=C_RED, s=70, zorder=6, edgecolor="black", marker="s")
    ax2.scatter([s1_op], [s2_op], color=C_BLUE, s=95, zorder=6, edgecolor="black")
    ax2.annotate(f"Operating State (Q-III)\n$({s1_op}, {s2_op})$ MPa\n"
                 f"$f_{{\\mathrm{{TW}}}} = {f_op:.4f}$\n"
                 f"Exact quadratic $FOS = {fos_op:.4f}$\n"
                 f"$f_{{\\mathrm{{TW}}}}(FOS\\cdot\\sigma) = {f_at_fos:.6f}$\n"
                 f"$GCI_{{12}} = {gci12:.4f}\\% \\leq 0.50\\%$\n"
                 f"$F_{{12}} = {coeffs['F12']:.4e}$ MPa$^{{-2}} < 0$\n"
                 f"$X_t/X_c = {mat['XT_MPa']:.0f}/{mat['XC_MPa']:.0f}$, $Y_t/Y_c = {mat['YT_MPa']:.0f}/{mat['YC_MPa']:.0f}$, "
                 f"$S_{{12}} = {mat['S12_MPa']:.0f}$ MPa",
                 xy=(s1_op, s2_op), xytext=(-0.97 * s1_lim, 0.22 * s2_lim), fontsize=7.8,
                 bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=C_BLUE),
                 arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.3))
    ax2.set_xlabel(r"Longitudinal Stress $\sigma_1$ (MPa)")
    ax2.set_ylabel(r"Transverse Stress $\sigma_2$ (MPa)")
    ax2.set_title(f"(b) {mat['name']} Tsai–Wu Envelope ($\\tau_{{12}} = 0$)")
    ax2.set_xlim(-s1_lim, s1_lim)
    ax2.set_ylim(-s2_lim, s2_lim)
    ax2.legend(loc="upper right", fontsize=7.2)

    fig.suptitle(f"Figure 3: Compressible Abyssal Hydrostatics & WWFE AS4/3501-6 Tsai–Wu Failure Envelope "
                 f"(v{PACKAGE_VERSION})", fontsize=12, fontweight="bold", y=1.02)
    save_fig(fig, "figure3")


def _observed_order():
    """Observed order p_obs using the same reference inputs as compute_fea_gci defaults."""
    import inspect
    import math
    sig = inspect.signature(compute_fea_gci).parameters
    f1, f2, f3, r12 = (sig[k].default for k in ("f1", "f2", "f3", "r12"))
    return math.log(abs((f3 - f2) / (f2 - f1))) / math.log(r12)


def make_figure4():
    """Figure 4: 20,000 kg mass allocation ledger and v4.0.0 canonical verification margins."""
    ledger_path = os.path.join(REPO_ROOT, "data", "mass_allocation_ledger.csv")
    names, masses, shares = [], [], []
    with open(ledger_path, newline="") as f:
        for row in csv.DictReader(f):
            names.append(row["Subsystem_Component"])
            masses.append(float(row["Mass_kg"]))
            shares.append(float(row["Percentage_Share"]))
    total_mass = float(sum(masses))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 4.8), gridspec_kw={"wspace": 1.05})
    y_idx = np.arange(len(names))
    colors = [C_BLUE, C_ORANGE, C_GREEN, C_PURPLE, "#56B4E9", C_GRAY]
    ax1.barh(y_idx, masses, color=colors[:len(names)], edgecolor="black", lw=0.8, height=0.60)
    for i, (m, sh) in enumerate(zip(masses, shares)):
        ax1.text(m + 180, i, f"{m:,.0f} kg ({sh:.0f}%)", va="center", fontsize=8.0, fontweight="bold")
    ax1.set_yticks(y_idx)
    ax1.set_yticklabels([n.replace("Composite Pressure Hull Core", "Composite Hull Core") for n in names], fontsize=7.6)
    ax1.invert_yaxis()
    ax1.set_xlabel("Allocated Mass (kg)")
    ax1.set_title(f"(a) Vehicle Gross Mass Ledger ($\\Sigma = {total_mass:,.1f}$ kg, {100 * total_mass / 20000.0:.2f}% Closure)")
    ax1.set_xlim(0, 1.35 * max(masses))

    yam = evaluate_yamato1_benchmark()
    reb = evaluate_rebco_design_point()
    coeffs = get_material_tsai_wu_coefficients(DEFAULT_MATERIAL)
    fos = float(compute_factor_of_safety(-158.5, -110.0, 0.0, coeffs=coeffs))
    gci12 = compute_fea_gci()
    p4 = compute_hydrostatic_pressure(4000.0)
    rm = compute_magnetic_reynolds_number(10.0, 2.0)
    d25 = float(compute_skin_depth(25.0))

    # Margin of each computed quantity relative to its limiting or reference value (100% = at the limit/reference)
    rows = [
        (rf"Tsai–Wu safety margin ($FOS = {fos:.4f}$; limit $FOS = 1$)", 100.0 / fos),
        (rf"Roache $GCI_{{12}} = {gci12:.4f}\%$ (limit $0.50\%$, $p_{{obs}} = {_observed_order():.2f}$)", 100.0 * gci12 / 0.50),
        (rf"REBCO electrical input {reb['total_electrical_power_MW']:.4f} MW (4 MW powerplant budget)",
         100.0 * reb["total_electrical_power_MW"] / 4.0),
        (rf"Yamato-1 Lorentz thrust {yam['total_lorentz_thrust_kN']:.2f} kN (benchmark 8.00 kN)",
         100.0 * yam["total_lorentz_thrust_kN"] / 8.0),
        (rf"Skin depth @ 25 kHz {d25:.4f} m ($\sigma = {SIGMA:.4f}$ S/m)", None),
        (rf"$R_m = {rm:.4e}$ (AC coupling threshold $R_m = 1$)", 100.0 * rm),
        (rf"Hydrostatic pressure @ 4,000 m = {p4:.4f} MPa", None),
        (rf"Gross mass closure {total_mass:,.1f} / 20,000 kg", 100.0 * total_mass / 20000.0),
    ]
    plotted = [(lbl, v) for lbl, v in rows if v is not None]
    y2 = np.arange(len(plotted))
    vals = [p[1] for p in plotted]
    bar_colors = [C_GREEN if v <= 100.0 else C_RED for v in vals]
    ax2.barh(y2, vals, color=bar_colors, edgecolor="black", lw=0.8, height=0.55)
    ax2.axvline(100.0, color=C_RED, ls="--", lw=1.6, label="Limit / reference (100%)")
    for i, v in enumerate(vals):
        ax2.text(v + 1.8, i, f"{v:.4g}%" if v < 1.0 else f"{v:.2f}%", va="center", fontsize=8.0, fontweight="bold")
    ax2.set_yticks(y2)
    ax2.set_yticklabels([p[0] for p in plotted], fontsize=7.4)
    ax2.invert_yaxis()
    ax2.set_xlabel("Computed Value / Limit or Reference (%)")
    ax2.set_title(f"(b) v{PACKAGE_VERSION} Verification Margins (Solver-Computed)")
    ax2.set_xlim(0, 125)
    # Place the legend below the axes so it never overlaps the bottom bar or its value label.
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=1, fontsize=7.4, frameon=False)

    fig.suptitle(f"Figure 4: Vehicle Mass Closure & v{PACKAGE_VERSION} Canonical Verification Margins",
                 fontsize=12, fontweight="bold", y=1.02)
    save_fig(fig, "figure4")


if __name__ == "__main__":
    make_figure1()
    make_figure2()
    make_figure3()
    make_figure4()
    print(f"All transmedium figures regenerated successfully (v{PACKAGE_VERSION}).")
