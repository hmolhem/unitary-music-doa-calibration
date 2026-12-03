# Calibration and measurement uncertainty in FPGA DOA estimation

How much do array calibration errors and mutual coupling cost a fixed-point, real-valued
(unitary) MUSIC direction-of-arrival estimator running on an FPGA, and how far can
compensation recover it? This repository extends the PYNQ-Z2 design of
[pynq-z2-unitary-music-doa](https://github.com/hmolhem/pynq-z2-unitary-music-doa) with an
array error model, Monte Carlo studies through the bit-exact FPGA model, and (next) a
GUM-style uncertainty budget of the angle estimate.

| Part | Status |
|---|---|
| Array error and mutual-coupling model | Done ([`calibration/array_errors.py`](calibration/array_errors.py), 8 tests) |
| First Monte Carlo run (gain, phase, position, coupling; -5 to 20 dB; CRB) | Done ([note](docs/calibration_study.md)) |
| Compensation with an estimated calibration matrix, tolerances | Next |
| Uncertainty budget (noise, quantization, grid, calibration) | Planned |

## Relation to the master project

The estimator itself is **not** copied here. The bit-exact models (`doa_golden.py`,
`chain_bitexact.py`, ...) come from the master-project repository, included as a git
submodule in `external/pynq-z2-unitary-music-doa` and pinned to its tag
**`v1.1-masters-final`**, the version behind the final project report and the conference
paper. The master project stays frozen; everything new lives here.

## Layout

| Path | Content |
|---|---|
| `calibration/baseline.py` | Puts the submodule's `python/` folder on the import path |
| `calibration/array_errors.py` | Per-channel gain, phase and position errors; coupling `C_t kron C_r`; centro-symmetry measure; compensation `x -> M^-1 x` |
| `calibration/calib_montecarlo.py` | First study: one error type at a time, complex MUSIC, unitary float, bit-exact Tier 3, Tier 3 compensated |
| `calibration/calib_plot.py` | Figures from the CSV |
| `calibration/results/` | `calib_montecarlo.csv`, `calib_channel_errors.{pdf,png}`, `calib_coupling.{pdf,png}`, `calib_snr.{pdf,png}` |
| `docs/calibration_study.md` | Model, run and first observations |

## Run

```bash
git clone --recurse-submodules https://github.com/hmolhem/unitary-music-doa-calibration
cd unitary-music-doa-calibration/calibration
pip install numpy matplotlib pytest
python -m pytest -q                 # 8 tests
python calib_montecarlo.py 200      # about 6 minutes -> results/calib_montecarlo.csv
python calib_plot.py                # figures
```

## License

MIT, see [LICENSE](LICENSE).
