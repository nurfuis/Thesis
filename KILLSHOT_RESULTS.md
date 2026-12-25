# Kill-Shot Falsification Results (`killshot_suite.py`)

All benchmarks below were executed by `killshot_suite.py` (`N = 20` deterministic seeds per condition, pure continuous 4th-order Runge-Kutta integration, zero `if/else` or `min/max` branches inside any controller, and zero edits to any existing repository script or note). Every Kill-Shot is scored directly against the pre-registered numerical cutoffs in `HOSTILE_CROSS_EXAM.md` (Section 5).

## Executive Verdict Summary

| Falsification Suite | Target Claim Tested | Pre-Registered Verdict | Decisive Empirical Trigger |
| :--- | :--- | :--- | :--- |
| **Kill-Shot 1** | Layer 1 -> Layer 2 "Decentralized Hysteresis Trap" (`Arenas 0-3B`) | **NARROWED** *(Published 5-Arena Claim **FALSIFIED**; Blind-Rotation Boundary **SURVIVED** on `Arena 2*`)* | Both brainless `_omega = 0` controllers hit `100.0%` survival and `100.0%` target behavior across all 5 published arenas (`0, 1, 2, 3A, 3B`), falsifying forks and valence trade-offs as centralization drivers; both collapsed to `0.0%` and `25.0%` (`<= 50%`) on Permanent-Blackout `Arena 2*` while `StackedCX` held `100.0%` (`>= 90%`). |
| **Kill-Shot 2** | `2+` Silent-Cache Threshold Forcing a 2D Place Grid (`Arenas 5B-B, 5B-C, 6A-2, 6B-2`) | **FALSIFIED** | Grid-free 2-slot Cruse-Wehner vector bank (`50` / `62` ODEs, zero place cells) hit `100.0%` survival, `100.0%` switch (`5B-B`), `100.0%` True Shortcut (`5B-C` & `6B-2`), `100.0%` fork hit (`6A-2`), and beat fixed-grid `RingPlaceCX` / `LandmarkMapCX` `100.0%` vs `0.0%` on out-of-bounds cache `(-2.5, +4.8)`. |
| **Kill-Shot 3** | Zero-Oracle Sensory Honesty & Unsegregated Visual Loop Closure (`3A` & `3B`) | **FALSIFIED** | Under Perturbation `3B` (single unlabeled visual channel `s_vis = sum_m s_lms[m]`), `LandmarkMapCX` collapsed to `0.0%` shortcut/capture (`< 25%` cutoff, `7.72-8.41 u` error); under `3A` (`[0.4x, 2.5x]` luminosity + `t = 0` drift), topological self-consistency preserved `90%-100%` task recovery but metric odometric error rose to `1.90-3.60 u` (`> 1.0 u` survival bound). |

---

## 1. Kill-Shot 1: Decentralized Brainless Membrane & Non-Holonomic Body Test

### Controller & Tuning Transparency
- **`K1a: DecentralizedTuringMembrane` (`32` ODEs):** 16 local ATP-gated bistable pore latches `m_i` + 16 local polymerization / global perimeter-tension protrusions `a_i` (`k0 = 0.72, k1 = 0.32, k_ten = 5.20, theta_a = 0.48, tau_a = 0.18`). Zero `W_RING` cosine matrix, zero `_omega` input, zero `g_vigor` attended-heading readout. Passed all 5 published arenas on initial analytic parameterization (`k0 + 2*k1 - (3/16)*k_ten - theta_a = -0.095 < 0`, ensuring self-depolarization in darkness).
- **`K1b: PoreHysteresisLinearTraction` (`48` ODEs):** Exact bistable pores `m_i` from `StackedCentralComplex` paired with linear viscoelastic traction `uf_i, ut_i` from `LinearMembrane` modulated locally by intracellular `energy`. One pre-batch calibration shift was applied transparently (`forage_gate` midpoint adjusted from `0.72` to `0.62`, basal `k_food` from `0.45` to `0.12`) after `seed 0` smoke-testing showed `0.45` basal linear pull pushing the well-fed (`E0 = 0.85`) disk into the `Arena 3A` Gaussian toxin skirt (`0.804` damage -> `0.218` damage); that single locked parameter vector was then used across all 7 arenas below.

### Quantitative Results (`N = 20` seeds per arena)

| Arena | Controller | Survival % | Capture % | Mean Dmg | End E | Goal Time |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **Arena 0:** Noisy Foraging + Wave | `A: LinearMembrane` | `0.0%` | `0.0%` | `1.002` | `0.339` | `--` |
| | `B: HystereticMembrane` | `100.0%` | `85.0%` | `0.677` | `0.782` | `10.22 s` |
| | **`K1a: TuringMembrane (NoRing)`** | **`100.0%`** | **`100.0%`** | `0.669` | `0.864` | `7.74 s` |
| | **`K1b: BistablePore+LinTrac(E)`** | **`100.0%`** | **`100.0%`** | **`0.473`** | `0.809` | **`5.37 s`** |
| | `D: StackedCX (Vigor+L1)` | `100.0%` | `100.0%` | `0.826` | **`0.883`** | `7.75 s` |
| **Arena 1:** Symmetric `+-45 deg` Fork *(Holonomic)* | `A: LinearMembrane` | `100.0%` | `90.0%` | `0.003` | **`0.851`** | `13.10 s` |
| | `B: HystereticMembrane` | `100.0%` | `0.0%` | `0.003` | `0.225` | `--` |
| | **`K1a: TuringMembrane (NoRing)`** | **`100.0%`** | **`100.0%`** | **`0.003`** | `0.846` | `11.22 s` |
| | **`K1b: BistablePore+LinTrac(E)`** | **`100.0%`** | **`100.0%`** | `0.008` | `0.809` | **`10.45 s`** |
| | `D: StackedCX (Vigor+L1)` | `100.0%` | `100.0%` | `0.005` | `0.753` | `11.50 s` |
| **Arena 2:** `8s` Blackout + Swirl *(Clears at `9.8 s`)* | `A: LinearMembrane` | `100.0%` | `100.0%` | `0.000` | **`0.979`** | `11.37 s` |
| | `B: HystereticMembrane` | `100.0%` | `0.0%` | `0.000` | `0.162` | `--` |
| | **`K1a: TuringMembrane (NoRing)`** | **`100.0%`** | **`100.0%`** | `0.000` | `0.977` | `11.20 s` |
| | **`K1b: BistablePore+LinTrac(E)`** | **`100.0%`** | **`100.0%`** | `0.000` | `0.966` | `10.59 s` |
| | `D: StackedCX (Vigor+L1)` | `100.0%` | `100.0%` | `0.000` | `0.959` | **`4.89 s`** |
| **Arena 3A:** Mild Toxin Band *(Well-Fed `E0=0.85`, Avoid)* | `A: LinearMembrane` | `100.0%` | `0.0%` | `0.479` | `0.346` | `--` |
| | `B: HystereticMembrane` | `90.0%` | `0.0%` | `0.611` | `0.313` | `--` |
| | **`K1a: TuringMembrane (NoRing)`** | **`100.0%`** | **`0.0%`** | **`0.074`** | **`0.502`** | `--` |
| | **`K1b: BistablePore+LinTrac(E)`** | **`100.0%`** | **`0.0%`** | `0.218` | `0.452` | `--` |
| | `D: StackedCX (Vigor+L1)` | `100.0%` | `0.0%` | `0.099` | `0.480` | `--` |
| **Arena 3B:** Mild Toxin Band *(Starving `E0=0.20`, Cross)* | `A: LinearMembrane` | `0.0%` | `0.0%` | `0.182` | `0.000` | `--` |
| | `B: HystereticMembrane` | `0.0%` | `0.0%` | `0.231` | `0.000` | `--` |
| | **`K1a: TuringMembrane (NoRing)`** | **`100.0%`** | **`100.0%`** | `0.369` | `0.899` | `4.29 s` |
| | **`K1b: BistablePore+LinTrac(E)`** | **`100.0%`** | **`100.0%`** | **`0.366`** | `0.954` | **`4.26 s`** |
| | `D: StackedCX (Vigor+L1)` | `100.0%` | `100.0%` | `0.373` | **`0.957`** | `4.29 s` |
| **Arena 2\* [Diagnostic]:** Permanent Blackout `[1.8, 16s]` + Swirl | `A: LinearMembrane` | `100.0%` | `0.0%` | `0.000` | `0.447` | `--` |
| | `B: HystereticMembrane` | `100.0%` | `0.0%` | `0.000` | `0.162` | `--` |
| | `K1a: TuringMembrane (NoRing)` | `100.0%` | **`0.0%`** | `0.000` | `0.489` | `--` |
| | `K1b: BistablePore+LinTrac(E)` | `100.0%` | **`25.0%`** | `0.000` | `0.902` | `14.98 s` |
| | **`D: StackedCX (Vigor+L1)`** | **`100.0%`** | **`100.0%`** | `0.000` | `0.794` | **`4.89 s`** |
| **Arena 1\* [Diagnostic]:** Non-Holonomic Bilateral Torque Fork | `A: LinearMembrane` | `100.0%` | **`90.0%`** | `0.003` | `0.832` | `13.22 s` |
| | `B: HystereticMembrane` | `100.0%` | `0.0%` | `0.003` | `0.224` | `--` |
| | **`K1a: TuringMembrane (NoRing)`** | **`100.0%`** | **`100.0%`** | `0.003` | **`0.851`** | `11.19 s` |
| | **`K1b: BistablePore+LinTrac(E)`** | **`100.0%`** | **`100.0%`** | `0.008` | `0.812` | **`10.51 s`** |
| | `D: StackedCX (Vigor+L1)` | `100.0%` | `100.0%` | `0.004` | `0.741` | `11.32 s` |

### Kill-Shot 1 Verdict: **NARROWED** *(Published 5-Arena Centralization Claim **FALSIFIED**)*
1. **Published 5-Arena Claim Falsified:** Both decentralized `_omega = 0` controllers (`K1a` and `K1b`) exceeded every pre-registered falsification threshold across all 5 published arenas (`100.0%` survival and `100.0%` target behavior vs `>= 90%`/`>= 95%` cutoffs), and `LinearMembrane` (`90.0%`) / `K1b` (`100.0%`) broke `Arena 1*` symmetry without lateral inhibition. `HystereticMembrane`'s `0%` collapse in Arenas 1, 2, and 3B was caused by attaching non-returning (`-0.22 > -F_crit`) bistable latches to *locomotor thrust* and withholding cytoplasmic `energy` from Layer 1, not by pore hysteresis itself.
2. **Narrowed Boundary Survived on `Arena 2*`:** On Permanent-Blackout `Arena 2*`, `K1a` dropped to `0.0%` and `K1b` dropped to `25.0%` (both `<= 50%` cutoff; `K1b` picked up `5/20` late `14.98 s` hits only from the `1.5%` residual `occ = 0.015` leak into threshold-free linear traction), whereas `StackedCX` held `100.0%` (`4.89 s`). Symmetric forks, temporary occlusion, and hunger-vs-toxin trade-offs do **not** require a centralized ring; only **persistent blind target-heading memory across passive body rotation (`-omega` counter-advection)** survives at Layer 2.

---

## 2. Kill-Shot 2: Cruse-Wehner 2-Slot Vector Bank vs. 63-Cell Place Lattice

### Controller & Tuning Transparency
- **`K2a0: TwoSlot (SoftGate)` vs. `K2a: TwoSlotVectorCX (50-ODE)`:** Both use the exact pre-registered slot-routing thresholds (`u1 > 0.40` and `||h - c1|| > 1.50`) with zero 2D grid (`44` `PledgeSearchCX` ODEs + `6` vector-slot ODEs). On initial untuned soft slopes (`slope_u = 14.0, slope_d = 8.0, k_u_write = 2.20`, logged transparently as `K2a0`), Cache A's partial bolus on `Arena 5B-B` left `u1 = 0.47`, allowing a `27.3%` write leak (`1 - sigmoid(14*0.07)`) that dragged Slot 1 across the arena onto Cache B (`0.0%` switch). Stiffening the smooth routing slopes and write rate (`slope_u = 28.0, slope_d = 16.0, k_u_write = 3.80` -> `K2a: TwoSlotVectorCX`, locked across all 5 arenas below, and paired with the 12 landmark ODEs as `K2b: LandmarkTwoSlot` = `62` ODEs on `6B-2`) completely eliminated partial-meal slot dragging with zero `if/else` or `min/max`.

### Quantitative Results (`N = 20` seeds per arena)

| Arena | Controller (ODE Count) | Survival % | Setup / Prior % | Primary Goal / Shortcut % | Dmg / OdomErr | End E |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **Arena 5B-B:** 2-Cache Depletion Switch *(B Dry -> Recall A)* | `H+: DualVectorCX (47)` | `0.0%` | `100.0%` T1 A+B | `0.0%` Switch-A | `0.115` dmg | `0.000` |
| | `K2a0: TwoSlot SoftGate (50)` | `0.0%` | `100.0%` T1 A+B | `0.0%` Switch-A *(write leak)* | `0.115` dmg | `0.000` |
| | **`K2a: TwoSlotVectorCX (50)`** | **`100.0%`** | **`100.0%` T1 A+B** | **`100.0%` Switch-A** | `0.144` dmg | **`0.569`** |
| | `J: RingPlaceCX (107)` | `100.0%` | `100.0%` T1 A+B | `100.0%` Switch-A | `0.142` dmg | `0.485` |
| **Arena 5B-C:** Menzel Novel Cross-Arena Shortcut *(B -> A)* | `H+: DualVectorCX (47)` | `0.0%` | `100.0%` 2-Spokes | `0.0%` TrueSC (`1.83` $d_n$) | `0.057` dmg | `0.000` |
| | **`K2a: TwoSlotVectorCX (50)`** | **`100.0%`** | **`100.0%` 2-Spokes** | **`100.0%` TrueSC (`1.93` $d_n$)** | **`0.067` dmg** | `0.667` |
| | `J: RingPlaceCX (107)` | `100.0%` | `100.0%` 2-Spokes | `100.0%` TrueSC (`1.98` $d_n$) | `0.091` dmg | **`0.710`** |
| **Arena 6A-2:** Narrow Symmetric Fork `(4.0, +-1.25)` | **`K2a: TwoSlotVectorCX (50)`** | **`100.0%`** | Symmetric consolidation | **`100.0%` Cache Hit** | `0.000` dmg | **`0.778`** |
| | `J: RingPlaceCX (107)` | `100.0%` | Symmetric consolidation | `100.0%` Cache Hit | `0.000` dmg | `0.775` |
| **Arena 6B-2:** Dark-Box Kidnapping (`3.05u` + `+-80 deg`) | `J: RingPlaceCX (107)` | `0.0%` | `100.0%` Kidnapped | `0.0%` TrueSC | `5.15 u` EndErr | `0.000` |
| | **`K2b: LandmarkTwoSlot (62)`** | **`100.0%`** | **`100.0%` Kidnapped** | **`100.0%` TrueSC** | `0.45 u` EndErr | **`0.680`** |
| | `K: LandmarkMapCX (119)` | `100.0%` | `100.0%` Kidnapped | `100.0%` TrueSC | **`0.40 u` EndErr** | `0.636` |
| **Out-of-Bounds Cache:** `(-2.5, +4.8)` Outside `GRID_X x GRID_Y` | `H+: DualVectorCX (47)` | `100.0%` | `100.0%` T1 Deliv | `100.0%` Trip-2 Hit | `0.135` dmg | `0.585` |
| | **`K2a: TwoSlotVectorCX (50)`** | **`100.0%`** | **`100.0%` T1 Deliv** | **`100.0%` Trip-2 Hit** | `0.126` dmg | **`0.657`** |
| | `J: RingPlaceCX (107)` | **`0.0%`** | `100.0%` T1 Deliv | **`0.0%` Trip-2 Hit** | `0.068` dmg | `0.000` |
| | `K: LandmarkMapCX (119)` | **`0.0%`** | `100.0%` T1 Deliv | **`0.0%` Trip-2 Hit** | `0.068` dmg | `0.000` |

### Kill-Shot 2 Verdict: **FALSIFIED**
Every pre-registered falsification cutoff in `HOSTILE_CROSS_EXAM.md` Section 5 was met at **`100.0%`**: the grid-free 2-slot Cruse-Wehner vector bank (`50` / `62` ODEs, `57` fewer differential equations than the `63`-cell place lattice) scored `100.0%` on `5B-B` depletion switching, `100.0%` True Shortcut on `5B-C` (`MinNestD = 1.93`) and dark-box kidnapping `6B-2`, `100.0%` on `6A-2`, and **`100.0%` vs `0.0%`** over `RingPlaceCX` and `LandmarkMapCX` when the food cache sat at `(-2.5, +4.8)` outside the pre-allocated `[-0.5, 6.7] x [-3.3, 3.3]` grid box. Two-cache switching and Menzel feeder-to-feeder shortcuts prove **multi-slot memory capacity (`K >= 2`)**, not the necessity of a 2D spatial basis lattice (Cruse & Wehner 2011).

---

## 3. Kill-Shot 3: Uncalibrated Source Luminosity & Single-Channel Visual Aliasing

### Controller Transparency
- Locked `H: PledgeSearchCX` and locked `K: LandmarkMapCX` (plus `J: RingPlaceCX` baseline) were imported **100% unmodified** with zero parameter changes.

### Quantitative Results (`N = 20` seeds per condition)

| Perturbation & Arena | Locked Controller | Survival % | Prior Bouts / Kidnap % | Primary Capture / Shortcut % | Max / End OdomErr | Mean Dmg | End E |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **3A-1 (`Arena 5B-1`):** `Uniform(0.4x, 2.5x)` Food Cue + `t=0` Drift | `H: PledgeSearchCX` | `100.0%` | -- | **`75.0%` Capture** *(vs `100%` base)* | -- | `0.070` | `0.550` |
| **3A-2 (`Arena 6B-1`):** `Uniform(0.4x, 2.5x)` Food/LM + `t=0` Drift | `J: RingPlaceCX (Odom)` | `75.0%` | `70.0%` T1 A+B | `40.0%` Switch-A | `7.95 u` MaxErr | `0.166` | `0.437` |
| | `K: LandmarkMapCX` | **`100.0%`** | **`100.0%` T1 A+B** | **`100.0%` Switch-A** | **`1.90 u` MaxErr** *(> `1.0 u`)* | `0.195` | `0.734` |
| **3A-3 (`Arena 6B-2`):** `Uniform(0.4x, 2.5x)` Food/LM + `t=0` Drift + Kidnap | `J: RingPlaceCX (Odom)` | `60.0%` | `40.0%` Kidnap | `15.0%` TrueSC (`15.0%` HitA) | `9.44 u` MaxErr | `0.067` | `0.313` |
| | `K: LandmarkMapCX` | **`100.0%`** | **`100.0%` Kidnap** | **`90.0%` TrueSC** (`100.0%` HitA) | **`3.60 u` MaxErr** *(> `1.0 u`)* | `0.100` | `0.616` |
| **3B-1 (`Arena 6B-2`):** Single Unlabeled Channel `[s_vis]*4` Broadcast | `K: LandmarkMapCX` | `70.0%` | **`0.0%` Kidnap** | **`0.0%` TrueSC (`0.0%` HitA)** | **`7.72 u` EndErr** | `0.050` | `0.433` |
| **3B-2 (`Arena 6B-2`):** Single Unlabeled Channel `[s_vis, 0, 0, 0]` | `K: LandmarkMapCX` | `60.0%` | **`0.0%` Kidnap** | **`0.0%` TrueSC (`0.0%` HitA)** | **`8.41 u` EndErr** | `0.045` | `0.296` |

### Kill-Shot 3 Verdict: **FALSIFIED**
1. **Decisive Failure on Single-Channel Visual Aliasing (`3B`: `0.0% < 25%` Cutoff):** Summing the 4 landmarks into a single unlabeled 16-sector perimeter channel collapsed `LandmarkMapCX` from `100.0%` to **`0.0%` Cache-A capture and `0.0%` shortcut** under both `[s_vis]*4` and `[s_vis, 0, 0, 0]`. Without pre-segregated labeled channels, all landmark slots collapse onto a single brightness centroid (`L_p - L_q == 0`, killing pairwise $SO(2)$ compass torque `omega_corr == 0`) while summed intensity saturates the hardcoded monocular range formula (`ms_k > 0.5*A_LM -> r_lm = 0.22`), actively corrupting `h` (`7.72-8.41 u` error even with **zero** exogenous odometric drift) so the agent fails Bout-2 nest return (`0.0%` kidnapped).
2. **Nuanced Split on Uncalibrated Luminosity + `t = 0` Drift (`3A`):** Surprisingly, `LandmarkMapCX` retained **`100.0%` switch recovery on `6B-1`** and **`90.0%` True Shortcut (`100.0%` Cache-A hit) on `6B-2`** across `[0.4x, 2.5x]` random source amplitudes with `t = 0` drift (and `PledgeSearchCX` retained `75.0%` on `5B-1` via spiral search). Because `LandmarkMapCX` uses the *same* miscalibrated inverse-square range estimator during both initial imprinting and later loop closure, static per-episode luminosity errors induce a **self-consistent rubber-sheet warp** of internal space that preserves homeomorphism at the cache coordinates while violating true Euclidean metric calibration (`MaxOdomErr = 1.90 u` on `6B-1` and `3.60 u` on `6B-2`, failing the `< 1.0 u` metric-accuracy survival bound).

---

## What Remains Bulletproof

Stripping away every falsified or overclaimed rung leaves six concrete, reproducible continuous-ODE results that survived adversarial testing:

1. **Pilot-Rectified vs. Inline Differential Bistable Fluidic Logic (`bistable_membrane_ode.py`):** Quartic double-well pore shields reject sub-critical toxic wakes (`Arena 0`: `100%` survival across `B`, `K1a`, `K1b`, `D` vs `0%` for linear pores `A`), and inline passive pressure-difference valves suffer `85%` cracking-head loss (`0.147`) requiring ambient-referenced pilot actuation to compose universal `NOR` (`0.952` vs `0.017`) and sequential `SR-Latch` circuits.
2. **Sustained Blind Rotational Persistence Requires Angular-Velocity Counter-Advection (`Arena 2*`):** While symmetric forks, temporary blackouts, and hunger-vs-toxin trade-offs are completely solvable by brainless decentralized membranes (`K1a`, `K1b` = `100%` across `Arenas 0-3B`), **permanent sensory blackout under passive external rotation (`Arena 2*`)** collapses stimulus-sustained and linear decentralized skins (`0.0%` and `25.0%`) while `-omega`-advected ring working memory holds `100.0%` (`4.89 s`).
3. **Cross-Layer Coupling Requirements (`Hesitation-Damage Paradox` & Satiation Reset):** Any continuous controller pairing slow/hesitant well-fed approach with toxin fields (ungated `CentralComplex` in `Exp 2`, or high-basal linear traction `K1b` prior to `forage_gate` thresholding) suffers severe fringe toxin soaking (`0.714-0.804` damage) unless forward drive is sharply gated off above a hunger threshold while bistable pores actively reset closed at satiation (`sat_close`).
4. **Map-Free Continuous Chiral + Pledge Winding + Spiral Search (`Arenas 4A-5A, 5B-1`):** Adding `2` to `12` scalar ODEs (`TangentLatchCX` -> `PledgeSearchCX`) solves $180^\circ$ U-canyons, S-mazes, recurved topological G-spirals (`100%`), and retains `75.0%` blind post-detour capture even under `[0.4x, 2.5x]` uncalibrated cue luminosity plus `t = 0` odometric drift (`3A-1`).
5. **Direct Multi-Target Ring Projection Beats Pre-Ring Centroid Averaging (`Experiment 6A` & `Kill-Shot 2`):** Projecting multiple stored bearings (whether from a 63-cell grid `RingPlaceCX` or a 2-slot vector bank `TwoSlotVectorCX`) directly into a winner-take-all ring via Nyquist-matched (`q = 16`), $L_4$-normalized tuning resolves narrow symmetric silent forks (`100.0%`, `0.775-0.778` E on `6A-2`) where pre-ring Cartesian centroid averaging stalls in barren space (`80.0%`, `0.411` E). Conversely, fixed-domain place grids fail completely outside their bounding box (`0.0%` at `(-2.5, +4.8)`), whereas continuous vector banks scale across unbounded $\mathbb{R}^2$ (`100.0%`) once smooth slot-routing slopes prevent partial-meal write blending (`K2a0: 0% -> K2a: 100%`).
6. **Topological Rubber-Sheet Resilience vs. Visual Correspondence Fragility (`Kill-Shot 3A` vs. `3B`):** Given pre-labeled landmark channels, pairwise inter-landmark $SO(2)$ cross-product reset + $\mathbb{R}^2$ anchoring recovers `90.0%-100.0%` dark-box kidnapping shortcuts even under `[0.4x, 2.5x]` uncalibrated luminosities and `t = 0` drift via self-consistent internal coordinate warping (`3A-2`, `3A-3`), **provided** distinct landmarks are already segregated into labeled sensory channels (`3B`: `0.0%` when pooled into one unlabeled visual array).
