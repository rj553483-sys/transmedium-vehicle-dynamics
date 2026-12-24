"""
System closure verifier.

Canonical specification: data/transmedium_verification_metrics.json
(gross_vehicle_mass_kg = 20000.0, peak_thrust_kN = 110.0). The previous version summed a
superseded 2,000 kg mass list and used 100 kN thrust. Masses are now read from the canonical
ledger data/mass_allocation_ledger.csv and propulsive power is F_peak * v with F_peak = 110 kN.
"""

import json
import os

import pandas as pd

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))


def _spec():
    with open(os.path.join(REPO_ROOT, "data", "transmedium_verification_metrics.json")) as f:
        return json.load(f)


def verify_closure(v_m_s=50.0):
    spec = _spec()
    ledger = pd.read_csv(os.path.join(REPO_ROOT, "data", "mass_allocation_ledger.csv"))
    total_mass = float(ledger["Mass_kg"].sum())
    peak_thrust_n = float(spec["mhd_propulsion"]["peak_thrust_kN"]) * 1e3
    power_mw = (peak_thrust_n * v_m_s) / 1e6
    assert abs(total_mass - float(spec["vehicle_architecture"]["gross_vehicle_mass_kg"])) < 1e-6
    return total_mass, power_mw


if __name__ == '__main__':
    m, p = verify_closure()
    print(f"Mass: {m} kg, Power: {p} MW")
