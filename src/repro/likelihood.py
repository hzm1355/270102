"""Poisson profile-likelihood pieces for the paper's approximate LZ test.

Inputs are expected counts at signal strength lambda = 1. The likelihood
omits factorial terms, which cancel in likelihood ratios. This module does not
contain the paper's LZ bin data or templates.
"""

from __future__ import annotations

import math
from collections.abc import Sequence


def _validate_inputs(
    observed: Sequence[int],
    background: Sequence[float],
    signal: Sequence[float],
    sideband_observed: int,
    sideband_signal: float,
) -> None:
    if not (len(observed) == len(background) == len(signal)):
        raise ValueError("observed, background, and signal arrays must have equal length")
    if not observed:
        raise ValueError("at least one search bin is required")
    if any(int(n) != n or n < 0 for n in observed) or sideband_observed < 0:
        raise ValueError("observed counts must be nonnegative integers")
    if any(not math.isfinite(x) or x < 0 for x in (*background, *signal)):
        raise ValueError("expected counts must be finite and nonnegative")
    if not math.isfinite(sideband_signal) or sideband_signal < 0:
        raise ValueError("sideband signal must be finite and nonnegative")


def log_likelihood(
    strength: float,
    observed: Sequence[int],
    background: Sequence[float],
    signal: Sequence[float],
    sideband_observed: int = 0,
    sideband_signal: float = 0.0,
) -> float:
    """Return log L up to count-only constants for the search and sideband."""
    _validate_inputs(observed, background, signal, sideband_observed, sideband_signal)
    if strength < 0 or not math.isfinite(strength):
        raise ValueError("signal strength must be finite and nonnegative")

    result = 0.0
    for n, b, s in zip(observed, background, signal):
        mean = b + strength * s
        if mean == 0.0:
            if n:
                return -math.inf
        else:
            result += n * math.log(mean) - mean

    side_mean = strength * sideband_signal
    if side_mean == 0.0:
        if sideband_observed:
            return -math.inf
    else:
        result += sideband_observed * math.log(side_mean) - side_mean
    return result


def profile_strength(
    observed: Sequence[int],
    background: Sequence[float],
    signal: Sequence[float],
    sideband_observed: int = 0,
    sideband_signal: float = 0.0,
    tolerance: float = 1e-10,
) -> float:
    """Maximize the concave Poisson log likelihood over strength >= 0."""
    _validate_inputs(observed, background, signal, sideband_observed, sideband_signal)
    if not any(signal) and sideband_signal == 0:
        return 0.0

    # Golden-section search on a nonnegative interval. Expand until the
    # likelihood has fallen from its right edge, then refine the maximum.
    lo = 0.0
    hi = max(1.0, (sum(observed) + sideband_observed + 10.0) / max(
        sum(signal) + sideband_signal, 1e-12
    ))
    while log_likelihood(hi, observed, background, signal,
                         sideband_observed, sideband_signal) > log_likelihood(
                             hi / 2.0, observed, background, signal,
                             sideband_observed, sideband_signal
                         ):
        hi *= 2.0
        if hi > 1e12:
            raise RuntimeError("could not bracket the profile-likelihood maximum")

    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    left = hi - ratio * (hi - lo)
    right = lo + ratio * (hi - lo)
    f_left = log_likelihood(left, observed, background, signal,
                            sideband_observed, sideband_signal)
    f_right = log_likelihood(right, observed, background, signal,
                             sideband_observed, sideband_signal)
    while hi - lo > tolerance * max(1.0, hi):
        if f_left < f_right:
            lo, left, f_left = left, right, f_right
            right = lo + ratio * (hi - lo)
            f_right = log_likelihood(right, observed, background, signal,
                                     sideband_observed, sideband_signal)
        else:
            hi, right, f_right = right, left, f_left
            left = hi - ratio * (hi - lo)
            f_left = log_likelihood(left, observed, background, signal,
                                    sideband_observed, sideband_signal)
    return (lo + hi) / 2.0


def likelihood_ratio_statistic(
    observed: Sequence[int],
    background: Sequence[float],
    signal: Sequence[float],
    sideband_observed: int = 0,
    sideband_signal: float = 0.0,
) -> tuple[float, float]:
    """Return (t, best-fit strength), with t = -2 log[L(1)/L(best)]."""
    best = profile_strength(
        observed, background, signal, sideband_observed, sideband_signal
    )
    at_prediction = log_likelihood(
        1.0, observed, background, signal, sideband_observed, sideband_signal
    )
    at_best = log_likelihood(
        best, observed, background, signal, sideband_observed, sideband_signal
    )
    return max(0.0, 2.0 * (at_best - at_prediction)), best

