# Thermal conductivity and side loss of an aluminium rod from a periodic boundary experiment

*A final thermal-transport analysis for Phys 39, Module 8 (the Angstrom method)*

PHYS 39A · Team R&X · Ricky Huang and Yanheng (Xavier) Zhu · 2026-11-30

Repository: https://github.com/zhuyanheng/Phys39-teamR-X

Analysis commit: **{{COMMIT}}**

# 1. Result in brief

We drove one end of an aluminium rod with a sinusoid of known period, measured the
temperature at five positions along the rod, and used the decay of the oscillation
amplitude and the growth of the phase lag to separate two properties of the rod:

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

![Boundary chain: request → firmware → H-bridge → TEC → rod, and the amplitude that survives each stage at 200 s. The dashed red path is the only channel inside the control loop.](../../Module_8/figures/f1_five/fig01_boundary_chain.png)

A Peltier module (TEC) heats and cools the base of the rod. Two firmware-generated
PWM channels drive an H-bridge — D9 for heating, D10 for cooling, never both at
once. Six thermistors are read every 0.5 s: A0 on the cold face of the TEC and
A1–A5 along the rod at x = 0, 38.5, 89.5, 140.5 and 191.5 mm (the rod is 271.5 mm
long from T1 to the tip, 12.77 mm in diameter). Before the experiment, the six
installed probes read within 1 °C of one another. We skipped a separate water-bath
calibration on the instructor's advice and applied no per-channel correction.

The division of labour is the point of the instrument:

- **A0 is inside the loop.** A PI controller compares the measured TEC temperature
  with the requested sinusoid and sets the signed PWM, with a heating/cooling
  asymmetry factor of 3.5 applied before the ±96 PWM limit.
- **T1–T5 are outside the loop.** They are measured and never fed back.

Consequently the boundary condition used by the model is *the T1 we measured*, not
the setpoint we requested. That matters because the request does not survive the
interface: with a requested amplitude of 5.0 °C at 200 s, the TEC delivered 4.80 °C
and T1 saw only 1.69 °C, a factor 0.352, arriving 0.74 rad (23.5 s) late. The
attenuation and lag include the thermal response of the TEC-to-rod interface.
Using measured T1 accounts for that response in the model boundary.

The setpoint phase accumulator and sample timestamps share the Arduino's
`millis()` clock. This keeps the forcing and temperature records on one time base.
The separate effect of the sensor scan timing is assessed in §6.

> Cue: the six-channel record, the sensor map and the run description are frozen in
> `Module_8/data/processed/five_period_review/`; each analysis JSON stores the SHA-256
> of the raw prefix it used, so the numbers can be regenerated without the hardware.

# 3. The model: from energy balance to two observables

![Energy balance on a slice of the rod: stored = conducted in − conducted out − side loss.](../../Module_8/figures/derivation/fig01_slice_balance.png)

Consider a slice between x and x + dx, with cross-section A = πd²/4, perimeter
P = πd, and θ = T − T_room. Fourier's law gives the axial flux, Newton's law of
cooling gives the side loss, and conservation of energy gives

$$ ρ c A ∂θ/∂t = k A ∂²θ/∂x² − h P θ  [W/m] $$

Dividing by ρcA leaves two coefficients — quotients, not new material constants:

$$ ∂θ/∂t = κ ∂²θ/∂x² − ν θ, κ = k/(ρc) [m²/s], ν = hP/(ρcA) = 4h/(ρc d) [1/s] $$

In the normalized equation each term has units K/s. Amplitude decay and phase lag
constrain different combinations of κ and ν. Substituting θ ∝ exp(iωt − sx) with
s = q + iq′ gives

$$ iω = κ s² − ν  →  ω = 2κ q q′  and  ν = κ (q² − q′²),  so  m² ≡ ν/κ = q² − q′² $$

The amplitude decays as exp(−qx) and the phase lags as q′x. **q and q′ are the real
and imaginary parts of the same root**, which is why one set of temperature records
yields two independent equations.

Two geometric assumptions are checked, and the material parameters are treated as constant. (i) One-dimensional conduction
across the section requires a small transverse Biot number, Bi⊥ = h(A/P)/k = hd/(4k);
we obtain 1.9 × 10⁻⁴, about 500 times below the 0.1 threshold, and the identity
m²(d/4)² = hd/(4k) reproduces the same number from the fitted m. (ii) The axial
boundary at the far end matters only if the wave still has amplitude there; we
quantify that in §6 and find 0.35 % at the sensors we use. (iii) k, ρ, c and h are
treated as constants over the 28–35 °C range of the experiment.

# 4. From five temperature records to two slopes

![Five cycles folded into one 200 s period. Each curve is centred on its own mean, so the height above zero is its amplitude; the dots mark each sensor's peak.](../../Module_8/figures/ppt/fig04_one_cycle.png)

Each channel in each period is fitted with a three-parameter sinusoid at the
**known** drive frequency, T_i(t) = a_i + B_i cos(ωt + φ_i), where *amplitude*
always means the peak height above the mean, never peak-to-peak. For the 200 s
record this gives B = 1.69, 0.92, 0.42, 0.20 and 0.10 °C for T1–T5, and peak times
that fall 0, 18, 43, 66 and 92 s after T1's peak. In other words the amplitude halves
about every 4.4 cm and each sensor adds about 23 s of lag — both facts are visible
in the raw record before any fitting.

![Amplitude on a log scale and unwrapped phase give the slope magnitudes q and q′. The 200 s worked example is on the left and the 500 s run is on the right.](../../Module_8/figures/f1_handbook/fig04_spatial_fit.png)

Two straight lines complete the measurement. The slope of ln B against x is −q; the
slope of the unwrapped phase against x is −q′. The phase must be unwrapped first:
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

![κ from five drive frequencies. The green band is the diffusivity implied by the 6061-T6 conductivity band 166–172 W/(m·K).](../../Module_8/figures/f1_handbook/fig08_kappa.png)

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
T2 and T3 over the five-cycle window. The RMS residual is 0.043 °C at each sensor.
In the last cycle, the model runs about 0.06–0.07 °C warmer on average. The comparison
tests how well the model describes the same measurements used to fit q and q′.

![200 s PI run. Measured and reconstructed T2 and T3 temperatures and their residuals over the five fitted cycles. The last cycle is shaded.](../../Module_8/figures/f1_handbook/fig18_reconstruction.png)

**Finite length.** Replacing the insulated-end solution with the semi-infinite one
changes the predicted complex response by 0 % at T1, 0.063 % at T2 and 0.35 % at T3
(our tolerance is 5 %). For 200 s, m = √(ν/κ) = 4.27 m⁻¹ and mL = 1.16.
The complex-response comparison shows that the end correction is small at the
fitted sensors for this period. The physical end condition was not measured.

**Transverse Biot.** Bi⊥ = hd/(4k) = 1.9 × 10⁻⁴, from both h·d/(4k) and the
equivalent m²(d/4)². A value three orders of magnitude below 0.1 means the radial
temperature difference inside a section is negligible compared with the axial one,
which is what allows a single temperature to represent a section and A, P and k to
be written as constants. It says nothing about the axial semi-infinite assumption —
the two approximations are independent, and conflating them is the most common error
in this method.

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

Run the following commands from the repository root at the commit cited on the
first page, using the Python environment documented in `Module_8/docs/README.md`:

```
python Module_8/python/analysis/five_period_review.py    # q, q', kappa, nu per period
python Module_8/python/analysis/transport_note.py        # k, h, drift, conditioning
python Module_8/python/analysis/f1_handbook_figures.py
python Module_8/python/f1_five_questions_figures.py
python Module_8/python/f1_slide4_figures.py
python Module_8/python/derivation_figures.py
```

The first two write `Module_8/data/processed/five_period_review/*_analysis.json` and
`Module_8/data/processed/transport_note/m08_transport_parameters.json`, which are the
files used for the reported values. Each analysis JSON records the SHA-256 of the
raw prefix it read. Raw six-channel records are in `Module_8/data/raw/`. The
independent comparison uses
`Module_7/data/processed/module_07_rod_20261104_095908_593628_selected_stationary.json`.
The remaining commands regenerate the report's figures.

**AI assistance.** An AI coding assistant was used to draft analysis scripts, figure
code, the slide deck and this write-up using recorded experimental data. The
reported results were checked against the processed files. The analysis uses a
fixed drive frequency, T1–T3, a finite-tip fit and a separate accounting of
uncertainty and systematic effects. All five results are diagnostic.
The assistant did not generate or alter any measurement.

> Scope of this document: it is self-contained. All quantities are defined here, all
> figures are included, and the reproduction commands are listed. The accompanying
> slides select the same evidence in a shorter form and cite the same frozen commit.

