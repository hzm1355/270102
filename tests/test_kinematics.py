import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from repro.kinematics import (  # noqa: E402
    endothermic_vmin,
    exothermic_recoil_at_zero_speed_kev,
    exothermic_vmin,
    splitting_for_recoil_kev,
)


class KinematicsTests(unittest.TestCase):
    def test_bp2_recoil_matches_table_1(self):
        value = exothermic_recoil_at_zero_speed_kev(780.12, 68.04)
        self.assertAlmostEqual(value, 279.3, delta=0.1)

    def test_bp3_recoil_matches_table_1(self):
        value = exothermic_recoil_at_zero_speed_kev(600.31, 89.12)
        self.assertAlmostEqual(value, 253.4, delta=0.1)

    def test_zero_speed_occurs_at_characteristic_recoil(self):
        dm_mass = 68.04
        splitting = 780.12
        recoil = exothermic_recoil_at_zero_speed_kev(splitting, dm_mass)
        self.assertAlmostEqual(exothermic_vmin(recoil, splitting, dm_mass), 0.0, places=12)

    def test_splitting_inversion(self):
        dm_mass = 89.12
        expected = 248.0
        splitting = splitting_for_recoil_kev(expected, dm_mass)
        self.assertAlmostEqual(
            exothermic_recoil_at_zero_speed_kev(splitting, dm_mass), expected, places=10
        )

    def test_endothermic_threshold_is_positive(self):
        self.assertGreater(endothermic_vmin(248.0, 600.0, 89.12), 0.0)

    def test_invalid_energies_are_rejected(self):
        with self.assertRaises(ValueError):
            exothermic_vmin(0.0, 300.0, 100.0)
        with self.assertRaises(ValueError):
            splitting_for_recoil_kev(-1.0, 100.0)


if __name__ == "__main__":
    unittest.main()
