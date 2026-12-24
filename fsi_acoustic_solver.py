"""
Seawater Acoustic Mach Number Utility (Legacy FSI Stub Remediated in v4.0.0)

Previously this file returned three unsubstantiated hardcoded 'eigenvalues'
([1.43, 2.06, 3.31]) with no fluid-structure interaction or Lyapunov model.
Those fabricated constants have been removed. Only the exact acoustic Mach
number in 20 C, SP = 35 surface seawater (c_w = 1521.5 m/s per Mackenzie 1981)
is computed here.
"""

SEAWATER_SOUND_SPEED_20C_M_S = 1521.5  # Mackenzie (1981), JASA 70(3), 807-812


def compute_water_mach(v_m_s: float = 10.0, c_w_m_s: float = SEAWATER_SOUND_SPEED_20C_M_S) -> float:
    """Computes underwater acoustic Mach number M_w = v / c_w."""
    return float(v_m_s / c_w_m_s)


if __name__ == "__main__":
    print(f"Underwater Acoustic Mach Number (v=10 m/s): M_w = {compute_water_mach():.6f}")
