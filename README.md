# Reproduction workspace

This workspace starts a transparent, staged reproduction of Parsa Ghorbani,
“Exothermic inelastic scattering in two-fermion Higgs-portal dark matter,”
arXiv:2612.40034v1.

## What is implemented

- Exothermic and endothermic minimum-speed kinematics from Eqs. (6.1)–(6.3).
- The zero-minimum-speed recoil energy for each benchmark in Table 1.
- A machine-readable transcription of the nine benchmark rows from Table 1.
- The Poisson log likelihood, profiled signal strength, and likelihood-ratio
  statistic used by the paper's approximate ROI plus sideband test.
- Unit tests that check the published BP2 and BP3 recoil-energy values.

## Run the current checks

```powershell
python -m unittest discover -s tests -v
python scripts/check_benchmarks.py
```

The Python implementation uses only the standard library.

## Reproduction scope and inputs still needed

This is a first, executable layer. It does not claim to reproduce the paper’s
245-point parameter scan or its final 61-point selection. The next layers need
additional source material and software:

1. Relic abundance and two-state thermal evolution require a matching
   micrOMEGAs model implementation and version. The paper does not include the
   model files or the scan input points.
2. The recoil rate uses xenon isotope response functions from the cited
   nuclear-response calculation, plus the digitized LZ efficiency curve.
3. The pointwise LZ test needs the 96 observed-bin counts, fixed backgrounds,
   normalized signal templates, and the sideband response. These are not
   tabulated in the local paper PDF. The likelihood implementation is ready to
   consume these arrays once obtained.
4. The INTEGRAL/SPI curve is digitized from a cited paper and must be supplied
   or independently digitized before that constraint can be rerun.

Until these inputs are obtained and versioned, any computed recoil spectrum
using Helm form factors or an approximate LZ likelihood must be marked as a
diagnostic approximation, not a reproduction of the paper’s result.

## Source map

- Local paper: `2612.40034v1.pdf`
- Benchmark transcription: `data/benchmarks.csv`
- Kinematics implementation: `src/repro/kinematics.py`
- Likelihood implementation: `src/repro/likelihood.py`
- Tests: `tests/test_kinematics.py`

