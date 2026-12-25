# Hostile Cross-Examination: Force-Logic & Basal Consciousness Simulation Suite

Note on citations: `Working Research Note` refers to the root markdown research note file in this workspace (its filename contains a Unicode em-dash, omitted here to obey the zero em-dash rule). All line numbers cite files as inspected in the clean repository state.

## 1. Steelman Summary

Twelve deterministic RK4 ODE scripts simulate 1D quartic-bistable fluidic valves (`bistable_membrane_ode.py:17-241`) and 2D overdamped disks (`R_BODY=0.45`, 16 radial sensor/thruster sectors, `MASS=1.0`, `DRAG_V=2.2`, `layer1_vs_layer2_arena.py:19-37`) in scalar nutrient, toxin, rival, and beacon fields, plus outer force shells (`R_BUBBLE=1.65`, `layer3_resource_bubble.py:31-35`). Logged 10-to-20-seed runs show: (1) quartic pore latches (`dm`, `layer1_vs_layer2_arena.py:87`) survive a `0.43` toxin wake where linear pores accumulate `1.002` damage (`100%` vs `0%`, Arena 0); (2) uncoupled bistable traction latches (`dc`, line 88) score `0%` food on symmetric forks and rotational blackouts (Arenas 1-2), whereas a 16-node Mexican-hat ring (`W_RING`, lines 98-105) with `-omega` advection, energy-dependent weights, and ring-gated thrust (`StackedCentralComplex`, lines 137-181) hits `100%`; (3) `experiment4`-`experiment6b` progressively favor wall-tangent bistability (`+2` ODEs), velocity/target integration (`+6`), winding and spiral search (`+4`), 1-slot vector memory (`+3`), a 63-node grid (`+63`, winning at `>=2` silent caches), and 4-beacon `SO(2)`/`R^2` loop closure (`+12`).

## 2. Prior-Art Collision Check

Every architectural mechanism in the workspace ladder (`local snap-shut hysteresis -> movement deadlock -> unified inner compass/valence currency -> landmark map only at 2+ stashes`) maps directly onto established literature.

### Braitenberg Vehicles (Braitenberg 1984)

- `LinearMembrane` (`layer1_vs_layer2_arena.py:55-76`, `drive = 1.8*uf - 2.4*ut`) is a 16-channel omnidirectional Vehicle 2b/3a+3b hybrid. Driving down the midline into a central hazard between two equal attractors (`Arena 1`, `lines 202-209`) is a standard Vehicle 2/3 potential-field saddle deadlock.
- `HystereticMembrane` (`lines 79-95`) and the quartic valve/latch circuits in `bistable_membrane_ode.py` (`lines 145-239`) correspond directly to Vehicle 4 (nonlinear threshold jumps) and Vehicle 5 (McCulloch-Pitts threshold logic and recurrent 1-bit flip-flop memory loops). Soft elastomeric snap-through fluidic `NOT`, `AND`, `OR`, and latch circuits are already experimentally demonstrated by Preston et al. (2019, *PNAS*), cited in `Working Research Note` (line 127).

### Randall Beer's Minimally Cognitive Agents (Beer 1990, 1995, 1996, 2003; Slocum, Downey & Beer 2000)

- The codebase's repeated "STRICT ANTI-CHEAT INVARIANT" claiming zero `if/else` or `min/max` inside pure RK4 continuous ODEs (`layer1_vs_layer2_arena.py:9-15`; `experiment5_pledge_and_map_boundary.py:26-30`) is standard Continuous-Time Recurrent Neural Network (CTRNN) methodology from Beer (1990, 1996). Target persistence across sensory occlusion was already demonstrated in continuous-time agents by Slocum, Downey & Beer (2000), prefiguring `Arena 2` and `Trap 4B-3`.
- **Critical deficit relative to Beer:** Beer *evolved* unstructured CTRNN weight matrices via genetic algorithms and analyzed the resulting dynamical attractors post hoc. Zero controllers across `bistable_membrane_ode.py` through `experiment6b_odometric_drift_and_loop_closure.py` are evolved. Every mechanism is hand-coded: `W_RING` (`layer1_vs_layer2_arena.py:98-105`), central finite-difference `-omega` advection (`line 129`), `omega_traj` curvature (`experiment5_pledge_and_map_boundary.py:115`), and pairwise cross-product `omega_corr` (`experiment6b_odometric_drift_and_loop_closure.py:137-149`). Asserting that Layer 1 "selects directly for Layer 2" (`Working Research Note` line 54) conflates sequential programmer patching with evolutionary selection.

### Bjorn Merker's Mobile Steering Bottleneck & Insect Neuroethology

- `CentralComplex` and `StackedCentralComplex` (`layer1_vs_layer2_arena.py:108-181`) directly transcribe Merker's (2007, *BBS*) subcortical selection triangle (target selection + action bottleneck + motivational ranking), Cabanac's (1992) scalar common currency (`val_in = w_food*s_food - w_tox*s_tox`, `line 165`), Barron & Klein's (2016, *PNAS*) insect Central Complex mapping, Zhang (1996) / Kim et al. (2017) `-omega` ring-attractor shifting, and Wu et al. (2003) dNPF hunger-gated aversion suppression (`w_recoil`, `line 158`).
- The upper scripts (`experiment4b` through `experiment6b`) reimplement textbook arthropod navigation models: Fan-Shaped Body path integration (Stone et al. 2017; Lyu, Abbott & Maimon 2022 in `VectorHomeCX`), *Cataglyphis* expanding spiral search (Wehner & Srinivasan 1981 in `PledgeSearchCX`), 1-slot long-term feeder vectors (Collett, Collett & Wehner 1998 in `DualVectorCX`), honeybee cross-arena shortcuts (Menzel et al. 2005 in `Arena 5B-C`), and cue-rotation vs. dark-box displacement probes (O'Keefe & Speakman 1987; Fisher et al. 2019 in `LandmarkMapCX`).
- **Missed collision on the 2+ stashes threshold:** Cruse & Wehner (2011, *PLOS Comput. Biol.*, "No Need for a Cognitive Map") already showed that Menzel's two-feeder shortcut (`Arena 5B-C`) and multi-feeder switching (`Arena 5B-B`) are solved by a decentralized bank of $K \ge 2$ discrete feeder vectors without any 2D metric or topological place-cell grid.

### Control Theory & Cybernetics

- Quartic snap-through (`dx/dt = x - x^3 + F`, `|F_crit| = 0.3849`, `bistable_membrane_ode.py:22, 62`) is a continuous Schmitt trigger (Schmitt 1938) / relay hysteresis deadband for noise rejection.
- Symmetric fork stalling and non-convex obstacle trapping (`Holdout H1`, `Arena 4B`) are standard artificial potential-field local minima and Poincare-Hopf saddle obstructions (Khatib 1986; Koditschek & Rimon 1990). Breaking symmetric saddle stagnation with a bistable handedness state (`c_chir`, `experiment4_detour_and_spatial_memory.py:114-116`) is hybrid hysteresis switching (Sanfelice, Goebel & Teel 2007). The winding accumulator `phi_wind` (`experiment5_pledge_and_map_boundary.py:115, 173`) is a smoothed continuous version of Abelson & diSessa's (1981) Pledge algorithm / Bug boundary-following (Lumelsky & Stepanov 1987).
- Hunger-modulated weights (`w_food(E)`, `w_recoil(E)`) are scalar gain scheduling on an Ashby (1952) essential variable. `LandmarkMapCX` (`experiment6b_odometric_drift_and_loop_closure.py:137-156`) is a continuous complementary pose observer / 2D SLAM innovation loop on $SO(2) \times \mathbb{R}^2$ (Mahony et al. 2008).

### Settled Prior Art vs. Specific Contributions of This Suite

- **Already well-known:** Every individual component on the ladder: Schmitt-trigger pore hysteresis, potential-field saddle deadlocks, chiral hybrid obstacle contouring, Pledge winding accumulation, ring attractors with angular-velocity advection, gain-scheduled motivational weights, vector homing, and landmark-based pose correction.
- **What this coupled continuous-physics setup genuinely sharpens or adds:**
  1. **Inline head-loss vs. pilot actuation bound** (`bistable_membrane_ode.py:128-137` vs `168-177, 205-214`): Shows quantitatively that inline differential bistable valves self-throttle at `0.147` due to cracking-pressure drop and require ambient-referenced pilot gating to compose a 2-stage universal `NOR` (`0.952` vs `0.017`).
  2. **Cross-layer latch stranding and the Hesitation-Damage Paradox** (`layer1_vs_layer2_arena.py:108-181`; `Working Research Note` lines 187-194, 206-208): Demonstrates mechanically why placing an ungated heading ring over bistable pores causes `1.88x` more toxin damage when well-fed (`0.714`) than when starving (`0.379`) and strands open SR-latch pores at satiation unless coupled to active satiation reset (`sat_close`, `line 150`), heading-projected vigor gating (`g_vigor`, `line 174`), and hunger-gated recoil (`w_recoil`, `line 158`).
  3. **Momentum-conserving free-floating leapfrog vs. holdfast deadlock** (`experiment3b_two_bubble_contest.py:134-150`; `experiment3c_substrate_anchor.py:66-74`; `Working Research Note` lines 295-330): Under 1:1 conspecific pair forces, unanchored repulsive perimeters invert Maynard Smith prior residence into `100%` downstream leapfrog (`A1->B, A2->A`), while a bistable benthic drag latch (`g_sub`) produces both `100%` resident retention (`Delta_d = 3.0`) and `100%` Davies dual-resident deadlock (`Delta_d <= 1.5`).
  4. **Centroid-before-ring phantom-midpoint bifurcation** (`experiment6a_place_to_ring_readout.py:139-168`; `Working Research Note` lines 485-502): Demonstrates analytically and numerically that Cartesian centroid readout prior to a winner-take-all ring creates an attracting barren fixed point whenever $Y < 4/3$ (`80%` hit, `0.411` E on `6A-2`), removed with zero extra state variables by Nyquist-matched (`q = 16`, $L_4$-normalized) direct place-to-ring projection (`100%` hit, `0.775` E).

## 3. Artifact Hunt & Counter-Design

### Five Code Artifacts Manufacturing the Deadlock and Upper-Ladder Thresholds

1. **Conflating pore hysteresis with non-returning traction latches (`layer1_vs_layer2_arena.py:68-75` vs `87-94`):**
   - `Arena 0` (`0_noisy_baseline`, `lines 189-200`) kills `LinearMembrane` (`0.0%` survival, `1.002` dmg) solely because its linear *pores* (`K_LIN_P = 0.65`, `line 68`) reopen inside the `0.43` post-wave toxic wake (`line 196`), whereas `HystereticMembrane`'s bistable *pore shields* `m_i` (`line 87`) stay sealed (`100.0%` survival).
   - However, `HystereticMembrane` also attaches 16 uncoupled bistable latches `c_i` to *locomotor thrust* (`line 88`: `dc = ((c[i] - c[i] ** 3) - 0.22 + 1.55 * s_food[i] - 1.95 * s_tox[i]) / 0.12`). Because rest bias `-0.22 > -F_crit` (`-0.3849`), any transient cue with `s_food[i] > (0.3849 + 0.22) / 1.55 = 0.390` snaps `c_i` permanently into the upper basin ($c^* \approx +0.875$ at zero input), preventing self-reset without toxin.
   - Later, when the author needed Layer-3 perimeter latches to avoid 16-sector co-saturation (`layer3_resource_bubble.py:76-81`), the bias was set to `-0.50 < -F_crit` with a comment explicitly noting the co-saturation bug.
   - Because memoryless `LinearMembrane` already achieved `90.0%` food in `Arena 1` and `100.0%` food (`0.979` End E) in `Arena 2` (`Working Research Note` lines 179, 183), combining `Agent B`'s bistable *pores* (`line 87`) with `Agent A`'s linear *traction* (`lines 69-75`) breaks the `Arena 0/1/2` catch-22 without any central ring.

2. **Holonomic radial hovercraft geometry with zero self-generated torque (`layer1_vs_layer2_arena.py:326-337`):**
   - Line 337 sets `dom = (-DRAG_W * om + tau_ext) / INERTIA`. Across every script from `layer1_vs_layer2_arena.py` through `experiment6b`, the body generates zero angular steering torque from its own actuators; all 16 sector forces sum linearly through the center of mass (`lines 329-330`).
   - Exact vector cancellation into the `0 deg` hazard on a symmetric `+-45 deg` fork is enforced by holonomic $O(2)$ force summation. In a non-holonomic bilateral body (Braitenberg Vehicle 2b/3b, nematodes, planarians, fly larvae) where lateral asymmetry produces angular torque $\tau_{\text{self}} \propto \sum \text{drive}_i \sin\phi_i$, the `0 deg` heading facing a central repulsive core between two attractors is an unstable rotational saddle that breaks symmetry mechanically without a heading ring.

3. **Arena 2 blackout-window tuning (`layer1_vs_layer2_arena.py:211-220, 234`):**
   - Blackout `occ` (`line 215`) terminates at `t = 9.8 s` inside a `16.0 s` trial, leaving `6.2 s` of full visibility. `Agent B` scores `0.0%` food (`End E = 0.162`) only because its non-returning `-0.22` traction latches propel it at full `F_MAX = 2.6` along the rotated `+130 deg` skin vector throughout the `8 s` blackout, whereas `Agent A` relaxes toward zero thrust in darkness and captures food at `11.37 s` (`100.0%`).

4. **Withholding intracellular energy (`_energy`) from Layer-1 controllers (`layer1_vs_layer2_arena.py:64, 84` vs `115, 145`):**
   - Both `LinearMembrane.deriv_and_act(..., _omega, _energy)` (`line 64`) and `HystereticMembrane.deriv_and_act(..., _omega, _energy)` (`line 84`) ignore `energy`, whereas `CentralComplex` and `StackedCentralComplex` read `energy` (`lines 121, 149-158`). Cytoplasmic ATP/ADP concentration is locally accessible to every membrane receptor and ion channel in a single cell without centralizing computation. Crediting "Layer 2 Common Currency" for avoiding `Arena 3A` (`E0 = 0.85`) while crossing `Arena 3B` (`E0 = 0.20`) is an artifact of denying Layer 1 access to its own metabolic state variable.

5. **Upper-ladder artifacts (discounted Newton-3 reactions, 1-slot pigeonhole, and hidden range/channel priors):**
   - **Discounted Newton-3 reactions:** Despite claiming "strict Newton's 3rd Law reaction forces on the agent body" (`layer3_resource_bubble.py:16-17`; `Working Research Note` line 235), `layer3_resource_bubble.py` attenuates body reaction forces to `0.28x` for pocket drag (`line 328`), `0.45x` for rival pushing (`line 365`), and `0.35x` for toxin bolus deflection (`line 377`), discarding `55%-72%` of reaction momentum (repeated in `experiment3_phase_sweep.py:135, 166, 177` and `experiment3c_substrate_anchor.py:391, 425, 436`). Line 328 also applies `0.85 * f_cup` to anchor "free-floating" `L3` onto immovable (`mob = 0`) patches.
   - **1-slot vs. 2-cache pigeonhole:** `experiment5b_vector_vs_place_map.py:51-99` restricts map-free `DualVectorCX` to `1` slot (`3` ODEs) on `2`-cache tasks (`Arenas 5B-B, 5B-C`) against a pre-bounded `63`-cell grid (`GRID_X in [-0.5, 6.7]`, `GRID_Y in [-3.3, 3.3]`, `experiment5_pledge_and_map_boundary.py:42-43`).
   - **Monocular range oracle and pre-labeled landmark channels:** `VectorHomeCX` (`experiment4b_chirality_limits.py:100`), `PledgeSearchCX` (`experiment5_pledge_and_map_boundary.py:106`), `RingPlaceCX` (`experiment6a_place_to_ring_readout.py:113`), and `LandmarkMapCX` (`experiment6b_odometric_drift_and_loop_closure.py:51-52, 110, 128, 180, 322-341`) hardcode exact world emission amplitudes (`A_LM = 2.20`, food `~1.52`) and falloff radii (`R0_LM = 7.0`, food `5.0`) inside the controller to invert single-frame scalar intensity into metric distance, deliver the 4 landmarks on 4 interference-free labeled channels, and delay odometric drift onset until `t ~ 1.5 s` (`line 369`), after novelty-annealed imprinting (`nov_k = 1 - a_mem[k]`, `lines 159-163`) completes.

### Strongest Decentralized Counter-Architecture (`DecentralizedTuringMembrane`)

Construct a brainless, strictly decentralized 32-ODE perimeter controller (16 pore latches $m_i$ + 16 local actin-like protrusion states $a_i$; zero `W_RING`, zero `-omega` advection, zero `g_vigor` attention readout, zero `if/else` or `min/max`), modeled on leukocyte/amoeba membrane-tension polarization (Meinhardt 1999) and decentralized echinoderm nerve rings (Kano et al. 2017):

- **Local ATP-gated bistable pore shields:**
  $$\tau_p \dot{m}_i = (m_i - m_i^3) + B_{\text{shield}} + 0.75\,\sigma(15(E - 0.90)) + \alpha_{\text{tox}} S^{\text{tox}}_i - \alpha_{\text{clr}}\,\sigma(12(0.82 - E)) S^{\text{food}}_i$$
- **Nearest-neighbor excitation with global perimeter membrane-tension depletion (self-depolarizing in darkness):**
  $$\tau_a \dot{a}_i = -a_i + \sigma\!\Big(\beta_a\big(\kappa_0 a_i + \kappa_1(a_{i-1} + a_{i+1}) - \kappa_{\text{ten}}\bar{a} - \theta_a + w_f(E) S^{\text{food}}_i - w_t S^{\text{tox}}_i\big)\Big)$$
  where $\bar{a} = \frac{1}{16}\sum_{j=0}^{15} a_j$ represents passive lipid-bilayer tension around the closed perimeter, tuned with $\kappa_0 + 2\kappa_1 < \theta_a + \text{threshold}$ at $S^{\text{food}} \equiv 0$ so protrusions decay to `0` within `~0.3 s` under blackout rather than staying latched on rotated skin.
- **Local sector thrust with cytoplasmic ATP nociceptive gating:**
  $$\text{drive}_i = g_{\text{pro}}(E)\,a_i - w_{\text{rec}}(E)\,S^{\text{tox}}_i$$
  with local $s(E) = \sigma(10(0.38 - E))$, $w_f(E) = 0.75 + 3.60\,s(E)$, $w_{\text{rec}}(E) = 3.80(1 - 0.75\,s(E))$, and `_omega` disconnected (`0`).

### What Survives vs. What Breaks It

- **Survives (collapsing Arenas 0-3B as evidence for centralized consciousness):**
  - `Arena 0`: Bistable $m_i$ seals through the `0.43` post-wave wake and closes locally at $E \ge 0.90$ (`~100%` survival).
  - `Arena 1`: Local polymerization plus perimeter tension $-\kappa_{\text{ten}}\bar{a}$ creates a Meinhardt pitchfork instability selecting a single pseudopod (`+45 deg` or `-45 deg`) with no central brain. Note also that `W_RING` itself (`layer1_vs_layer2_arena.py:99-105`) is mathematically isomorphic to a decentralized circumoral nerve ring in a brainless sea urchin or brittle star.
  - `Arena 2` (as coded, blackout ending at `t = 9.8 s`): Stimulus-sustained $a_i$ decays to `0` in darkness, preventing backward rotated-skin propulsion during the swirl, conserving energy, and re-polarizing onto food at `t = 9.8 s` (`100%` capture, matching `LinearMembrane`).
  - `Arenas 3A & 3B`: Local ATP gating yields well-fed avoidance in `3A` and starving sprint-crossing (with pores snapping shut mid-band) in `3B`.
- **Breaks (the narrower physical boundary that remains defensible):**
  - **Permanent sensory blackout paired with passive external rotation** (e.g., `occ = 0.015` for `t in [1.8, 16.0 s]` plus external swirl torque with zero inertial or rheotactic cue, or `Trap 4B-3` combined with passive spin): stimulus-sustained $a_i$ decays and stalls, while self-sustaining $a_i$ rotates with the anatomical skin unless counter-advected by an angular-velocity signal `-omega`.
  - **Multi-bout coordinate-frame composition** (`Trap 4B-2`, `Arenas 5B-B, 5B-C, 6B-2`): integrating $\dot{\mathbf{h}} = R(\hat{\theta})\mathbf{v}_{\text{body}}$ and aligning inter-landmark vectors after arbitrary dark-box rotations requires global frame transformation rather than purely local skin dynamics.

## 4. Overclaim Audit

### (a) What the Runs Mechanically Demonstrate

- Smooth quartic double-well + Boltzmann-pore RC ODEs (`bistable_membrane_ode.py:17-241`) reject sub-threshold periodic forcing (`0.32 sin 3t`), fail naive static implication, unrectified `OR` (`0.488`), and inline differential `OR` (`0.147`), and produce pilot-rectified `INHIBIT`/`AND`/`OR`, spring-tethered `AND`, a linear-spring Gaussian-window comparator (`sim_active_resist`, `lines 194-196`, which is not a bistable valve), a 2-stage `NOR` (`0.952` / `0.017`), and a sequential `SR-latch`.
- Across fixed-seed 2D RK4 arenas (`layer1_vs_layer2_arena.py` through `experiment6b_odometric_drift_and_loop_closure.py`), each hand-coded extension to a torque-free radial thruster disk clears the specific failure mode built for its predecessor, preserves prior regressions (aside from `5D-1` timing out at `0%` capture, `Working Research Note` lines 430, 437), and reproduces targeted dynamical couplings: EB/FB vigor decoupling (`Arena 3A/3B`), free-floating leapfrog vs. holdfast prior residence/deadlock (`experiment3b`, `experiment3c`), centroid phantom-midpoint failure vs. $L_4$ direct ring projection (`experiment6a`), and cue-rotation double dissociation (`Arena 6B-3`).

### (b) What Is Plausible Extrapolation (Unproven by These Runs)

- **Evolutionary causation and evolvability** (`Working Research Note` lines 10, 51-54, 199, 558-572): The continuous suite contains zero selection, mutation, inheritance, or fitness-landscape runs. Every layer jump is a human-authored code patch.
- **Biological circuit homology** (`Working Research Note` lines 67-71, 168-169, 206-208, 527-530): Identifying `W_RING` and central finite-difference `(omega / (2*D_PHI))*(r[i+1]-r[i-1])` (`layer1_vs_layer2_arena.py:129`) with *Drosophila* E-PG/P-EN twin rings, `w_recoil(E)` with dNPF, and `lm_state` with ER-neuron Hebbian plasticity is analogical, relying on hardcoded monocular source amplitudes (`A_LM = 2.20`, `R0_LM = 7.0`, `experiment6b_odometric_drift_and_loop_closure.py:51-52, 128`), 4 pre-segregated landmark channels (`lines 110, 322-341`), and attenuated single-agent Newton-3 reactions (`layer3_resource_bubble.py:328-329, 365-366, 377-378`).
- **Phylogenetic origin of human formal logic** (`Working Research Note` lines 8-11, 33, 132): Building `NOR` plus an `SR-latch` from bistable valves shows finite-state substrate universality (equivalent to pneumatic or relay logic), not that human syntactic deduction descended from cellular turgor gates.

### (c) Where Leaps Toward Subjective Experience or Consciousness Remain Unproven Hypothesis

The workspace executes a scope-note motte-and-bailey. `Working Research Note` lines 10 and 48-50 disclaim Chalmers' Hard Problem and restrict claims to functional architecture, yet the surrounding text and source notes repeatedly assert phenomenal claims:

- `Working Research Note` line 8: "Formal logic and subjective experience did not emerge top-down... Both grow bottom-up from the physical mechanics of a bounded system..."
- `Working Research Note` line 51: "First-person operational perspective emerges when decentralized Layer 1 skin reflexes break down..."
- `Working Research Note` lines 59, 65: "The Central Complex outputs a Unified First-Person Scene (Integrated Subjective State)" and "First-Person Experiential Scene: 'I am here, and this hurts/attracts me.'"
- `Working Research Note` line 71 and `source/pushing, blocking, letting, resisti.txt:65`: "weighing felt starvation directly against felt threat. That internal 'common currency' of better-or-worse for the organism is the raw material of feeling."
- `Working Research Note` line 79: "basal valenced spatial experience"
- `source/pushing, blocking, letting, resisti.txt:36-38`: "where 'it feels like something to be' physically takes root."

Mechanically, `starve_mod` (`layer1_vs_layer2_arena.py:155`), `val_in` (`line 165`), `g_vigor` (`line 174`), and `frust` (`experiment4_detour_and_spatial_memory.py:99`) are algebraic sigmoid gain schedules and polar-histogram filters indistinguishable in kind from battery-aware mobile robot navigation (VFH+ weighted by state of charge). Neither summing sensor streams into a 16-element array `r[i]` nor retaining the "informational friction" metaphor from the shelved quantum-antenna note (`source/incompressible-universe-paradigm.md:20-26`; `Working Research Note` line 94) bridges action-selection ODEs to subjective feeling.

## 5. Three Kill-Shot Experiments

Each experiment runs in seconds on CPU using the existing RK4 harness without altering existing files (implement in a separate throwaway test script).

### Kill-Shot 1: Decentralized Brainless Membrane & Non-Holonomic Body Test

- **Target claim:** The Layer 1 -> Layer 2 "Decentralized Hysteresis Trap" (`Working Research Note` lines 51-54, 199).
- **Design:** Evaluate (i) `DecentralizedTuringMembrane` from Section 3 (16 ATP-gated bistable pores $m_i$ + 16 nearest-neighbor/tension protrusions $a_i$ decaying in darkness, `_omega` unused, zero `W_RING`, zero `g_vigor`) and (ii) a `PoreHysteresis + LinearTraction(E)` chimera (`m_i` from `layer1_vs_layer2_arena.py:151` paired with energy-scaled `uf_i, ut_i` from `lines 69-75`) across all 5 published `layer1_vs_layer2_arena.py` arenas (`N = 20` seeds each). Add two diagnostic variants: **Permanent-Blackout `Arena 2*`** (`occ = 0.015` across `t in [1.8, 16.0 s]`) and **Non-Holonomic Bilateral `Arena 1*`** (replace `dom` on `line 337` with self-torque proportional to $\sum \text{drive}_i \sin\phi_i$).
- **Pass/Fail Outcome:**
  - **Falsifies core Layer 1 -> Layer 2 thesis if:** Any decentralized `_omega = 0` controller hits `>= 90%` survival and `>= 90%` target behavior across all 5 published arenas (`Arena 0` surv `>= 90%`, `Arena 1` food `>= 90%`, `Arena 2` food `>= 90%`, `Arena 3A` food `<= 10%` and surv `>= 95%`, `Arena 3B` food `>= 90%` and surv `>= 95%`), or non-holonomic torque breaks `Arena 1*` symmetry at `>= 90%` without lateral inhibition.
  - **Thesis survives (strictly narrowed) only if:** Both decentralized controllers collapse to `<= 50%` capture on Permanent-Blackout `Arena 2*` while `StackedCX` holds `>= 90%`, forcing retraction of symmetric forks and valence trade-offs as centralization drivers and narrowing Layer 2 strictly to blind rotational working memory.

### Kill-Shot 2: Cruse-Wehner 2-Slot Vector Bank vs. 63-Cell Place Lattice

- **Target claim:** The `2+` silent-cache threshold forcing a 2D place map (`experiment5b_vector_vs_place_map.py`; `Working Research Note` lines 478-480, 569-570).
- **Design:** Extend `DualVectorCX` (`experiment5b_vector_vs_place_map.py:51-99`, `47` ODEs) by `+3` scalar ODEs to a grid-free **2-slot home-referenced vector bank** $\{(c_{1x}, c_{1y}, u_1), (c_{2x}, c_{2y}, u_2)\}$ (`50` ODEs total, zero place cells). Route `reward_write` smoothly to slot 1 when empty or within `||h - c_1|| < 1.5` and to slot 2 when slot 1 is consolidated (`u_1 > 0.4`) and distant; project both unit bearings `(c_m - h) / ||c_m - h||` directly onto the 16-sector ring weighted by $u_m^4 e^{-0.75 d_m}$ (`experiment6a_place_to_ring_readout.py:153-168`); apply local empty-contact extinction to `u_m` (`experiment5b_vector_vs_place_map.py:94-97`); and attach the 12 landmark-anchor ODEs (`62` ODEs vs `119` in `LandmarkMapCX`) for `Arena 6B-2`. Run `N = 20` seeds across `Arenas 5B-B`, `5B-C`, `6A-2`, and `6B-2`, plus an out-of-bounds cache at `(-2.5, +4.8)` outside `GRID_X x GRID_Y` (`experiment5_pledge_and_map_boundary.py:42-43`).
- **Pass/Fail Outcome:**
  - **Falsifies the 2D-map threshold claim if:** The grid-free 2-slot controller achieves `>= 90%` survival, `>= 90%` Cache-A switch on `5B-B`, `>= 90%` True Shortcut (`MinNestD > 1.50`) on `5B-C` and `6B-2`, `>= 95%` hit rate on `6A-2`, and `100%` vs `0%` superiority over fixed-grid `RingPlaceCX` on out-of-bounds cache `(-2.5, +4.8)`.
  - **Thesis survives only if:** Discrete vector-slot competition drops to `<= 60%` success due to continuous write-blending or slot aliasing without an underlying spatial basis lattice.

### Kill-Shot 3: Uncalibrated Source Luminosity & Single-Channel Visual Aliasing

- **Target claim:** Zero-oracle sensory honesty and world-anchored cognitive mapping (`experiment5_pledge_and_map_boundary.py`; `experiment6b_odometric_drift_and_loop_closure.py`).
- **Design:** Import locked `H: PledgeSearchCX` (`experiment5_pledge_and_map_boundary.py:66-197`) and locked `K: LandmarkMapCX` (`experiment6b_odometric_drift_and_loop_closure.py:72-315`) with zero controller edits (`N = 20` seeds per perturbation):
  - **Perturbation 3A (Uncalibrated luminosity + `t = 0` drift):** Draw each food cue and passive landmark amplitude independently per episode from $A_m \sim \text{Uniform}(0.4 A_0, 2.5 A_0)$ instead of fixed `f_amp = 1.50` and `A_LM = 2.20` (stressing hardcoded range inversions at `experiment5_pledge_and_map_boundary.py:106` and `experiment6b_odometric_drift_and_loop_closure.py:128, 180`), and remove the `t = 1.5 s` drift grace ramp in `drifted_body_odometry` (`line 369`: set `d_act = drift_scale` from `t = 0.0 s`).
  - **Perturbation 3B (Unlabeled single visual channel):** Sum all 4 passive landmarks into one shared 16-sector intensity array `s_vis[i] = sum_m s_lms[m][i]` instead of passing 4 pre-segregated labeled channels (`experiment6b_odometric_drift_and_loop_closure.py:110, 322-341`).
- **Pass/Fail Outcome:**
  - **Falsifies "strict sensory honesty / world-anchored cognitive map" if:** Under Perturbation 3A, `PledgeSearchCX` drops below `50%` capture on `Arena 5B-1` and `LandmarkMapCX` drops below `40%` Cache-A recovery or shortcut on `Arenas 6B-1` and `6B-2` (with `MaxOdomErr > 2.0 u`), OR under Perturbation 3B, `LandmarkMapCX` drops below `25%` on `Arena 6B-2`.
  - **Thesis survives only if:** `LandmarkMapCX` retains `>= 80%` capture and `< 1.0 u` odometric error across `[0.4x, 2.5x]` uncalibrated luminosities with drift active from `t = 0.0 s`.
