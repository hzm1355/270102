"""Check Table 1's E_R* values against the paper's kinematic relation."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from repro.kinematics import exothermic_recoil_at_zero_speed_kev


ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "data" / "benchmarks.csv"


def main() -> int:
    with TABLE.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))

    max_error = 0.0
    print("benchmark  table_keV  calculated_keV  difference_keV")
    for row in rows:
        calculated = exothermic_recoil_at_zero_speed_kev(
            float(row["delta_keV"]), float(row["m1_GeV"])
        )
        published = float(row["E_star_keV"])
        difference = calculated - published
        max_error = max(max_error, abs(difference))
        print(f"{row['benchmark']:>9}  {published:9.1f}  {calculated:14.3f}  {difference:+14.3f}")

    print(f"maximum absolute difference: {max_error:.3f} keV")
    return 0 if max_error < 0.15 else 1


if __name__ == "__main__":
    raise SystemExit(main())

