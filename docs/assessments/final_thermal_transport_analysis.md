# Thermal conductivity and side loss of an aluminium rod from a periodic boundary experiment

*A final thermal-transport analysis for Phys 39, Module 8 (the Angstrom method)*

PHYS 39A · Team R&X · Ricky Huang and Yanheng (Xavier) Zhu · 2026-11-30

Repository: https://github.com/zhuyanheng/Phys39-teamR-X

Analysis commit: [`49e48bd818d1213cdc5d48358d24c9a6da0a31a9`](https://github.com/zhuyanheng/Phys39-teamR-X/tree/49e48bd818d1213cdc5d48358d24c9a6da0a31a9)

# 1. Result in brief

We periodically heated and cooled the lower end of an aluminium rod. We used
the decrease in temperature amplitude and the increase in phase lag along the rod
to estimate its conductivity and the heat transfer from its surface to room air.

| quantity | value | how it compares |
| --- | --- | --- |
| thermal diffusivity κ | 6.80 × 10⁻⁵ m²/s (mean) | range across five periods is 4.9 % of the mean |
| **thermal conductivity k** | **164.5 W/(m·K)** (mean) | five estimates span 161.2–169.2 W/(m·K), partially overlapping the 6061-T6 reference range of 166–172 W/(m·K) |
| side-loss rate ν | 1.20–2.35 × 10⁻³ s⁻¹ | four positive estimates |
| **side coefficient h** | **9.3–18.2 W/(m²·K)** | order of natural convection (≈ 10); resolvable only to a factor of two |

The conductivity is comparatively consistent across periods. The side coefficient
is resolved only to a factor of about two. It depends on the small difference
q² − q′², so the relative uncertainty from the quantified budget is 24–78 %.

Two further statements matter for how these numbers should be read:

- **No recording window passed our own pre-registered stationarity criterion.** All
  five periods are therefore *diagnostic* estimates, and we report cycle-to-cycle
  ranges instead of confidence intervals.
- **The 100 s side-loss estimate is unreliable.** The fitted q′ exceeds q, giving
  a negative ν in the main fit. Its sign changes when a linear drift term is added.
  The 100 s conductivity estimate is included in the diagnostic comparison.

# 2. The experiment: what makes the boundary measurable

![Figure 1. The apparatus, control loop and fitted amplitudes from the 200 s PI run, as shown on slide 2. A0 closes the feedback loop. The amplitude percentages use A0 as the reference.](../../Module_8/figures/f1_submission/fig01_boundary_and_apparatus.png)

A Peltier module (TEC) heats and cools the base of the rod. Two firmware-generated
PWM channels drive an H-bridge — D9 for heating, D10 for cooling, never both at
once. Six thermistors are read every 0.5 s: A0 on the cold face of the TEC and
A1–A5 along the rod at x = 0, 38.5, 89.5, 140.5 and 191.5 mm (the rod is 271.5 mm
long from T1 to the tip, 12.77 mm in diameter). Before the experiment, the six
installed probes read within 1 °C of one another. We skipped a separate water-bath
calibration on the instructor's advice and applied no per-channel correction.
The Arduino averages 1,000 ADC readings at A0 and 100 at each rod sensor before
converting the readings to temperature.

The division of labour is the point of the instrument:

- **A0 is inside the loop.** The Python GUI sends the setpoint. The Arduino's PI
  controller compares the measured TEC temperature
  with the requested sinusoid and sets the signed PWM, with a heating/cooling
  asymmetry factor of 3.5 applied before the ±96 PWM limit.
- **T1–T5 are outside the loop.** They are measured and never fed back.

For the 200 s worked example, the setpoint oscillated around 35 °C with a
5.0 °C amplitude. We used Kp = 50 PWM/°C and Ki = 0.3 PWM/(°C·s). The
measured A0 amplitude was 4.80 °C, and T1 reached 1.69 °C, about 35 % of A0's
amplitude. Its peak followed A0 by 0.74 rad, about 24 s. The model uses measured
T1(t) at x = 0, so the attenuation and lag at the TEC-to-rod interface are already
included in its boundary condition.

The setpoint phase accumulator and sample timestamps share the Arduino's
`millis()` clock. This keeps the forcing and temperature records on one time base.
The separate effect of the sensor scan timing is assessed in §6.

The 100–500 s PI records were collected on November 9, 16 and 18, 2026. Each fit
uses the last five complete cycles. For the November 9 run at 200 s, this means
cycles 8–12. The run descriptions and data checksums are in
`Module_8/data/processed/five_period_review/`.

# 3. The model: from energy balance to two observables

![Figure 2. Energy balance on the same rod segment shown on slide 3. Axial heat enters and leaves at the segment faces. The exposed side loses heat to the air.](../../Module_8/figures/f1_submission/fig02_rod_slice.png)

Consider a slice between x and x + Δx, with cross-section A = πd²/4, perimeter
P = πd, and θ = T − T_room. Fourier's law gives the axial heat flow
Q̇ = −kA ∂θ/∂x. Newton's law gives the side loss hP Δx θ. The power balance
for the slice is

$$ ρcA Δx ∂θ/∂t = Q̇ₓ − Q̇ₓ₊Δₓ − hP Δx θ  [W] $$

Dividing by Δx and taking the limit gives the energy balance per unit length:

$$ ρ c A ∂θ/∂t = k A ∂²θ/∂x² − h P θ  [W/m] $$

Dividing by ρcA gives the temperature equation:

$$ ∂θ/∂t = κ ∂²θ/∂x² − ν θ, κ = k/(ρc) [m²/s], ν = hP/(ρcA) = 4h/(ρc d) [1/s] $$

The oscillating part of the excess temperature has the semi-infinite form shown
on slide 5. B₀ is the complex amplitude of the measured T1 first harmonic at x = 0.

$$ θ(x,t) = Re[B₀ exp(−sx) exp(iωt)],   s = q + iq′ $$

The real part of s sets the amplitude decay exp(−qx). Its imaginary part gives the
phase lag q′x. Substituting the harmonic into the temperature equation gives

$$ iω = κ s² − ν  →  ω = 2κ q q′  and  ν = κ (q² − q′²),  so  m² ≡ ν/κ = q² − q′² $$

The fit treats k, ρ, c and h as constant over the rod's working temperature range.
Section 6 checks the finite-tip effect and the assumption of nearly uniform
temperature across each cross-section.

# 4. From five temperature records to two slopes

![Figure 3. Five cycles folded into one 200 s period, as shown on slide 4. Each trace is centred on its own mean. The dots mark the peaks.](../../Module_8/figures/f1_submission/fig03_folded_cycle.png)

Each channel in each period is fitted with a three-parameter sinusoid at the
**known** drive frequency, T_i(t) = a_i + B_i cos(ωt + φ_i), where *amplitude*
always means the peak height above the mean, never peak-to-peak. For the 200 s
record this gives B = 1.69, 0.92, 0.42, 0.20 and 0.10 °C for T1–T5, and peak times
that fall 0, 18, 43, 66 and 92 s after T1's peak. In other words the amplitude halves
about every 4.4 cm and each sensor adds about 23 s of lag — both facts are visible
in the raw record before any fitting.

![Figure 4. The straight-line fits shown on slide 5. The 200 s example is on the left and the 500 s run is on the right. The upper panels show amplitude on a log scale and the lower panels show unwrapped phase.](../../Module_8/figures/f1_submission/fig04_spatial_fit.png)

The slope of ln B against x is −q, and the slope of the unwrapped phase against x
is −q′. The plots illustrate the straight-line extraction. The transport table
uses the finite-tip fit values shown in the slide 5 callouts. For phase unwrapping,
the 100 s wrapped phases cross the ±π branch between T1 and T2. The unwrapped
T1-to-T3 lag is 1.93 rad. Only T1–T3 enter the fit. In the 200 s example the
single-sinusoid residuals are 0.034–0.043 °C across the rod sensors, and at
T4/T5 the oscillation has fallen to 12 % and 6 % of T1's amplitude, so those points
measure noise as much as signal.

| period (s) | q (m⁻¹) | q′ (m⁻¹) | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) | k (W/(m·K)) | h (W/(m²·K)) |
| --- | --- | --- | --- | --- | --- | --- |
| 100 | 21.26 ± 0.42 | 21.89 ± 0.21 | 6.75 ± 0.13 | −1.84 ± 1.54 (unphysical) | 163.3 ± 3.8 | — |
| 200 | 15.65 ± 0.14 | 15.06 ± 0.24 | 6.66 ± 0.14 | 1.21 ± 0.49 | 161.2 ± 3.9 | 9.4 ± 4.2 |
| 300 | 12.75 ± 0.40 | 12.04 ± 0.42 | 6.83 ± 0.34 | 1.20 ± 0.93 | 165.1 ± 8.4 | 9.3 ± 7.3 |
| 400 | 11.42 ± 0.11 | 9.84 ± 0.30 | 6.99 ± 0.19 | 2.35 ± 0.57 | 169.2 ± 5.1 | 18.2 ± 4.4 |
| 500 | 10.52 ± 0.11 | 8.85 ± 0.39 | 6.75 ± 0.30 | 2.18 ± 0.58 | 163.4 ± 7.6 | 16.9 ± 4.5 |
| **mean** | — | — | **6.80** | — | **164.5 ± 3.0 (spread)** | 9.3–18.2 |

The q and q′ bars are conditional standard errors estimated from the five cycle
fits. The κ and ν bars propagate the conditional covariance of those slopes.
The k bar also includes density and specific heat. The h bar additionally includes
diameter and the stated scan-skew scenario. Position sensitivity is reported
separately. The mean row's 3.0 W/(m·K) is the standard deviation across five k
estimates. The table uses the finite-tip fit. The straight-line semi-infinite fit
gives 15.46 and 15.07 m⁻¹ at 200 s, changing κ by 1.17 %. Comparing finite and
semi-infinite responses with the same complex-response fitting objective changes
κ by 0.22 %.

# 5. From the slopes to k and h, with uncertainty

The conversions are κ = ω/(2qq′), ν = κ(q² − q′²), k = ρcκ and
h = νρc(A/P). The table traces the 200 s case from inputs to results. The
previous table gives the corresponding results for all five drive periods.

| Quantity | 200 s worked example | Uncertainty and source |
| --- | --- | --- |
| Driving period τ | 200 s | Firmware setting. Also used 100, 300, 400 and 500 s. |
| Angular frequency ω | 0.031416 rad/s | 2π/τ. In order across the five runs: 0.062832, 0.031416, 0.020944, 0.015708, 0.012566 rad/s. |
| T1–T5 positions | 0, 38.5, 89.5, 140.5, 191.5 mm | Module 7 ruler measurements. ±1 mm per gap in sensitivity calculation. |
| T1-to-tip length L | 271.5 mm | Same ruler measurements, with cumulative gap errors. |
| Diameter d | 12.77 mm | Caliper resolution used as a ±0.01 mm bound. |
| Area A | 1.281 × 10⁻⁴ m² | πd²/4. Diameter bound implies approximately ±0.16 %. |
| Perimeter P | 4.012 × 10⁻² m | πd. Diameter bound implies approximately ±0.08 %. |
| Density ρ | 2700 kg/m³ | 6061-T6 handbook input. Assumed bound ±27 kg/m³. |
| Specific heat c | 896 J/(kg·K) | 6061-T6 handbook input. Assumed bound ±18 J/(kg·K). |
| Spatial coefficients q, q′ | 15.65 ± 0.14, 15.06 ± 0.24 m⁻¹ | Finite-tip fit. Conditional cycle-fit standard errors. |
| Diffusivity κ and loss rate ν | (6.66 ± 0.14) × 10⁻⁵ m²/s, (1.21 ± 0.49) × 10⁻³ s⁻¹ | Propagated slope covariance. |
| Conductivity k and side coefficient h | 161.2 ± 3.9 W/(m·K), 9.4 ± 4.2 W/(m²·K) | Propagated budget below. |

The Module 7 rod instrument record and the Module 8 transport conversion note
document these inputs. The latter records the 166–172 W/(m·K) comparison band and
cites Lienhard and Lienhard's *A Heat Transfer Textbook*, Table A.1. The course
uses approximately 10 W/(m²·K) as a provisional comparison for this rod in air.

![Figure 5. Thermal diffusivity across five drive frequencies, as shown on slide 8. The green band is the diffusivity implied by the 6061-T6 conductivity reference range of 166–172 W/(m·K).](../../Module_8/figures/f1_submission/fig05_diffusivity.png)

Three things can be said about the uncertainty, and they should not be added into a
single number:

| layer | what we have | size |
| --- | --- | --- |
| quantified per-period uncertainty | cycle-fit covariance. Material inputs, geometry terms and scan skew enter as described above | κ 1.9–5.0 %, positive ν 24–78 %, h 24–78 % |
| frequency-to-frequency scatter | five periods, standard error of the mean | 0.8 % for κ (range 4.9 %) |
| systematics (dominant) | position, channel offset, drift, end condition, material values | bounded, mostly not converted to a standard uncertainty |

The five estimates share the same instruments and geometry. We report
**k = 164.5 W/(m·K)** as a diagnostic mean, with a **3.0 W/(m·K)** standard
deviation across periods. The approximate 0.8 % standard error computed across
the five κ estimates describes their scatter. The geometry sensitivity uses
32 combinations of ±1 mm ruler-gap errors. For the 200 s run it gives
153.6–169.0 W/(m·K) for k, about ±5 % around the fitted estimate. The density,
specific heat and diameter bounds are divided by √3 for propagation. Temperature
drift, gain error and model discrepancy remain as systematic limitations.
The mean k lies 0.9 % below the lower edge of the reference band.

For h the honest statement is different. The quantity that carries h is
q² − q′², and at 200 s that difference is 18 m⁻² against individual terms of 245 and
227 m⁻². The resulting amplification factor (q² + q′²)/|q² − q′²| is 25.9 at 200 s,
17.4 at 300 s, 6.8 at 400 s and 5.8 at 500 s: a 1 % error on q or q′ becomes a 6–26 %
error on ν, which is why h moves between 9.3 and 18.2 W/(m²·K) across periods
without any obvious trend. We therefore quote h as a range and explain the reason,
rather than reporting a mean with a symmetric bar.


# 6. Are the results credible? What limits them

Three checks show how well the model describes the 200 s run.

**Time domain.** The finite-tip solution is driven with the measured T1 first
harmonic and the measured mean of each sensor, then compared sample by sample with
T2 and T3 over the five-cycle window. For each sensor, rᵢ is the measured
temperature minus the model prediction at sample i, and N is the sample count.

$$ RMS = √[(1/N) ∑ᵢ rᵢ²] $$

The five-cycle RMS is 0.043 °C at each sensor. During the final cycle, the model
runs about 0.06–0.07 °C warmer on average. The comparison evaluates the fit on
the same measurements used to estimate q and q′.

![Figure 6. Measured and modelled T2 and T3 temperatures for the final complete cycle, as shown on slide 7.](../../Module_8/figures/f1_submission/fig06_final_cycle.png)

![Figure 7. T2 and T3 model comparison and residuals over the five-cycle fit window. The final cycle is shaded.](../../Module_8/figures/f1_submission/fig07_reconstruction.png)

**Finite length.** As on slide 7, θ(x) denotes the complex temperature amplitude
at position x in the following ratios. Their normalization uses measured T1 at
x = 0. The distance from T1 to the rod tip is L.

$$ Semi-infinite: θ(x)/θ(0) = exp(−sx) $$
$$ Insulated tip: θ(x)/θ(0) = cosh[s(L − x)] / cosh(sL) $$

The two complex responses differ by 0 % at T1, 0.063 % at T2 and 0.35 % at T3
(our tolerance is 5 %). For 200 s, m = √(ν/κ) = 4.27 m⁻¹ and mL = 1.16.
The complex-response comparison shows that the end correction is small at the
fitted sensors for this period. The physical end condition was not measured.

**Transverse Biot.** Bi⊥ = h(d/4)/k = 1.85 × 10⁻⁴, also obtained from
m²(d/4)². Multiplying it by the 9.9 K peak rod-to-room difference estimates an
interior-to-surface difference of about 0.0018 °C. This supports a single
temperature per cross-section for the 1D model. The finite-length comparison
above addresses the separate effect of the end condition.

| period (s) | mean span (°C), limit 0.10 | amplitude span, limit 5 % | phase span (rad), limit 0.10 | verdict |
| --- | --- | --- | --- | --- |
| 100 | 0.168 | 25.9 % | 0.181 | fails |
| 200 | **0.093** | 8.1 % | 0.140 | closest: one of three passes |
| 300 | 0.166 | 25.3 % | 0.268 | fails |
| 400 | 0.311 | 7.5 % | 0.191 | fails |
| 500 | 0.129 | 6.9 % | 0.224 | fails |

No window passed all three pre-registered criteria, so every number in this document
is a diagnostic estimate and the repository's list of qualified periods is empty.
What limits the conclusions, in order of importance:

- **Residual drift inside each window.** The mean temperature is still moving by
  0.09–0.31 °C per five cycles, which biases ν (a difference of two large numbers)
  much more than κ.
- **Sensor position.** The coordinates come from a ruler with ±1 mm per gap; the
  slope fits depend on x directly, and the errors are correlated because a shift of
  the T1 origin moves all sensors. A ±1 mm bound scenario moves k by about ±5 %.
- **Channel offsets and gains.** Each sensor's fitted mean absorbs a constant
  additive offset in its time trace. Differences in sensor gain and thermal
  contact still affect the amplitude comparison and were not quantified.
- **Room temperature.** The mean-profile route needs an assumed T_room; the periodic
  route does not, which is why we trust κ from the periodic fit and use the
  mean-profile fit only as a cross-check. At 200 s the mean profile gives
  m² = 24.0 m⁻² using the initial TEC reading as an ambient proxy, compared with
  ν/κ = 18.2 m⁻² from the periodic fit. The earlier Module 7 stationary-fin fit
  gives m² = 46.0 m⁻². Its ambient was fitted and the record did not pass the
  strict stationarity criteria. Both comparisons are diagnostic.
- **100 s drift sensitivity.** The main fit gives ν = −1.84 × 10⁻³ s⁻¹. Adding a
  linear baseline changes it to +0.24 × 10⁻³ s⁻¹. The change in sign shows that the
  side-loss result is sensitive to how drift is handled. Applying the separate
  0.17 s scan-skew scenario changes 200 s κ by 0.08 %.

Together, the transport estimates and the reconstructed temperature traces
support the picture of heat conducted along the rod and lost from its surface
to the air. Periodic heating and cooling produce a wave-like temperature pattern
with smaller oscillations and later peaks farther along the rod. The data
constrain k more consistently than h.

We would first repeat the 200 s run with a longer record and an independent room
thermometer, then check whether the mean, amplitude and phase settle. A common-bath
calibration and stronger downstream signals would improve the sensor comparison.
Varying the airflow would test how the inferred h responds to a change in convection.

# 7. Reproduction and AI assistance

Run these commands from the repository root of the organized checkout, using
the [Module 8 Python environment](../../Module_8/README.md#setup). The F1 PDFs
record the frozen analysis commit above.

```
.venv/bin/python Module_8/python/analysis/five_period_review.py    # q, q', kappa, nu per period
.venv/bin/python Module_8/python/analysis/transport_note.py        # k, h, drift, conditioning
.venv/bin/python Module_8/python/analysis/f1_folded_cycle.py
.venv/bin/python Module_8/python/analysis/f1_reconstruction.py
```

The first two write `Module_8/data/processed/five_period_review/*_analysis.json` and
`Module_8/data/processed/transport_note/m08_transport_parameters.json`, which are the
files used for the reported values. Each analysis JSON records the SHA-256 of the
raw prefix it read. Raw six-channel records are in `Module_8/data/raw/`. The
independent comparison uses
`Module_7/data/processed/module_07_rod_20261104_095908_593628_selected_stationary.json`.
The remaining commands regenerate the folded trace and the five-cycle residual
figure. The matching presentation graphics are archived in
`Module_8/figures/f1_submission/`. The apparatus panel and final-cycle chart
come from the final slide export. The rod segment, fit panels and diffusivity
plot are the embedded graphics shared with the deck.

**AI assistance.** An AI coding assistant was used to draft analysis scripts, figure
code, the slide deck and this write-up using recorded experimental data. The
reported results were checked against the processed files. The analysis uses a
fixed drive frequency, T1–T3, a finite-tip fit and a separate accounting of
uncertainty and systematic effects. All five results are diagnostic.
The assistant did not generate or alter any measurement.

> Scope of this document: it is self-contained. All quantities are defined here, all
> figures are included, and the reproduction commands are listed. The accompanying
> slides select the same evidence in a shorter form and cite the same frozen commit.

