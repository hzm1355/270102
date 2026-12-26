"""Two-state inelastic-scattering kinematics, in natural units (c = 1).

Masses and recoil energies are supplied in GeV. Velocities are returned as
fractions of c. The formulae correspond to Eqs. (6.1), (6.2), and (6.7) of the
paper.
"""

from __future__ import annotations

import math


def reduced_mass(mass_a_gev: float, mass_b_gev: float) -> float:
    """Return the two-body reduced mass in GeV."""
    if mass_a_gev <= 0 or mass_b_gev <= 0:
        raise ValueError("masses must be positive")
    return mass_a_gev * mass_b_gev / (mass_a_gev + mass_b_gev)


def exothermic_vmin(
    recoil_kev: float,
    splitting_kev: float,
    dm_mass_gev: float,
    target_mass_gev: float = 122.0,
) -> float:
    """Minimum incident speed for down-scattering, as a fraction of c."""
    if recoil_kev <= 0 or splitting_kev < 0:
        raise ValueError("recoil energy must be positive and splitting nonnegative")
    recoil_gev = recoil_kev * 1e-6
    splitting_gev = splitting_kev * 1e-6
    mu = reduced_mass(dm_mass_gev, target_mass_gev)
    return abs(target_mass_gev * recoil_gev / mu - splitting_gev) / math.sqrt(
        2.0 * target_mass_gev * recoil_gev
    )


def endothermic_vmin(
    recoil_kev: float,
    splitting_kev: float,
    dm_mass_gev: float,
    target_mass_gev: float = 122.0,
) -> float:
    """Minimum incident speed for up-scattering, as a fraction of c."""
    if recoil_kev <= 0 or splitting_kev < 0:
        raise ValueError("recoil energy must be positive and splitting nonnegative")
    recoil_gev = recoil_kev * 1e-6
    splitting_gev = splitting_kev * 1e-6
    mu = reduced_mass(dm_mass_gev, target_mass_gev)
    return (target_mass_gev * recoil_gev / mu + splitting_gev) / math.sqrt(
        2.0 * target_mass_gev * recoil_gev
    )


def exothermic_recoil_at_zero_speed_kev(
    splitting_kev: float,
    dm_mass_gev: float,
    target_mass_gev: float = 122.0,
) -> float:
    """Return E_R* where the exothermic minimum speed vanishes, in keV."""
    if splitting_kev < 0:
        raise ValueError("splitting must be nonnegative")
    mu = reduced_mass(dm_mass_gev, target_mass_gev)
    return mu / target_mass_gev * splitting_kev


def splitting_for_recoil_kev(
    recoil_kev: float,
    dm_mass_gev: float,
    target_mass_gev: float = 122.0,
) -> float:
    """Splitting that makes E_R* equal recoil_kev, in keV."""
    if recoil_kev <= 0:
        raise ValueError("recoil energy must be positive")
    mu = reduced_mass(dm_mass_gev, target_mass_gev)
    return target_mass_gev / mu * recoil_kev

