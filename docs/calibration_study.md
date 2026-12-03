# Calibration errors and mutual coupling: first Monte Carlo run

Status: first run of the error and coupling model (step 1 of the calibration and uncertainty
study). Compensation with an *estimated* calibration matrix and the uncertainty budget come next.

## Why

All results so far assume the ideal virtual steering vector. A real array has channel gain and
phase errors, element position errors and mutual coupling. The FPGA keeps using its ideal
steering ROM, so these errors appear as model mismatch. The question here is how much each one
costs the bit-exact Tier 3 estimator, and whether the real-valued (unitary) processing loses more
than conventional complex MUSIC.

## Model (`calibration/array_errors.py`)

Per physical channel of the 2 Tx x 4 Rx array:

| Error | Model |
|---|---|
| Gain, phase | complex factor `10^(dg/20) exp(j dphi)` per Tx and per Rx channel, zero-mean Gaussian `dg`, `dphi` |
| Position | Gaussian offset of each Tx and Rx element along the array axis (wavelengths) |
| Mutual coupling | banded symmetric Toeplitz matrices; Rx first row `[1, c, c/2]`, Tx (elements 2 lambda apart) `[1, c/4]`, `c = rho exp(j phase)` |

Virtual array: `a_err(theta) = (G_t kron G_r)(C_t kron C_r)(a_t kron a_r) = M a(theta; p)`.
Gain, phase and coupling form the angle-independent calibration matrix `M`; position errors
cannot be absorbed into `M`.

**Centro-symmetry.** The unitary transform needs `J a = conj(a)`. `M a` keeps this iff
`J M J = conj(M)`. Symmetric Toeplitz coupling is persymmetric, so it keeps it iff it is real;
random complex channel gains and complex coupling break it. The backward half of the
forward-backward average then sees `conj(M)` instead of `M`. `centro_asymmetry(M)` measures the
departure; the unit tests check both cases.

**Compensation.** `x -> M^-1 x` on the ARM before DMA (an 8 x 8 complex product per snapshot).
In this run the *true* `M` is used, which is an upper bound for any estimated `M`.

The coupling coefficients are illustrative (adjacent-element magnitude 0 to 0.3, i.e. down to
about -10.5 dB); they are not measured values for a specific radar board.

## Run (`calibration/calib_montecarlo.py`, `calibration/calib_plot.py`)

Paper scene: sources at -10 and 5 deg, M = 128, SNR -5 to 20 dB in 5-dB steps, uncorrelated and coherent
(uniformly random relative phase), 200 trials per point, 2-deg resolution criterion, one error
type at a time. Gain, phase and position errors are redrawn for every trial (an ensemble of
arrays built to the stated tolerance); coupling is a fixed matrix. Common random numbers: every
level of every sweep uses the same data and error seeds, so all level-0 rows are identical.
Each row also gives the stochastic two-source CRB of the ideal array (uncorrelated sources;
Stoica and Nehorai 1990, `crb_two_sources` of the baseline): 0.437, 0.221, 0.119, 0.066, 0.037
and 0.021 deg at -5, 0, 5, 10, 15 and 20 dB. Run time about 6 minutes. Output:
`calibration/results/calib_montecarlo.csv`, `calib_channel_errors.{pdf,png}` and
`calib_coupling.{pdf,png}` (20 dB rows), `calib_snr.{pdf,png}` (all SNRs).

![Channel errors](../calibration/results/calib_channel_errors.png)

![Mutual coupling](../calibration/results/calib_coupling.png)

![Against SNR](../calibration/results/calib_snr.png)

## First observations (20 dB unless stated; ideal-array Tier 3 RMSE 0.035 deg)

Uncorrelated sources, RMSE of the bit-exact Tier 3 chain:

| Error (std or rho) | Tier 3 RMSE (deg) | Complex MUSIC RMSE (deg) |
|---|---|---|
| phase 1 / 2 / 5 / 10 deg | 0.095 / 0.180 / 0.447 / 0.894 | 0.095 / 0.180 / 0.447 / 0.893 |
| gain 0.5 / 1 / 2 dB | 0.043 / 0.080 / 0.320 | 0.034 / 0.054 / 0.173 |
| position 0.01 / 0.02 / 0.05 lambda | 0.057 / 0.096 / 0.228 | same to 0.001 |
| real coupling rho 0.1 / 0.3 | 0.465 / 1.261 | 0.465 / 1.261 |
| complex coupling (90 deg) rho 0.1 / 0.3 | 0.105 / 0.668 | 0.082 / 0.483 |

1. **Phase errors dominate the channel errors.** The RMSE grows almost linearly, about 0.09 deg
   of angle error per degree of phase-error std; already 1 deg of phase error makes the RMSE
   2.7 times the ideal-array value.
2. **Where the real-valued processing loses accuracy.** Tier 3 equals complex MUSIC for phase
   errors, position errors and real coupling, and is worse for gain errors and complex coupling.
3. **Real coupling** gives a deterministic bias that pulls the two estimates together (+1.49 and
   -0.98 deg at rho = 0.3), identical for both methods, and leaves coherent-source resolution
   intact (0.975, 95 % Wilson interval [0.94, 0.99], at rho = 0.3).
4. **Coherent sources** lose resolution whenever centro-symmetry is broken: complex coupling at
   90 deg drops it from 0.985 to 0.76 [0.70, 0.81] at rho = 0.1 and 0.345 [0.28, 0.41] at
   rho = 0.3; 1 dB gain error gives 0.81 [0.75, 0.86]; 10 deg phase error 0.85 [0.79, 0.89].
   Complex MUSIC stays at 0.08-0.20 throughout (0.175 without errors).
5. **Compensation with the true M** brings the uncorrelated RMSE back to the ideal-array level
   (0.033-0.036 deg) for every gain, phase and coupling case, and coherent resolution to
   >= 0.945 at 20 dB.
6. **Open point for the compensation step.** At 10 dB with coherent sources, compensation of real
   coupling *lowers* resolution (0.94 without errors, 0.83 after compensation at rho = 0.3).
   `M^-1` colours the noise: for real coupling at rho = 0.3 the noise-covariance eigenvalues
   spread from 0.22 to 1.91 times their mean (0.82-1.14 for 90-deg coupling, where the loss is
   small), which likely masks the weak second eigenvalue that forward-backward averaging gives
   coherent sources. To be checked against noise-aware alternatives in the next step.

## Against SNR (-5 to 20 dB)

Tier 3 RMSE for uncorrelated sources (deg); the first line is the bound:

| Case | -5 | 0 | 5 | 10 | 15 | 20 dB |
|---|---|---|---|---|---|---|
| CRB, ideal array | 0.437 | 0.221 | 0.119 | 0.066 | 0.037 | 0.021 |
| Ideal array | 0.450 | 0.217 | 0.117 | 0.072 | 0.043 | 0.035 |
| Phase error std 2 deg | 0.489 | 0.299 | 0.212 | 0.194 | 0.195 | 0.180 |
| Gain error std 1 dB | 0.461 | 0.234 | 0.128 | 0.097 | 0.095 | 0.080 |
| Position error std 0.02 lambda | 0.465 | 0.239 | 0.142 | 0.121 | 0.097 | 0.096 |
| Real coupling rho 0.1 | 0.644 | 0.518 | 0.472 | 0.475 | 0.464 | 0.465 |
| Complex coupling rho 0.1 (90 deg) | 0.465 | 0.239 | 0.150 | 0.127 | 0.109 | 0.105 |

7. **Noise-limited and error-limited regions.** On the ideal array Tier 3 follows the CRB up to
   about 5 dB; above that, the 1-deg grid and refinement bias give the known gap (0.035 against
   0.021 deg at 20 dB). Each calibration error adds a floor that does not fall with SNR: about
   0.18-0.19 deg for 2 deg of phase error from 10 dB up, 0.46-0.47 deg for real coupling at
   rho = 0.1 from 5 dB up. At -5 dB noise still dominates for every channel error (0.45-0.49
   deg); real coupling is the exception (0.64 deg). The SNR where a floor takes over is where
   calibration starts to matter, which is the input to the uncertainty budget.
8. **Coherent sources against SNR.** Without errors, Tier 3 resolution rises from 0.745 at -5 dB
   to 0.985 at 20 dB. Gain error 1 dB and complex coupling rho = 0.1 cap it near 0.80 at every
   SNR; phase error 2 deg and real coupling stay within 0.02 of the ideal array. Compensating
   real coupling (true M) costs most at low SNR: 0.51 against 0.75 at -5 dB, consistent with the
   noise-colouring point in item 6.

## Next

- Estimated instead of true `M` (calibration with known pilot directions); tolerance per error
  for a target angle accuracy.
- Uncertainty budget (GUM style): noise, fixed-point quantization, 1-deg grid and refinement
  bias, each calibration error; sensitivity coefficients.
