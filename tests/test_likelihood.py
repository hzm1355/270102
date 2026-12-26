import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from repro.likelihood import (  # noqa: E402
    likelihood_ratio_statistic,
    log_likelihood,
    profile_strength,
)


class LikelihoodTests(unittest.TestCase):
    def test_profile_recovers_observed_signal_excess(self):
        # One bin, no background, observed count 4, signal prediction 2.
        best = profile_strength([4], [0.0], [2.0])
        self.assertAlmostEqual(best, 2.0, places=7)

    def test_sideband_zero_count_penalizes_signal(self):
        roi = log_likelihood(1.0, [0], [0.0], [0.0], 0, 1.5)
        self.assertAlmostEqual(roi, -1.5)

    def test_ratio_is_zero_at_best_fit_strength(self):
        observed = [5, 2]
        background = [1.0, 1.0]
        signal = [2.0, 1.0]
        best = profile_strength(observed, background, signal)
        statistic, _ = likelihood_ratio_statistic(
            observed, background, [best * value for value in signal]
        )
        self.assertLess(statistic, 1e-8)

    def test_rejects_inconsistent_arrays(self):
        with self.assertRaises(ValueError):
            log_likelihood(1.0, [1], [1.0, 2.0], [1.0])


if __name__ == "__main__":
    unittest.main()
