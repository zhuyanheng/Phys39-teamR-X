# Thermal conductivity and side loss of an aluminium rod from a periodic boundary experiment

*A final thermal-transport analysis for Phys 39, Module 8 (the Angstrom method)*

PHYS 39A · Team R&X · Ricky Huang and Yanheng (Xavier) Zhu · 2026-11-30
Built from frozen commit **{{COMMIT}}**. Every number below is read from
`Module_8/data/processed/` at that commit; no value in this document was produced
by a separate analysis written for the write-up.

# 1. Result in brief

We drove one end of an aluminium rod with a sinusoid of known period, measured the
temperature at five positions along the rod, and used the decay of the oscillation
amplitude and the growth of the phase lag to separate two properties of the rod:

| quantity | value | how it compares |
| --- | --- | --- |
| thermal diffusivity κ | 6.80 × 10⁻⁵ m²/s | five periods agree to 0.8 % (spread 4.9 %) |
| **thermal conductivity k** | **164.5 ± 5 W/(m·K)** | 6061-T6 handbook band 166–172 |
| side-loss rate ν | 0.8–2.4 × 10⁻³ s⁻¹ | — |
| **side coefficient h** | **9.3–18.2 W/(m²·K)** | order of natural convection (≈ 10); resolvable only to a factor of two |

The conductivity is a result. The side coefficient is an order of magnitude: h is
carried by the difference q² − q′², which is a near-cancellation, so its relative
uncertainty is 24–78 % even though q and q′ are known to a few per cent. We say so
explicitly rather than quoting a symmetric error bar we cannot defend.

Two further statements matter for how these numbers should be read:

- **No recording window passed our own pre-registered stationarity criterion.** All
  five periods are therefore *diagnostic* estimates, and we report cycle-to-cycle
  ranges instead of confidence intervals.
- **The 100 s period fails outright**: the fitted phase slope exceeds the amplitude
  slope, which would require the rod to gain heat from the air. We treat that as the
  method's short-period limit on this apparatus, not as a measurement.

# 2. The experiment: what makes the boundary measurable

![Boundary chain: request → firmware → H-bridge → TEC → rod, and the amplitude that survives each stage at 200 s. The dashed red path is the only channel inside the control loop.](../../Module_8/figures/f1_five/fig01_boundary_chain.png)

A Peltier module (TEC) heats and cools the base of the rod. Two firmware-generated
PWM channels drive an H-bridge — D9 for heating, D10 for cooling, never both at
once. Six thermistors are read every 0.5 s: A0 on the cold face of the TEC and
A1–A5 along the rod at x = 0, 38.5, 89.5, 140.5 and 191.5 mm (the rod is 271.5 mm
long, 12.77 mm in diameter).

The division of labour is the point of the instrument:

- **A0 is inside the loop.** A PI controller compares the measured TEC temperature
  with the requested sinusoid and sets the signed PWM, with a heating/cooling
  asymmetry factor of 3.5 applied before the ±96 PWM limit.
- **T1–T5 are outside the loop.** They are measured and never fed back.

Consequently the boundary condition used by the model is *the T1 we measured*, not
the setpoint we requested. That matters because the request does not survive the
interface: with a requested amplitude of 5.0 °C at 200 s, the TEC delivered 4.80 °C
and T1 saw only 1.69 °C, a factor 0.352, arriving 0.74 rad (23.5 s) late. Those
losses are the ceramic, solder and contact resistance between the TEC and the rod.
Because T1 is measured, none of that has to be modelled; it is a measured input,
and the control loop's own error never enters the physics.

The firmware holds the time base: the phase accumulator that generates the setpoint
and the timestamps of the samples share one `millis()` clock. This removes a whole
class of errors — with two clocks, any drift between them would appear as a common
phase ramp across all sensors, and a phase ramp is exactly what the analysis
interprets as a physical phase slope.

> Cue: the six-channel record, the sensor map and the run description are frozen in
> `Module_8/data/processed/five_period_review/`; each analysis JSON stores the SHA-256
> of the raw prefix it used, so the numbers can be regenerated without the hardware.

# 3. The model: from energy balance to two observables

![Energy balance on a slice of the rod: stored = conducted in − conducted out − side loss.](../../Module_8/figures/derivation/fig01_slice_balance.png)

Consider a slice between x and x + dx, with cross-section A = πd²/4, perimeter
P = πd, and θ = T − T_room. Fourier's law gives the axial flux, Newton's law of
cooling gives the side loss, and conservation of energy gives

$$ ρ c A ∂θ/∂t = k A ∂²θ/∂x² − h P θ  ★ $$

Dividing by ρcA leaves two coefficients — quotients, not new material constants:

$$ ∂θ/∂t = κ ∂²θ/∂x² − ν θ, κ = k/(ρc) [m²/s], ν = hP/(ρcA) = 4h/(ρc d) [1/s] $$

Every term is W/m; κ is a diffusivity and ν a rate. The lateral term −νθ is what
makes the method work: without it the wave would decay at a rate fixed by ω/κ alone
and k could not be separated from h. With it, a single complex root carries two
numbers. Substituting θ ∝ exp(iωt − sx) with s = q + iq′:

$$ iω = κ s² − ν  →  ω = 2κ q q′  and  ν = κ (q² − q′²),  so  m² ≡ ν/κ = q² − q′² $$

The amplitude decays as exp(−qx) and the phase lags as q′x. **q and q′ are the real
and imaginary parts of the same root**, which is why one set of temperature records
yields two independent equations.

Three assumptions are checked rather than assumed. (i) One-dimensional conduction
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

![Amplitude on a log scale gives q; the unwrapped phase gives q′. Left column 200 s, right column 500 s — the two ends of the usable period range.](../../Module_8/figures/f1_handbook/fig04_spatial_fit.png)

Two straight lines complete the measurement. The slope of ln B against x is −q; the
slope of the unwrapped phase against x is −q′. The phase must be unwrapped first:
from T1 to T3 the phase accumulates 4.2 rad at 100 s, so the raw arctangent jumps by
2π and an unwrap error would destroy q′ rather than shift it. Only T1–T3 enter the
fit: the single-sinusoid residuals are 0.034–0.043 °C for all five sensors, and at
T4/T5 the oscillation has fallen to 12 % and 6 % of T1's amplitude, so those points
measure noise as much as signal.

| period (s) | q (m⁻¹) | q′ (m⁻¹) | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) | k (W/(m·K)) | h (W/(m²·K)) |
| --- | --- | --- | --- | --- | --- | --- |
| 100 | 21.26 | 21.89 | 6.75 ± 0.13 | invalid (q′ > q) | 163.3 ± 3.8 | — |
| 200 | 15.65 | 15.06 | 6.66 ± 0.14 | 1.21 ± 0.49 | 161.2 ± 3.9 | 9.4 ± 4.2 |
| 300 | 12.75 | 12.04 | 6.83 ± 0.34 | 1.20 ± 0.93 | 165.1 ± 8.4 | 9.3 ± 7.3 |
| 400 | 11.42 | 9.84 | 6.99 ± 0.19 | 2.35 ± 0.57 | 169.2 ± 5.1 | 18.2 ± 4.4 |
| 500 | 10.52 | 8.85 | 6.75 ± 0.30 | 2.18 ± 0.58 | 163.4 ± 7.6 | 16.9 ± 4.5 |
| **mean** | — | — | **6.80** | — | **164.5 ± 3.0 (spread)** | 9.3–18.2 |

The ± on the rows is the conditional repeatability of the fit (cycle-to-cycle), not
a total uncertainty; the mean row's ± 3.0 is the standard deviation of the five k
values, which is a spread and not an uncertainty either. The values of q and q′ in
the table come from the finite-length fit described below; the semi-infinite fit
used to draw the straight lines gives 15.46 and 15.07 m⁻¹ at 200 s, a 1.2 %
difference that changes κ by 0.2 %.

# 5. From the slopes to k and h, with uncertainty

The conversion is four lines of algebra: κ = ω/(2qq′), ν = κ(q² − q′²), then
k = ρcκ and h = νρc(A/P) = νρc(d/4). The material values are handbook values for
6061-T6, ρ = 2700 ± 27 kg/m³ and c = 896 ± 18 J/(kg·K), so ρc = 2.4192 × 10⁶ J/(m³·K)
and every 10⁻⁵ m²/s of κ is worth 24.2 W/(m·K) of k. Note that h multiplies A/P,
not P/A: reversing it would move h by the factor (P/A)² ≈ 10⁵.

![κ from five independent frequencies. The green band is the diffusivity implied by the 6061-T6 conductivity band 166–172 W/(m·K).](../../Module_8/figures/f1_handbook/fig08_kappa.png)

Three things can be said about the uncertainty, and they should not be added into a
single number:

| layer | what we have | size |
| --- | --- | --- |
| conditional repeatability | per-period fit standard errors and cycle-to-cycle spread | κ 1.9–5.0 %, ν 40–78 %, h 24–78 % |
| frequency-to-frequency scatter | five periods, standard error of the mean | 0.8 % for κ (range 4.9 %) |
| systematics (dominant) | position, channel offset, drift, end condition, material values | bounded, mostly not converted to a standard uncertainty |

The five periods are not independent samples — they share the same sensors, the same
geometry and the same room — so the 0.8 % scatter is not a total uncertainty. The
quoted result is therefore **k = 164.5 W/(m·K), conditional fit error 2–5 %,
material-property band ±1.5 %, dominant systematics bounded but not standardised**,
which we round to **165 ± 5 W/(m·K)** and compare with the handbook band 166–172.
Our value sits 0.9 % below the lower edge.

For h the honest statement is different. The quantity that carries h is
q² − q′², and at 200 s that difference is 18 m⁻² against individual terms of 245 and
227 m⁻². The resulting amplification factor (q² + q′²)/|q² − q′²| is 25.9 at 200 s,
17.4 at 300 s, 6.8 at 400 s and 5.8 at 500 s: a 1 % error on q or q′ becomes a 6–26 %
error on ν, which is why h moves between 9.3 and 18.2 W/(m²·K) across periods
without any obvious trend. We therefore quote h as a range and explain the reason,
rather than reporting a mean with a symmetric bar.


# 6. Are the results credible? What limits them

Three checks test the model before any number is quoted.

**Time domain.** The finite-tip solution is driven with the measured T1 first
harmonic and the measured mean of each sensor, then compared sample by sample with
T2 and T3 over the whole window. The residual is 0.043 °C at both sensors, which
equals the single-sinusoid fit residual there (0.0428 and 0.0429 °C): the model has
left nothing systematic behind. This is a consistency check, not an independent
test — the same data were used to fit q and q′, and we state that rather than let the
word "check" imply more.

**Finite length.** Replacing the insulated-end solution with the semi-infinite one
changes the predicted complex response by 0 % at T1, 0.063 % at T2 and 0.35 % at T3
(our tolerance is 5 %). The oscillation has decayed to about 6 % of its base value
by T5, so the far end cannot influence the sensors we fit. This is a sensitivity
test on the end condition, not a measurement of it: we never determined whether the
real tip is adiabatic or convective.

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
- **Channel offsets.** No common-bath calibration was performed, so offsets are
  assumed common-mode (they cancel in amplitude ratios and phase differences) but
  gains are not bounded by that argument.
- **Room temperature.** The mean-profile route needs an assumed T_room; the periodic
  route does not, which is why we trust κ from the periodic fit and use the
  mean-profile fit only as a cross-check. At 200 s the mean profile gives
  m = 4.90 m⁻¹ (m² = 24.0 m⁻²) against ν/κ = 18.2 m⁻² from the periodic fit: same
  order, 32 % apart, not closed.
- **The 100 s period is outside the method's range.** There q′ > q, so ν < 0, which
  no passive side loss can produce; substituting a linear baseline for the drift
  flips ν back to +0.8 × 10⁻³ s⁻¹, which confirms the failure is a bias and not a
  discovery. Scan timing (0.17 s of channel skew) is *not* a limit: correcting it
  changes κ by 0.08 %.

What would be done next, in the order we would spend effort: hold the record longer
or stabilise the room to make a window that passes the gate; add an independent room
thermometer; run a common-bath calibration of the six channels; add a sensor so that
T1–T4 can carry a four-point fit at long periods; and then vary h deliberately
(natural versus forced convection, or a radiation shield) because that is the only
experiment that *tests* h rather than re-analysing it.

# 7. Reproduction and AI assistance

Every figure and number in this document comes from the following commands, run from
the repository root at the commit cited on the first page:

```
python Module_8/python/analysis/five_period_review.py    # q, q', kappa, nu per period
python Module_8/python/analysis/transport_note.py        # k, h, drift, conditioning
python Module_8/python/analysis/angstrom_fit.py --help   # single-record CLI
```

The first two write `Module_8/data/processed/five_period_review/*_analysis.json` and
`Module_8/data/processed/transport_note/m08_transport_parameters.json`, which are the
files this text was built from. Each analysis JSON records the SHA-256 of the raw
prefix it read, so a reader can verify that the input has not changed. The figures
are regenerated by `f1_handbook_figures.py`, `f1_five_questions_figures.py`,
`f1_slide4_figures.py` and `derivation_figures.py`; the slides and the printable notes
by `build_final_deck.py` and `build_doc_pdf.py`.

**AI assistance.** An AI coding assistant was used to draft analysis scripts, figure
code, the slide deck and this write-up, always against data files that were already
frozen. Every number quoted here was re-read from those files at build time rather
than typed from memory, and the analytical choices — sinusoidal fitting at a fixed
frequency, T1–T3 only, the finite-tip model, the three-layer uncertainty split, the
decision to label every result diagnostic — were made and checked by the authors.
The assistant did not generate or alter any measurement.

> Scope of this document: it is self-contained. All quantities are defined here, all
> figures are included, and the reproduction commands are listed. The accompanying
> slides select the same evidence in a shorter form and cite the same frozen commit.

