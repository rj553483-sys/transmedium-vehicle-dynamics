"""
System mass allocation audit.

Canonical specification: data/transmedium_verification_metrics.json ->
vehicle_architecture.gross_vehicle_mass_kg = 20000.0, with the six-subsystem breakdown in
data/mass_allocation_ledger.csv. The previous version audited a superseded 2,000 kg ledger
(mass_ledger.csv) and asserted total_mass == 2000.0.
"""

import json
import os

import pandas as pd

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
LEDGER_PATH = os.path.join(REPO_ROOT, "data", "mass_allocation_ledger.csv")
SPEC_PATH = os.path.join(REPO_ROOT, "data", "transmedium_verification_metrics.json")


def load_mass_ledger():
    return pd.read_csv(LEDGER_PATH)


def canonical_gross_mass():
    with open(SPEC_PATH) as f:
        return float(json.load(f)["vehicle_architecture"]["gross_vehicle_mass_kg"])


def verify_mass_ledger():
    df = load_mass_ledger()
    total_mass = float(df["Mass_kg"].sum())
    total_pct = float(df["Percentage_Share"].sum())
    target_mass = canonical_gross_mass()

    print("=== SYSTEM MASS ALLOCATION AUDIT ===")
    print(df.to_string(index=False))
    print(f"\nTotal Vehicle Gross Mass (M_0): {total_mass:.1f} kg (spec: {target_mass:.1f} kg)")
    print(f"Total Budget Closure: {total_pct:.2f}%")

    # Each percentage share must match its mass fraction of the canonical gross mass.
    shares_ok = bool(((df["Mass_kg"] / target_mass * 100.0) - df["Percentage_Share"]).abs().max() < 0.01)
    assert abs(total_mass - target_mass) < 1e-6, f"Mass ledger {total_mass} kg != spec {target_mass} kg"
    assert abs(total_pct - 100.0) < 1e-6
    assert shares_ok, "Subsystem percentage shares inconsistent with masses"
    print("MASS LEDGER AUDIT PASSED SUCCESSFULLY WITH 100.00% CLOSURE.\n")
    return total_mass


if __name__ == '__main__':
    verify_mass_ledger()
