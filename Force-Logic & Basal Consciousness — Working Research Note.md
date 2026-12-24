# **Force-Logic & Basal Consciousness: A Working Research Note**

**Status:** Living Working Draft (RFC / Architecture Decision Record)  
**Purpose:** A single canonical reference for the bottom-up force-logic and basal-consciousness framework, including the intellectual lineage, prior art, and earlier exploratory paths that were tested, narrowed, or set aside.

# **1\. Core Thesis**

Formal logic and subjective experience did not emerge top-down from disembodied symbols or linguistic syntax. Both grow bottom-up from the physical mechanics of a bounded system maintaining itself under contact with an environment.

At the floor of biology, a living boundary operates through a compact mechanical basis—**signed pushing/pulling, blocking, letting/merging, active resisting, and dragging**—coupled with physical memory (**hysteresis** / snap-through bistability). Together, these mechanics form a functionally complete finite-state machine before neurons or symbols exist. Scaled up into a mobile organism where local skin reflexes break down under whole-body movement conflicts, evolution centralizes navigation and homeostatic stakes into **basal consciousness** (framed here strictly as a *functional and structural architecture*, not a metaphysical solution to Chalmers' Hard Problem): a first-person operational scene where an egocentric spatial map collides with valenced decision-making to resolve action bottlenecks. Human language and identity—what can be compressed to *"subjective self-conscious syntactical narrative"*—sit much higher on the stack as a late overlay, not the foundation.

# **2\. Force Operators & State-Transition Mechanics**

Before nervous systems or symbols existed, a deformable membrane interacting with an external field was already executing conditional gating and state transitions purely through mechanical vectors.

> **Architectural Correction (Why a Naive 5-to-5 Propositional Table Fails):**  
> An earlier draft mapped `pushing, blocking, letting, resisting, dragging` one-to-one onto textbook propositional connectives (`IF...THEN, NOT, OR, IFF, AND`). Formal inspection exposes three algebraic seams in a static 5-to-5 bijection:
> 1. **Vacuous truth breaks static `Pushing <-> IF...THEN (!p || q)`:** Material implication evaluates to `true` (`1`) when `p` is `false` (`0`), whereas an unpushed membrane does not fire downstream. Physically, pushing is a **causal state transition** (or hysteretic latch `SET`: $m_{t+1} = m_t \lor p_t$), satisfying dynamical entailment ($p_t \Rightarrow m_{t+1}$) without firing at rest.
> 2. **Arity & tonic supply in `Blocking` and `Letting`:** Blocking physically requires *two* quantities—a supply flux $s$ and a barrier force $p$—making it natively an **INHIBIT** gate ($s \land \neg p$) that reduces to unary `NOT` ($\neg p$) only under tonic background pressure ($s = 1$). Likewise, Talmy's *letting* (opening pore $g$ so existing momentum $s$ passes) is gated transmission (**AND**, $s \land g$), whereas **OR** ($p \lor q$) requires two rectified channels merging into one downstream chamber.
> 3. **Active turgor vs. passive stiffness in `Resisting`:** Passive resistance "without firing back" ($p = 1, q = 0$) makes `p === q` evaluate to `false`. `IFF / XNOR` ($p \leftrightarrow q$) holds specifically for **active homeostatic counter-pressure**, where internal turgor $q$ pushes back to balance external load $p$ at zero net boundary deflection ($|p - q| = 0$), while net boundary strain/rupture tracks `XOR` ($p \oplus q$).
>
> Separating **combinational flux gates** (monostable self-returning pores) from **sequential latch transitions** (bistable snap-through hysteresis), and distinguishing **signed force polarity** (`push`/`pull` via $\Delta P = P_{\text{ext}} - P_{\text{int}}$) from **kinematic coupling** (`dragging`), yields a physically honest mechanical basis:

| Mechanical Operation | Physical Inputs | Output Observable | Formal State / Gate Law | Boundary Mechanics |
| :---- | :---- | :---- | :---- | :---- |
| **Blocking** | Supply flux $s$, pinch/barrier $p$ | Transmitted flux | **INHIBIT:** $s \land \neg p$ *(reduces to `NOT` $\neg p$ at tonic $s=1$)* | Pinching a channel or raising a barrier to arrest an incoming flux vector. |
| **Letting (Gated)** | Supply flux $s$, pore signal $g$ | Transmitted flux | **AND (Enablement):** $s \land g$ | Removing restraint / opening a normally-closed pore so existing momentum passes. |
| **Merging (Dual Yield)** | Channel fluxes $p, q$ (pilot-rectified) | Shared chamber pressure | **OR:** $p \lor q$ | Two baseline-referenced pores yielding into a common volume while sealing inactive channels against backflow. |
| **Dragging** | Coupled bodies driven by $p, q$ | Joint snap-through | **AND (Coupled Load):** $p \land q$ | Tethering two bistable domains so neither can transition without dragging the other over its barrier. |
| **Resisting (Active)** | External load $p$, internal turgor $q$ | Zero net deflection / integrity | **IFF / XNOR:** $p \leftrightarrow q$ *(strain/rupture = `XOR` $p \oplus q$)* | Matching external load with active internal counter-pressure to hold boundary equilibrium. |
| **Pushing + Hysteresis** | Directed pulse $p_t$, reset $r_t$, state $m_t$ | Next bistable state $m_{t+1}$ | **SR Latch (`SET`/`RESET`):** $m_{t+1} = (m_t \lor p_t) \land \neg r_t$ | Driving a double-well membrane past its saddle-node threshold so the deformation persists after force ends. |

**Functional Completeness Note:** Biology does not need to mirror a logic textbook's five connectives. A single **INHIBIT** valve ($s \land \neg p$) supplied with tonic pressure ($s = 1$) plus a **1-bit hysteretic latch** is already functionally complete for any combinational circuit and any **Finite State Machine (FSM)**.

# **3\. The Architectural Stack (From Membrane to Narrative)**

## **Layer 0: Body & Physical Memory**

* **Body:** A deformable, bi-stable membrane container with at least two distinct operational zones (or channels).  
* **Memory (Hysteresis):** Physical memory of the force the boundary just experienced—the system's current state depends not only on present input, but on the prior deformation path it resisted or yielded to.

## **Layer 1: Force-to-Logic Grammar**

The mechanical operators (`blocking`, `gated letting`, `merging`, `dragging`, `active resisting`, and `hysteretic pushing`) operate across the membrane's zones and channels, turning physical contact into noise-tolerant combinational gates and sequential latches without symbolic representation.

## **Layer 2: Basal Consciousness (Functional Architecture & The Two Pillars)**

> **Scope Note (Functional Architecture vs. The Hard Problem):**  
> Layer 0–1 mechanics alone do **not** entail subjective experience—a plant guard cell (stoma) or a silicone pneumatic gripper possesses bistable hysteresis and mechanical logic gates without a first-person scene. Following **Merker (2007)** and **Barron & Klein (2016)**, Layer 2 frames "basal consciousness" strictly as a **functional/structural phase transition**: explaining *why* and *where* mobile organisms must compress distributed boundary vectors into a single egocentric spatial model weighted by **Cabanac's (1992)** affective "common currency" to resolve whole-body action bottlenecks (leaving Chalmers' metaphysical Hard Problem bracketed outside the model).

First-person operational perspective emerges when decentralized Layer 1 skin reflexes break down under locomotion conflicts—specifically through an empirically verified **three-step evolutionary bind (The Decentralized Hysteresis Trap, Section 8)**:
1. **Noisy toxins force Layer-1 hysteresis:** Memoryless linear membranes die in flickering toxic wakes because single-valued pores reopen prematurely; double-well snap-through hysteresis is mandatory to survive.
2. **Local skin hysteresis breaks mobile navigation:** Once bistable memory is installed locally in the perimeter, symmetric forks latch *multiple* opposing sectors into full saturation simultaneously (destroying gradient tie-breaking), and body rotations carry latched skin sectors off-axis so the organism actively swims away from occluded targets.
3. **Layer 1 therefore selects directly for Layer 2:** Escaping multi-sector lockup and body-frame memory drift requires centralizing competition into a single **winner-take-all egocentric heading ring** counter-rotated by angular velocity ($-\omega$), paired with a **valence-gated motor vigor brake** stacked over parallel peripheral withdrawal reflexes.

**Flow:**

1. **Sensory Inputs** (Vision, Mechanosensation, Olfaction) feed into the **Central Complex** (Egocentric 3D Vector Map, Integrated Head-Direction Ring, Valenced Action Selection).  
2. The Central Complex outputs a **Unified First-Person Scene** (Integrated Subjective State).

| Pillar 1: The Egocentric Spatial Map ("Where things are") | Pillar 2: Valenced Decision-Making ("What matters right now") |
| :---- | :---- |
| Converts external pressure, light, and body orientation into a single 3D vector scene. | Converts internal homeostatic state (hunger, damage, fatigue) into non-neutral intrinsic values (`+` / `-`). |

**Combined Output:** *First-Person Experiential Scene — "I am here, and this hurts/attracts me."*

**Working Biological Example (The Fruit Fly):**

* **The Geometry:** The fly's Central Complex builds an egocentric heading vector: *"Object X is 30 degrees to the left; obstacle Y is approaching fast on the right."*  
* **The Valence:** Mechanosensors and neuromodulatory networks (dopamine, octopamine) overlay an affective rating onto those vectors: *"Object X is fruit smell (high positive value), amplified because I am starving. Obstacle Y is a looming shadow (high threat / negative value)."*  
* **The Action Bottleneck:** Because a single body cannot execute two incompatible movements at once, the system must collapse competing vectors into one unified action choice—weighing felt starvation directly against felt threat. That internal "common currency" of better-or-worse for the organism is the raw material of feeling.

## **Layer 3: Territory & The Resource Bubble**

Boundary logic does not stop at the physical skin or cell wall. An organism's operational boundary extends outward into **territory**: not only *"inside me vs. outside me,"* but *"inside my resource bubble vs. outside my resource bubble."* The same push/block/let/resist/drag and valence dynamics scale directly to defending, yielding, or expanding a resource perimeter.

## **Layer 4: Syntactical Narrative (Human Overlay)**

At the top of the stack sits **subjective self-conscious syntactical narrative**—the storied self that weaves sensory data, memory, and social pressure into an ongoing linguistic identity. Keeping Layer 2 (basal valenced spatial experience) cleanly separated from Layer 4 (linguistic narrative) prevents confusing human storytelling with the physical floor of consciousness.

# **4\. The Pruning Trail: Convergence Artifacts (What Was Kept vs. Set Aside)**

This framework did not appear fully formed. It converged out of several earlier notes, philosophical detours, and coding prototypes across information theory, physics, biology, and contemplative systems. Recording what was explored—and what was ruled out or demoted—keeps the active model honest.

## **A. Information Theory, Biology & Epistemology (`what-is-information.md`)**

* **What was explored:** A wide synthesis spanning Bateson ("a difference that makes a difference"), Shannon uncertainty and channel capacity, Kolmogorov/Chaitin algorithmic irreducibility, Maxwell's Demon and Landauer's Principle, protocell semi-permeable membranes ("hash collision" errors when a toxin mimics a nutrient), evolutionary false-positive bias (the smoke-detector principle), Searle's Chinese Room, epistemology (Justified True Belief and Gettier problems), cognitive dissonance, and organizational learning.  
* **What survived:** Treating information as physically real and thermodynamically costly; grounding the earliest sensing-and-responding loop in a semi-permeable membrane with immediate survival stakes; and distinguishing raw syntactic manipulation from embodied, valenced meaning.  
* **What was scoped out:** Broad societal disinformation, institutional lag, and media-ecosystem analyses—valuable in their own right, but downstream from the core mechanism of basal cognition.

## **B. The "Incompressible Universe" Paradigm (`incompressible-universe-paradigm.md`)**

* **What was explored:** An earlier top-down metaphysical framework treating the universe as an enumerated, computationally irreducible state-space, the brain as a biological transducer ("glutamate bridge" quantum antenna), consciousness as a Markovian trajectory through instantaneous states, and qualia as **Approximated Informational Friction (AIF)** measured via data-compression proxies.  
* **What survived:** The intuition that subjective texture relates to **friction and constraint** (a finite system meeting an environment it cannot trivially compress), the emphasis on trajectories/history, and the discipline of demanding testable proxies.  
* **What was shelved / ruled out:** Unverified metaphysical claims (the brain as a quantum antenna tuning into a universal state-space, or the glutamate-cleft quantum amplifier). Moving from speculative physics down to verifiable membrane mechanics, hysteresis, and known insect neuroanatomy (Central Complex) stripped out the metaphysical overhead.

## **C. The "Jungle of Awareness" Prototype (`jungle_simulation.py`)**

* **What was explored:** A runnable Python and SQLite evolutionary simulation (`DynamicJungleSimulation`) modeling observers (`RandomWalk`, `CoherenceSurvivor`, `BornRuleSurvivor`, `DynamicAdapter`, `TyrantAdapter`, `PurifierAdapter`) navigating a weighted node graph with diploid-style allele genetics, mutation metabolic load, noisy challenge perception, and node coherence/influence feedback loops.  
* **What survived:** The core methodology—refusing to leave philosophy purely verbal and instead stress-testing ideas in deterministic, inspectable simulations where perception errors and energy budgets have concrete costs.  
* **What was outgrown:** Abstract discrete graph traversal lacks continuous space, directional force vectors, membranes, and physical hysteresis. That limitation directly motivated moving toward spatial, deformable-boundary, and fluidic/lattice simulations.

## **D. Cobordisms & Higher Category Theory (`cobordism-and-quantum-field-theory.md`)**

* **What was explored:** Notes on Jonathan Gorard's exposition of cobordisms in Quantum Field Theory—framing moments or spatial slices as boundaries of higher-dimensional spacetime volumes, and path integrals as infinity-functors across histories.  
* **What survived (as a conceptual lens only):** Thinking about identity and state evolution as **boundary-to-boundary transformations** rather than static, isolated objects.  
* **What was kept out of the core claim:** Quantum field theory and higher-category formalism are not used as load-bearing explanations for biological consciousness.

## **E. Five Phases / Wuxing & Embodied Posture (`wuxing-reference-manual.md`)**

* **What was explored:** Classical Chinese Five Phases (*Wuxing* — Wood, Fire, Earth, Metal, Water) generative, destructive, overacting, and counteracting relational cycles, alongside Tai Chi's Five Steps (*wǔ bù*: stepping forward, never retreating blindly, watching right, bewaring left, and central equilibrium *zhōngdìng*).  
* **What survived:** The structural design pattern of a **small, closed five-operator dynamic grammar** where every term is a live vector or phase transition defined by how it interacts with the others, rather than a static bucket.  
* **What was set aside:** Traditional cosmological correspondences (planets, organs, 60-year Nayin divination cycles).

## **F. Syntactical Narrative Demarcation (`thinking.txt`)**

* **Artifact:** The five-word compression *"subjective self-conscious syntactical narrative."*  
* **Role in the stack:** Serves as a clean razor to mark where high-level human storytelling begins—preventing Layer 4 language effects from being smuggled down into Layer 0–2 basal consciousness.

# **5\. Prior Art & Where the Gap Lives**

Several established research traditions cover adjacent slices of this territory. Naming them clearly separates settled ground from what this framework is actually trying to bridge:

* **Leonard Talmy — *Force Dynamics in Language and Cognition* (*Cognitive Science*, 1988):** Decomposed causation, modal reasoning, and everyday semantics into force interactions between an Agonist and Antagonist: exertion/pushing, resisting, blocking, and letting (removal of blockage).  
* **Mark Johnson — *The Body in the Mind* (1987):** Argued that abstract reasoning and classical logical laws grow out of embodied "image schemas," explicitly identifying Force schemas (compulsion, attraction, blockage, counterforce, removal of restraint/enablement).  
* **Phillip Wolff — Dynamics Model of Causation (*JEP: General*, 2007):** Formalized force dynamics with vector composition, demonstrating experimentally that human causal judgments (*cause*, *enable*, *prevent*) track how interacting force vectors align, oppose, or overcome one another.  
* **Soft-Matter Mechanical Logic & Mechanosensitive Gating — Preston, Whitesides et al., *"Digital logic for soft devices"* (*PNAS*, 2019); Ion-Channel Biophysics (Piezo1/2, MscL):** Demonstrated that purely soft, bistable elastomeric membranes using snap-through hysteresis act as mechanical Schmitt triggers capable of executing `NOT`, `AND`, `OR`, and set-reset latches via pressure differentials—mirroring tension-gated hysteretic pores in biological membranes.  
* **Basal Cognition & Autopoiesis (Maturana & Varela, Levin, Deacon, Damasio):** Grounds agency, homeostasis, expanding self-boundaries ("cognitive light cones," parallel to Layer 3's resource bubble), and proto-cognition in cellular membranes, thermodynamic constraints, and bioelectric/chemical signaling.  
* **Subcortical & Insect Origins of Primary Consciousness — Merker (*BBS*, 2007), Cabanac (*J. Theor. Biol.*, 1992), and Barron & Klein (*PNAS*, 2016):** Merker located the floor of primary consciousness in subcortical structures integrating an egocentric spatial map with homeostatic drives across a physical action bottleneck; Cabanac identified pleasure/displeasure (valence) as the physiological "common currency" for resolving competing drives; and Barron & Klein mapped this exact two-pillar architecture onto the insect **Central Complex** (*Drosophila* head-direction ring attractor + neuromodulatory valence).

**The Open Bridge (What This Document Targets):**  
Cognitive linguistics (Talmy, Johnson, Wolff) starts at the human, linguistic scale. Basal biology stays primarily at the cellular/physiological level. Formal logic treats its connectives as substrate-independent axioms. Almost no single working model stitches all three floors into **one continuous, runnable architecture**: grounding the five force operators in deformable membrane physics and hysteresis, mapping them explicitly onto formal logical connectives, coupling them to a valenced egocentric spatial scene with a resource bubble, and verifying the behavior inside deterministic simulations.

# **6\. Open Questions & Next Stress Tests**

1. **Continuous ODE Gate & Composition Rigor:** When modeled solely with smooth continuous mechanics—quartic double-well membrane elasticity ($\dot{x} = x - x^3 + F$) coupled to continuous Poiseuille pore conductance without a single `if/else` rule—which operators (`INHIBIT`, gated `AND`, check-valve `OR`, tethered-drag `AND`, active-turgor `XNOR`, and bistable `SR-Latch`) emerge cleanly, and do chained stages preserve digital noise margins?  
2. **Signed Force Polarity vs. Dragging Coupling:** Across a single membrane, pulling (suction) is mechanically isomorphic to pushing from the opposite face ($\Delta P = P_{\text{ext}} - P_{\text{int}}$), whereas **dragging** represents frictional/elastic tethering across two degrees of freedom. Does evolutionary optimization naturally separate signed push/pull (driving polarity) from dragging (load-coupled conjunction)?  
3. **Minimal Runnable Protocell Testbed (Continuous Physics First):** Rather than a discrete Von Neumann cellular automaton—which risks smuggling symbolic `if/else` rules into grid updates—what is the simplest 2D continuous mass-spring / double-well ring protocell (~12–16 perimeter sectors enclosing an internal pressure/energy pool in diffusive nutrient/toxin fields) that demonstrates hysteretic noise filtering and **Layer 3 resource-bubble** sweeping?  
4. **The Layer 1 \-\> Layer 2 Seam ("Local Tug-of-War Breakdown"):** Can we demonstrate the exact evolutionary phase transition where decentralized Layer 1 skin reflexes fail and select for a Layer 2 Central-Complex architecture across three benchmark traps:  
   * *Trap A (Symmetric Multi-Target Deadlock):* Two equal food sources flanking a central hazard, where local vector averaging drives a reactive membrane into the hazard while a winner-take-all action bottleneck commits cleanly left or right.  
   * *Trap B (Sensory Occlusion):* Targets disappearing behind obstacles during body rotation, requiring an egocentric head-direction ring attractor rather than local skin hysteresis.  
   * *Trap C (Cross-Modal Common Currency):* Crossing a mild toxin gradient for food *only* when internal energy falls below a critical starvation threshold.  
5. **Falsifiability Criteria:**  
   * *Basis-set falsification:* Confirming that physical boundaries natively compute via `{INHIBIT, THRESHOLD-SUM, HYSTERESIS}` while textbook `IMPLIES` / passive `IFF` break or require multi-valve scaffolding (showing classical 5-connective symmetry is a linguistic overlay).  
   * *Hysteresis ablation:* If smooth linear viscoelastic membranes match or outperform bistable hysteretic membranes of equal parameter count under noisy survival benchmarks, Layer 0 bistability is not load-bearing.  
   * *Connectomic falsification:* In *Drosophila* adult connectome data (FlyWire), if Central Complex spatial vectors route directly to independent motor pools with purely local neuromodulatory gating rather than passing through a shared valuation/action-selection bottleneck, Layer 2's unified-scene claim fails.

# **7\. Empirical Audit: Continuous Double-Well ODE Verification (`bistable_membrane_ode.py`)**

To verify Question 1 without smuggling discrete `if/else` rules into the physics, `bistable_membrane_ode.py` integrates smooth 4th-order Runge-Kutta (RK4) dynamics over quartic double-well membrane elasticity ($\dot{x} = x - x^3 + F_{\text{net}}$, theoretical snap-through threshold $|F_{\text{crit}}| = \frac{2}{3\sqrt{3}} \approx 0.3849$), smooth Boltzmann pore conductance ($g(x) = (1 + e^{-\beta x})^{-1}$), and RC fluidic chamber conservation ($C\dot{P}_{\text{out}} = \sum g_i(P_{\text{in},i} - P_{\text{out}}) - g_{\text{leak}}P_{\text{out}}$):

* **What Broke (Confirmed Negative Controls):**
  1. *Static `Pushing <-> IF...THEN (!p || q)`* failed 3/4 truth-table rows (`0.000` output at $p=0$, refuting vacuous truth).
  2. *Passive `Resisting` (zero active counterforce) vs. `IFF`* failed 2/4 rows (`0.018` integrity under load at $(1,1)$).
  3. *Unrectified Passive Y-Pipe vs. `OR`* failed single-input rows (`0.488` due to reverse backflow out the inactive channel).
  4. *Inline Differential Bistable Valve (`p - P_out`) vs. `OR`* self-throttled at `0.147` due to **cracking-pressure head loss**—exposing a genuine physical constraint: multi-stage fluidic/membrane logic requires **baseline-referenced pilot actuation** (as in Preston & Whitesides 2019 and voltage/ligand-gated ion channels) rather than heavy inline pressure-drop valves to preserve digital signal gain.
* **What Emerged Cleanly (4/4 Truth-Table Rows, Rail-to-Rail `>0.95` High / `<0.06` Low):**
  * **Layer 0 Hysteresis & Noise Filtering:** Dual equilibria at $F = 0$ ($x = -1.000$ vs. $+1.000$) while rejecting continuous oscillatory noise ($\pm 0.32\sin 3t < F_{\text{crit}}$).
  * **Combinational Basis:** `Blocking -> INHIBIT` ($s \land \neg p$), `Gated Letting -> AND` ($s \land g$), `Pilot-Rectified Merging -> OR` ($p \lor q$), `Dragging` via spring-tethered double-well domains $K_c(x_2 - x_1) \to \text{AND}$ ($p \land q$, `0.000` single-drive vs. `1.000` co-drive), and `Active Turgor Resisting -> IFF / XNOR` ($p \leftrightarrow q$).
  * **Multi-Stage Universal Composition & Sequential Latch:** Chaining `OR` chamber pressure directly into a `Blocking` pinch-valve produced a rail-to-rail universal **`NOR`** gate (`0.952` vs. `0.017`), and an unbiased bistable shield pore executed a sequential **"smoke-detector" SR-latch**—snapping shut on a transient toxin pulse (`flux: 0.952 -> 0.007`), staying locked after the toxin vanished (`0.007`), and reopening only upon an internal homeostatic `RESET` counter-push (`0.952`).

# **8\. Empirical Audit II: Layer 1 vs. Layer 2 Biophysics Arena (`layer1_vs_layer2_arena.py`)**

To stress-test Open Questions 4 & 5—and then close the architectural bugs exposed by the initial 3-agent run (**Experiment 2B**)—`layer1_vs_layer2_arena.py` runs four 16-sector circular organisms ($R = 0.45$, identical mass, viscous drag, rotational inertia, max thrust saturation, basal metabolism, and pore-gated nutrient/toxin flux) across 5 arena conditions $\times$ 20 deterministic noisy seeds (400 pure-RK4 trajectories). **Anti-cheat invariant:** Zero `if/else`, `min/max`, or discrete branching exists inside any agent controller, and each agent uses **one fixed parameter vector** across all arenas without per-arena retuning:

* **Agent A (`LinearMembrane` — Q5 Ablation Control):** Matched-midpoint linear viscoelastic pore springs and linear chemo-receptors; local perimeter tug-of-war thrust.
* **Agent B (`HystereticMembrane` — Layer 1):** Quartic double-well bistable pore shields ($\dot{m}_i = m_i - m_i^3 + \dots$) and bistable perimeter traction domains ($\dot{c}_i = c_i - c_i^3 + \dots$); local perimeter tug-of-war thrust.
* **Agent C (`CentralComplex` — Unstacked Layer 2):** Same physical body and Layer-1 bistable pore shields as Agent B, steered directly (`drive = 2.6 * r_i`) by a 16-node narrow Mexican-hat Ellipsoid Body ring attractor ($\sigma_w = 0.45\text{ rad}$) with $-\omega$ angular-velocity advection and starvation-modulated valence input $I_i = w_{\text{food}}(E) S^{\text{food}}_i - w_{\text{tox}} S^{\text{tox}}_i$.
* **Agent D (`StackedCX` — Experiment 2B Complete L0+L1+L2 Stack):** Adds the three descending/parallel couplings predicted by Agent C's failure modes: (1) a smooth **Fan-Shaped Body / PFL scalar vigor gate** decoupling heading direction (*where*) from approach vigor (*whether/how hard*); (2) a **parallel Layer-1 peripheral toxin recoil** gated down under acute starvation (analogous to *Drosophila* dNPF descending nociceptive suppression, Wu et al., *Neuron* 2003); and (3) an **active satiation `SET` current** (`> F_crit` once $E \ge 0.90$) to snap open bistable feeding pores shut once full.

## **A. Multi-Seed RK4 Benchmark Results (`N = 20` seeds per condition)**

| Arena Condition | Agent | Survival % | Food Reached % | Mean Toxin Dmg | Final Energy | Mean Time-to-Goal |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: |
| **Arena 0:** Noisy Foraging + Transient Wave *(Q5 Hysteresis Ablation)* | `A: LinearMembrane` | `0.0%` | `0.0%` | `1.002` | `0.339` | `--` |
| | `B: HystereticMembrane` | **`100.0%`** | `85.0%` | **`0.677`** | `0.782` | `10.22 s` |
| | `C: CentralComplex` | `95.0%` | `95.0%` | `0.877` | **`0.957`** | **`5.36 s`** |
| | `D: StackedCX (Vigor+L1)` | **`100.0%`** | **`100.0%`** | `0.826` | `0.883` | `7.75 s` |
| **Arena 1:** Symmetric $\pm 45^\circ$ Fork + $0^\circ$ Hazard *(Deadlock Trap)* | `A: LinearMembrane` | `100.0%` | `90.0%` | `0.003` | `0.851` | `13.10 s` |
| | `B: HystereticMembrane` | `100.0%` | `0.0%` | `0.003` | `0.225` | `--` |
| | `C: CentralComplex` | **`100.0%`** | **`100.0%`** | `0.006` | **`0.948`** | **`8.68 s`** |
| | `D: StackedCX (Vigor+L1)` | **`100.0%`** | **`100.0%`** | `0.005` | `0.753` | `11.50 s` |
| **Arena 2:** $8\text{ s}$ Sensory Blackout + $130^\circ$ Swirl *(Persistence Trap)* | `A: LinearMembrane` | `100.0%` | `100.0%` | `0.000` | **`0.979`** | `11.37 s` |
| | `B: HystereticMembrane` | `100.0%` | `0.0%` | `0.000` | `0.162` | `--` |
| | `C: CentralComplex` | **`100.0%`** | **`100.0%`** | `0.000` | `0.956` | **`4.84 s`** |
| | `D: StackedCX (Vigor+L1)` | **`100.0%`** | **`100.0%`** | `0.000` | `0.959` | `4.89 s` |
| **Arena 3A:** Mild Toxin Band — Well-Fed ($E_0 = 0.85$, *Avoid/Conserve*) | `A: LinearMembrane` | **`100.0%`** | `0.0%` | `0.479` | `0.346` | `--` |
| | `B: HystereticMembrane` | `90.0%` | `0.0%` | `0.611` | `0.313` | `--` |
| | `C: CentralComplex` | **`100.0%`** | `100.0%` | `0.714` | **`0.957`** | `5.75 s` |
| | `D: StackedCX (Vigor+L1)` | **`100.0%`** | **`0.0%`** | **`0.099`** | `0.480` | `--` |
| **Arena 3B:** Mild Toxin Band — Starving ($E_0 = 0.20$, *Must Cross*) | `A: LinearMembrane` | `0.0%` | `0.0%` | `0.182` | `0.000` | `--` |
| | `B: HystereticMembrane` | `0.0%` | `0.0%` | `0.231` | `0.000` | `--` |
| | `C: CentralComplex` | **`100.0%`** | **`100.0%`** | `0.379` | **`0.962`** | **`4.29 s`** |
| | `D: StackedCX (Vigor+L1)` | **`100.0%`** | **`100.0%`** | **`0.373`** | `0.957` | **`4.29 s`** |

## **B. Confirmed Predictions & The Causal Evolutionary Bridge**

1. **Q5 Hysteresis Ablation Passed (`0.0% -> 100.0%` Survival in Arena 0):** `LinearMembrane` died on 20/20 seeds (`Mean Dmg = 1.002`) because single-valued linear pores immediately reopened inside the post-wave `0.43` toxic wake. Double-well hysteresis in `HystereticMembrane` and `StackedCX` rejected sub-critical ripples, snapped shut on the wave crest, and stayed sealed across the wake (`100.0%` survival).
2. **The Decentralized Hysteresis Trap (Causal Bridge From Layer 1 to Layer 2, Arenas 1 & 2):** Uncoordinated Layer-1 bistability (`HystereticMembrane`, **`0.0%` food** in Arenas 1 & 2) actually performed *worse* than memoryless `LinearMembrane` (`90.0%` slow saddle slip in Arena 1; `100.0%` post-blackout recovery in Arena 2). In Arena 1, decentralized bistability allowed *both* $\pm 45^\circ$ sectors to latch into `+1` saturation simultaneously, destroying fine gradient tie-breaking; in Arena 2, latched front skin sectors rotated $130^\circ$ *with the body* and propelled the organism full-speed away from the occluded target for 8 seconds. Thus, **Layer-1 hysteresis is simultaneously mandatory for toxin survival and catastrophic for rotational/multi-target navigation**—creating the exact selective pressure that forces Layer 2's winner-take-all ring attractor (`100.0%` food in Arena 1; **`4.84–4.89 s` mid-blackout arrival** in Arena 2 via $-\omega$ ring advection).
3. **Starvation Common-Currency Rescue + Cross-Layer Synergy (Arena 3B):** Under acute starvation ($E_0 = 0.20$), both Layer-1 agents stalled at the mild toxin band and starved (`0.0%` survival), whereas `CentralComplex` and `StackedCX` elevated $w_{\text{food}}(E)$, sprinted across in **`4.29 s`** while their **Layer-1 bistable pores snapped shut during transit** (`Mean Dmg = 0.373–0.379 < 1.0`), and survived `100.0%`.

## **C. Architectural Counter-Examples Resolved by Experiment 2B (`StackedCX`)**

Comparing unstacked `CentralComplex` (Agent C) against `StackedCX` (Agent D) validated three concrete neurobiological constraints:

1. **Why Layer 2 Stacks Over Layer 1 Rather Than Replacing It (Arena 0):** Unstacked `CentralComplex` arrived almost twice as fast as `HystereticMembrane` (`5.36 s` vs. `10.22 s`), *but* recurrent heading inertia suppressed sideways recoil from the lateral toxin wave (`95.0%` survival, `0.877` dmg vs. Layer 1's `100.0%`, `0.677` dmg) and kept feeding pores forced open in background ripples for 10 seconds *after* reaching satiation. Wiring parallel Layer-1 peripheral recoil alongside an active homeostatic satiation `SET` latch (`sat_close > F_crit` once $E \ge 0.90$—necessary because simply removing hunger leaves a double-well SR-latch stranded in its open `-1` basin!) lifted `StackedCX` to **`100.0%` survival and `100.0%` food capture** in Arena 0.
2. **Closing the Hesitation-Damage Paradox via EB/FB Separation (Arena 3A vs. 3B):** Wiring thrust straight to the Ellipsoid Body compass bump (`CentralComplex`) coupled *where* to constant forward thrust, pushing well-fed Agent C sluggishly across the toxin band (`5.75 s`) and inflicting **1.88x more toxin damage when well-fed (`0.714`) than when starving (`0.379`)**. Separating the compass bump from a Fan-Shaped Body vigor gate + peripheral recoil in `StackedCX` eliminated unnecessary well-fed crossings (**`0.0%` crossing**) and cut Arena 3A toxin damage by **7.2x (`0.714 -> 0.099`)**, backing the well-fed agent cleanly out of the sub-threshold toxin fringe where Layer-1 agents soaked (`0.479–0.611` dmg).
3. **dNPF-Like Descending Starvation Suppression of Peripheral Recoil:** Testing Experiment 2B exposed a tight dynamical constraint: a strong fixed peripheral withdrawal reflex protects well-fed organisms in Arena 3A (`0.099` dmg) *but* overpowers top-down approach thrust in Arena 3B unless acute hunger gates down peripheral aversion (`w_recoil(E) = 3.80 * (1 - 0.75 * starve_mod)`), independently recovering *Drosophila*'s dNPF hunger-mediated suppression of noxious aversion (Wu et al., *Neuron* 2003).

## **D. Zero-Edit Out-of-Distribution Holdout Audit (`experiment2b_holdout_check.py`)**

To guard against overfitting to Arenas 0–3, `experiment2b_holdout_check.py` imports the locked controllers A–D directly from `layer1_vs_layer2_arena.py` **with zero parameter or code edits** and evaluates them across three unseen holdout arenas (`N = 20` seeds each):

| Unseen Holdout Arena | Agent | Survival % | Food Reached % | Mean Toxin Dmg | Final Energy | Time-to-Goal | Holdout Diagnostic |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: | :---- |
| **H1:** Asymmetric Corridor *(Unequal Foods + Angled 4-Core Ridge + 3s Blackout)* | `A: LinearMembrane` | `100.0%` | `0.0%` | `0.002` | `0.179` | `--` | `Rich=0/20, Lean=0/20` |
| | `B: HystereticMembrane` | `100.0%` | `0.0%` | `0.002` | `0.168` | `--` | `Rich=0/20, Lean=0/20` |
| | `C: CentralComplex` | `100.0%` | `5.0%` | `0.003` | `0.260` | `15.96 s` | `Rich=1/20, Lean=0/20` |
| | `D: StackedCX (Vigor+L1)` | **`100.0%`** | `0.0%` | **`0.002`** | `0.159` | `--` | `Rich=0/20, Lean=0/20` *(Box-canyon trap)* |
| **H2:** Drifting Target + Continuous Rotational Shear & Cross-Flow | `A: LinearMembrane` | **`100.0%`** | **`100.0%`** | `0.000` | **`0.983`** | **`4.50 s`** | Moving target pursuit |
| | `B: HystereticMembrane` | **`100.0%`** | **`100.0%`** | `0.000` | `0.957` | `4.61 s` | Moving target pursuit |
| | `C: CentralComplex` | **`100.0%`** | **`100.0%`** | `0.000` | `0.930` | `4.82 s` | Moving target pursuit |
| | `D: StackedCX (Vigor+L1)` | **`100.0%`** | **`100.0%`** | `0.000` | `0.876` | `5.17 s` | Moving target pursuit |
| **H3:** Mid-Range Energy Ambiguity ($E_0 = 0.50$ at Mild Toxin Barrier) | `A: LinearMembrane` | `0.0%` | `0.0%` | `0.476` | `0.000` | `--` | `Mean Vx flips = 16.95` *(Chatter death)* |
| | `B: HystereticMembrane` | `15.0%` | `0.0%` | `0.563` | `0.002` | `--` | `Mean Vx flips = 16.20` *(Chatter death)* |
| | `C: CentralComplex` | **`100.0%`** | **`100.0%`** | **`0.380`** | **`0.971`** | **`4.32 s`** | `Mean Vx flips = 0.00` |
| | `D: StackedCX (Vigor+L1)` | **`100.0%`** | **`100.0%`** | `0.683` | `0.944` | `7.54 s` | `Mean Vx flips = 4.00` *(Wait-then-cross)* |

* **Honest Failure Boundary Uncovered in H1 (The Non-Convex Box-Canyon Limit of Layer 2):** All four agents survived `100%` with negligible damage (`0.002`), *but* failed to reach the goal within `16 s` (`0%–5%` capture). Because the upper target had higher amplitude (`1.35` vs. `0.72`), the winner-take-all compass locked onto the richer corridor and ran into the oblique 4-core toxin ridge, whose normal vector pushed downward/backward while the target pulled upward/forward. **Theoretical boundary:** A memoryless-in-space egocentric heading ring (Layer 2 Central Complex) resolves *action-selection forks, sensory blackouts, and valence trade-offs*, **not** non-convex spatial detours/mazes—which require allocentric spatial mapping or route subgoaling (hippocampus / mushroom-body visual navigation).
* **Feed-Forward Tracking Speed vs. Ring Slewing Lag in H2:** When a moving target remains *continuously visible* (no blackout), all four agents hit `100%` capture under continuous rotational shear, and zero-inertia `LinearMembrane` arrived `0.67 s` faster than `StackedCX` (`4.50 s` vs. `5.17 s`) because recurrent ring attractors carry finite bump-slewing lag.
* **Dynamic Hunger Transition in H3 ($E_0 = 0.50$):** While Layer-1 agents chattered to death on the barrier fringe (`16.2–17.0` velocity reversals, `0%–15%` survival), `StackedCX` waited briefly (`4.00` reversals = two gentle standoff hover cycles while basal burn lowered $E(t)$ from `0.50` across the `0.38` starvation inflection) and then crossed decisively to `100.0%` survival (`End E = 0.944`), paying moderate transition-hover damage (`0.683`) that suggests adding Schmitt-trigger hysteresis to the Layer-2 motivation gate itself.

# **9\. Empirical Audit III: Layer 3 Territory & Economic Defendability (`layer3_resource_bubble.py`)**

To test **Layer 3 (Territory & The Resource Bubble)**, `layer3_resource_bubble.py` compares locked skin-only `L2: StackedCX` ($R_{\text{body}} = 0.45$) against `L3: TerritorialBubble`, which stacks two 16-sector double-well perimeter rings at $R_{\text{bubble}} = 1.65$ (`Dragging`/`Cupping` mobile nutrients inward + `Pushing`/`Blocking` rival scavengers and drifting toxin boluses outward, coupled to interior station-keeping and strict **Newton's 3rd Law** reaction forces on the agent body) while paying realistic continuous metabolic maintenance (`C_BUB_MAINT = 0.0115/s`), active perimeter work, and `+26%` hydrodynamic skirt drag across three ecological regimes (`N = 20` seeds each, one locked parameter set, zero `if/else`):

| Ecological Regime | Agent | Survival % | Gross Harvested | Mean Toxin Dmg | Net Final Energy | Ecological Outcome |
| :---- | :---- | ----: | ----: | ----: | ----: | :---- |
| **Regime 3A:** Fast Shear Plume *(`vy = -1.38` > bare swim speed)* | `L2: StackedCX (SkinOnly)` | `100.0%` | `0.497` | `0.000` | `0.514` | Plumes slip past bare skin |
| | `L3: TerritorialBubble` | **`100.0%`** | **`1.118`** | `0.000` | **`0.914`** | **`+125%` harvest, `+77.8%` net E** |
| **Regime 3B:** Contested Upwelling Patch *(2 Rivals + 3 Toxin Boluses)* | `L2: StackedCX (SkinOnly)` | `100.0%` | `0.470` | `0.004` | `0.494` | Single pass; rivals take spring |
| | `L3: TerritorialBubble` | **`100.0%`** | **`0.777`** | `0.010` | **`0.494`** | **`+65.3%` harvest; 2-rival break-even** |
| **Regime 3C:** Abundant & Ephemeral Droplets *(Scattered, No Rivals)* | `L2: StackedCX (SkinOnly)` | **`100.0%`** | `0.438` | `0.000` | **`0.577`** | **Lean nomad wins (`+20.2%` net E)** |
| | `L3: TerritorialBubble` | `100.0%` | **`0.526`** | `0.000` | `0.480` | Maintenance + skirt drag tax loses |

## **Key Findings: Territory as an Economically Conditional Phase Transition**

1. **Shear-Plume Entrainment Validates Extended `Dragging` (Regime 3A):** When nutrient plumes drift faster (`-1.38 u/s`) than bare locomotion speed (`1.18 u/s`), skin-only Layer 2 gets only brief grazing contact (`0.497` harvested). Projecting viscous `Dragging` and inward `Cupping` out to $R_{\text{bubble}} = 1.65$ brakes and entrains passing pockets over the feeding pores, more than doubling gross intake (`1.118`) and boosting net final energy by **`+77.8%` (`0.914` vs. `0.514`)** after all maintenance costs.
2. **Jerram Brown (1964) Economic Defendability & Multi-Intruder Swamping (Regimes 3B & 3C):**
   * In **Regime 3B**, holding the spring against *two simultaneous scavengers plus three toxin boluses* monopolized **`+65.3%` more gross resource (`0.777` vs. `0.470`)**, with the `+0.307` harvest gain landing directly on the **two-intruder metabolic break-even threshold** (`Net End E = 0.494` vs. `0.494`, reproducing competitor-swamping thresholds in territorial sunbirds and shorebirds, Gill & Wolf 1975).
   * In **Regime 3C** (scattered short-lived droplets with zero rivals), `TerritorialBubble`'s continuous apparatus maintenance and hydrodynamic skirt drag caused it to **underperform lean Layer 2 by `-16.8%` net energy (`0.480` vs. `0.577`)**—confirming Layer 3 is an ecologically conditional strategy rather than a universal upgrade.
3. **Four Physical Constraints Exposed While Building Layer 3:**
   * *Newton's-3rd-Law Biomechanical Bound (`f_push < F_MAX`):* Setting perimeter repulsion higher than the organism's own max engine thrust (`5.4 > 2.6`) launched the *defender* backward off its own patch upon intruder contact.
   * *Prior-Residence ("Bourgeois") Asymmetry (Maynard Smith 1982):* When a rival started closer to the patch (`2.83 < 3.00`) and arrived first, the late-arriving `TerritorialBubble` agent's own outer defensive shell blocked *itself* from entering the occupied core.
   * *Descending Station-Keeping Coupling:* Wrapping a passive force bubble around an unmodified ballistic Layer-2 compass failed because the heading bump cruised straight out of its own territory; Layer 3 must dampen ballistic cruise (`1 - 0.82 * mean_cup`) while a captured resource occupies the bubble.
   * *Avoiding 16-Sector Co-Saturation:* Giving perimeter cupping latches an isotropic baseline (`0.38`) latched all 16 sectors to `+1` simultaneously (`sum(a_cup * n_i) = 0`), killing centering stiffness until non-aligned sectors were made self-returning (`-0.50 < -F_crit`).

## **B. Zero-Edit 2D Economic Defendability Phase Sweep (`experiment3_phase_sweep.py`)**

Importing locked `SkinOnlyStackedCX` and `TerritorialBubbleAgent` directly from `layer3_resource_bubble.py` with **zero edits** (`N = 10` seeds per cell) replaces single-point benchmarks with continuous phase maps of $\Delta E = E_{\text{net}}(\text{L3}) - E_{\text{net}}(\text{L2})$:

### **Grid 1: Contested Patch Phase Matrix ($\Delta E$, with Gross Harvest Delta $\Delta H$)**

| Rival Count \ Spring Richness | `amp = 0.8` *(Scarce)* | `amp = 1.4` *(Defendable)* | `amp = 2.1` *(Rich)* | `amp = 3.0` *(Super-Rich)* |
| :---- | ----: | ----: | ----: | ----: |
| **0 Rivals** *(3 Toxin Boluses)* | `-0.085` *(L2+, $\Delta H +0.03$)* | **`+0.374`** *(L3+, $\Delta H +0.67$)* | `-0.096` *(L2+, $\Delta H +0.21$)* | **`+0.176`** *(L3+, $\Delta H +0.46$)* |
| **1 Rival** *(3 Toxin Boluses)* | `-0.094` *(L2+, $\Delta H +0.03$)* | **`+0.373`** *(L3+, $\Delta H +0.67$)* | **`+0.018`** *(L3+, $\Delta H +0.32$)* | **`+0.183`** *(L3+, $\Delta H +0.48$)* |
| **2 Rivals** *(3 Toxin Boluses)* | `-0.095` *(L2+, $\Delta H +0.03$)* | **`+0.370`** *(L3+, $\Delta H +0.67$)* | `-0.053` *(L2+, $\Delta H +0.26$)* | `-0.098` *(L2+, $\Delta H +0.20$)* |
| **3 Rivals** *(3 Toxin Boluses)* | `-0.092` *(L2+, $\Delta H +0.03$)* | **`+0.361`** *(L3+, $\Delta H +0.66$)* | `-0.044` *(L2+, $\Delta H +0.26$)* | `-0.034` *(L2+, $\Delta H +0.25$)* |

* **Emergent Bounded Territoriality Window (Carpenter & MacMillen, *Science* 1976):** Without retuning a single weight, pure RK4 dynamics recover ecological territoriality's classic lower and upper bounds:
  1. *Scarcity Floor (`amp = 0.8`):* Across all rival counts (`0–3`), spring yield cannot repay `R_bubble` structural maintenance (`Delta E = -0.085` to `-0.095`).
  2. *Defendable Window (`amp = 1.4`, and `amp = 2.1–3.0` at `<= 1` rival):* Station-keeping and rival exclusion generate large net energy surpluses (peaking at **`+0.374`** at `amp = 1.4` and **`+0.183`** at `1 rival, amp = 3.0`).
  3. *Competitor-Swamping Ceiling (`amp = 2.1–3.0` at `2–3` rivals):* High patch richness attracts steeper rival chemotactic momentum; fighting `2–3` simultaneous invaders drains active perimeter work and pushes the resident off-center while a lean `L2` floater grabs a rich single-pass meal tax-free—flipping $\Delta E$ back negative (`-0.034` to `-0.098`).
  4. *Why `0 Rivals, amp = 2.1` Dipped Negative (`-0.096`) Between `1.4` (`+0.374`) and `3.0` (`+0.176`):* Time-slice inspection showed that `amp = 2.1`'s rich initial bolus pushes `L3` into temporary satiation (`E ≈ 0.83+` at `t = 3 s`) right as the three drifting toxin boluses impact—briefly relaxing `val_bub` enough for bolus recoil to knock free-floating `L3` outside `R_bubble` where `amp = 2.1` is too dim to overcome the compass ring's $180^\circ$ turnaround inhibition. At `amp = 1.4`, `L3` stays below satiation (`E = 0.74`) so full cupping stiffness holds the spring for all `16 s`, whereas `amp = 3.0` is bright enough to flip the compass $180^\circ$ and re-capture the patch at `t ≈ 6.5 s`.

### **Curve 2: Shear Plume Entrainment Curve (Straddling Bare Swim Speed $v_{\max} = 1.18\text{ u/s}$)**

| Plume Drift Speed `\|vy\|` | `L2` Gross Harvest | `L3` Gross Harvest | `L2` Net Final E | `L3` Net Final E | $\Delta E$ (`L3 - L2`) | Hydrodynamic Regime |
| ----: | ----: | ----: | ----: | ----: | ----: | :---- |
| `0.20 u/s` | `0.892` | `1.138` | `0.909` | `0.941` | **`+0.033`** | Near-parity at quasi-static drift |
| `0.50 u/s` | `0.687` | `1.129` | `0.704` | `0.931` | **`+0.227`** | Slip onset on bare skin |
| `0.80 u/s` | `0.606` | `1.125` | `0.624` | `0.925` | **`+0.301`** | Sub-swim shear advantage |
| `1.10 u/s` | `0.558` | `1.120` | `0.575` | `0.915` | **`+0.340`** | Approaching bare $v_{\max} = 1.18$ |
| `1.40 u/s` | `0.489` | `1.124` | `0.505` | `0.919` | **`+0.413`** | Super-swim shear (`\|vy\| > v_max`) |
| `1.70 u/s` | `0.432` | `1.105` | `0.449` | `0.903` | **`+0.454`** | High-shear viscous clamping |
| `2.00 u/s` | `0.420` | `1.102` | `0.436` | `0.898` | **`+0.462`** | **`+106%` net E (`L3` harvest drops `<3.2%` over `10x` flow!)** |

## **C. Symmetric Multi-Agent Territoriality & Leapfrog Partitioning (`experiment3b_two_bubble_contest.py`)**

To test whether multi-agent spatial partitioning emerges **without hardcoded "owner" vs. "intruder" flags**, `experiment3b_two_bubble_contest.py` places two identical locked agents into a two-spring arena—Patch A at `(2.8, 0.0)` and Patch B at `(5.8, 0.0)` on the $y = 0$ symmetry axis—under **exact 1:1 Newton's 3rd Law pair forces** ($\mathbf{F}_{1\to 2} + \mathbf{F}_{2\to 1} \equiv \mathbf{0}$), sweeping Agent 1's head-start $\Delta d \in \{0.0, 0.5, 1.5, 3.0\}$ (`N = 20` seeds each):

| Agent Pair & Head-Start $\Delta d$ | Partition % *(1 Patch Each)* | `A1->A, A2->B` % | Dogpile % | Deadlock % | Mean `E1` | Mean `E2` | Combined `E1+E2` | Combined Gross Harvest |
| :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| **`L3 vs. L3`** ($\Delta d = 0.0$, *Exact Symmetry*) | **`100.0%`** | `45.0%` *(55% rev)* | `0.0%` | `0.0%` | `0.936` | `0.930` | `1.866` | **`2.418`** |
| **`L3 vs. L3`** ($\Delta d = 0.5$) | **`100.0%`** | `0.0%` *(100% leapfrog)* | `0.0%` | `0.0%` | `0.955` | `0.939` | `1.894` | **`2.445`** |
| **`L3 vs. L3`** ($\Delta d = 1.5$) | **`100.0%`** | `0.0%` *(100% leapfrog)* | `0.0%` | `0.0%` | `0.940` | `0.956` | `1.895` | **`2.438`** |
| **`L3 vs. L3`** ($\Delta d = 3.0$) | **`100.0%`** | `0.0%` *(100% leapfrog)* | `0.0%` | `0.0%` | `0.939` | `0.955` | `1.894` | **`2.429`** |
| **`L2 vs. L2`** ($\Delta d = 0.0$, *Lean Control*) | `0.0%` | `0.0%` | `0.0%` | `0.0%` | `0.952` | `0.941` | `1.894` | `1.906` |
| **`L2 vs. L2`** ($\Delta d = 0.5$) | `0.0%` | `0.0%` | `0.0%` | `0.0%` | `0.963` | `0.877` | `1.840` | `1.851` |
| **`L2 vs. L2`** ($\Delta d = 1.5$) | `10.0%` | `0.0%` | `0.0%` | `0.0%` | `0.969` | `0.869` | `1.838` | `1.850` |
| **`L2 vs. L2`** ($\Delta d = 3.0$) | `80.0%` | `0.0%` | `0.0%` | `0.0%` | `0.964` | `0.960` | `1.924` | `1.936` |

* **`100.0%` Spontaneous Resource Partitioning & `+28%` Collective Harvest:** Across all 80 trials (`20/20` at every $\Delta d$), two identical `TerritorialBubble` agents spontaneously divided Patch A and Patch B (`0.0%` dogpiling, `0.0%` permanent deadlock), boosting total ecosystem harvest by **`+28%` (`2.42–2.45` vs. `1.85–1.94`)** over nomadic `L2` pairs that cruised past the springs after single passes (`0%–10%` residency at $\Delta d \le 1.5$). At exact $\mathbb{Z}_2$ symmetry ($\Delta d = 0.0$), sensor phase noise broke the collision cleanly (`45%` `A1->A, A2->B` vs. `55%` `A1->B, A2->A`).
* **Honest Physical Surprise — Free-Floating "Leapfrog Succession" vs. Substrate-Anchored Prior Residence:** At $\Delta d \in \{0.5, 1.5, 3.0\}$, partitioning hit `100.0%`, *but* in the **inverted assignment (`100%` `A1->B, A2->A`)**! Because both agents float freely in viscous fluid under strict 1:1 momentum conservation ($\mathbf{F}_{1\to 2} = -\mathbf{F}_{2\to 1}$) with zero substrate grip asymmetry, early-arriving Agent 1 grazes down Patch A's initial standing bolus (`1.85 -> ~0.7`) right before latecomer Agent 2 impacts Agent 1's `-x` perimeter from behind—transferring `+x` billiard-ball momentum that nudges partially satiated Agent 1 downstream into virgin, full-amplitude Patch B `(5.8, 0.0)` while braking Agent 2 onto Patch A `(2.8, 0.0)`. **Physical prediction:** Free-floating repulsive bubbles produce *leapfrog downstream succession*; static Maynard Smith *resident-keeps-site* prior residence specifically requires **bistable substrate anchoring** (burrow/holdfast friction $\gamma_{\text{resident}} \gg \gamma_{\text{intruder}}$, i.e. Layer-0 `Resisting` coupled to a solid substrate) or non-collinear patch geometry.

## **D. Bistable Substrate Anchoring, True Prior Residence & Dual-Resident Deadlock (`experiment3c_substrate_anchor.py`)**

To test Section 9C's physical prediction directly, `experiment3c_substrate_anchor.py` adds a single symmetric double-well substrate-holdfast coordinate $g_{\text{sub}}$ to `TerritorialBubbleAgent` ($\tau_g \dot{g}_{\text{sub}} = g_{\text{sub}} - g_{\text{sub}}^3 - 0.46 + 1.55\bar{n}_{\text{bub}} + 1.80\bar{n}_{\text{bub}}\bar{h}_{\text{bub}}$, smoothly adding benthic ground drag $\Delta\gamma = 16.0\,\sigma(5.5 g_{\text{sub}})$ and holdfast work cost—pure Layer-0 `Resisting` against solid ground, with **zero owner/intruder flags** and **1:1 Newton's 3rd Law**):

### **1. Symmetric Two-Patch Contest (`L3+: AnchoredBubble` vs. Free-Floating `L3`, `N = 20` seeds)**

| Anchored Pair & Head-Start $\Delta d$ | Partition % | **`A1->A, A2->B` %** *(Resident Holds A)* | Leapfrog % *(`A1->B`)* | Dogpile / Standoff % | Deadlock % | `E1` | `E2` | `E1+E2` | Collective Harvest |
| :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: |
| **`L3+ vs. L3+`** ($\Delta d = 0.0$) | `0.0%` | `0.0%` | `0.0%` | `100.0%` | **`100.0%`** | `0.914` | `0.914` | `1.828` | `2.453` |
| **`L3+ vs. L3+`** ($\Delta d = 0.5$) | `0.0%` | `0.0%` | `0.0%` | `100.0%` | **`100.0%`** | `0.912` | `0.914` | `1.826` | `2.444` |
| **`L3+ vs. L3+`** ($\Delta d = 1.5$) | `0.0%` | `0.0%` | `0.0%` | `100.0%` | **`100.0%`** | `0.923` | `0.885` | `1.809` | `2.426` |
| **`L3+ vs. L3+`** ($\Delta d = 3.0$) | **`100.0%`** | **`100.0%`** | **`0.0%`** | **`0.0%`** | **`0.0%`** | **`0.954`** | **`0.955`** | **`1.909`** | **`2.498`** |

### **2. Single-Agent Ecological Cross-Check (Same Locked `AnchoredBubble` Parameters, `N = 20` seeds)**

| Ecological Regime | `L2: StackedCX` (Net E / Harv) | `L3: Free-Floating` (Net E / Harv) | `L3+: AnchoredBubble` (Net E / Harv) | Effect of Substrate Holdfast |
| :---- | ----: | ----: | ----: | :---- |
| **Regime 3A:** Fast Shear Plume | `0.514` / `0.497` | `0.914` / `1.118` | **`0.939` / `1.175`** | **Preserved & slightly boosted** (sessile filter-feeding) |
| **Regime 3B:** Contested Rich Patch | `0.494` / `0.470` | `0.494` / `0.777` | **`0.754` / `1.040`** | **Broke 2-rival tie wide open (`+52.6%` Net E over L2!)** |
| **Regime 3C:** Ephemeral Droplets | **`0.577`** / `0.438` | `0.480` / `0.526` | `0.480` / `0.526` | **Zero extra penalty** (`0.72` blooms stay below grip snap threshold) |

* **Davies (1978) Prior-Residence & Dual-Resident Escalation Recovered From Pure Mechanics:**
  1. *True Prior Residence Above the Settling Horizon ($\Delta d = 3.0$):* Once Agent 1 settles on Patch A and latches its holdfast ($\gamma_{\text{eff}}: 2.78 \to 18.78$) before Agent 2 reaches the perimeter, 1:1 collision recoil barely shifts anchored Agent 1 while unanchored Agent 2 (`g_sub ≈ -1` outside `R_bubble`) deflects smoothly around the curved shell onto Patch B—flipping `A1->A, A2->B` from **`0.0%` (free-floating leapfrog) to `100.0%` true resident site-holding (`0.0%` deadlock, `1.909` combined Net E)** without a single symbolic ownership bit.
  2. *Dual-Resident Hawk-Hawk Deadlock Inside the Settling Window ($\Delta d \le 1.5$):* When Agent 2 enters `R_bubble` before Agent 1 fully excludes it, *both* agents cross the `g_sub` snap-through threshold on opposite flanks of Patch A simultaneously (`100.0%` mutual-anchoring standoff, leaving Patch B empty and burning combat energy down to `1.809–1.828`)—mechanically reproducing Nick Davies' (1978) speckled-wood butterfly experiment where tricking two individuals into simultaneous "resident" status triggered prolonged escalated combat.
  3. *Ecological Payoff Without Shear Penalty:* Across single-agent regimes, the exact same holdfast parameters lifted Regime 3B from `0.494` break-even to **`0.754` (`+52.6%` over `L2`)** by absorbing two-rival + bolus recoil against the ground, boosted Regime 3A shear capture (`0.914 -> 0.939`) via transient benthic filter-anchoring, and stayed unlatched (`< F_crit`) on tiny `0.72` ephemeral droplets in Regime 3C (`0.480` vs. `L2`'s `0.577`).

# **10\. Empirical Audit IV: Breaking the Non-Convex Detour Ceiling (`experiment4_detour_and_spatial_memory.py`)**

Holdout H1 (Section 8D) exposed the upper ceiling of a memoryless-in-space egocentric heading ring (`StackedCX` scored `0%` at `16 s` against an angled non-convex toxin ridge). To test whether escaping non-convex dead-ends requires jumping straight to an allocentric 2D cognitive map—or whether **embodied double-well boundary mechanics** solves detours much more cheaply—`experiment4_detour_and_spatial_memory.py` compares three pure-RK4 controllers (`N = 20` seeds per arena, zero `if/else`, `min/max`, `A*`, or discrete waypoints, one locked parameter vector per agent across all six conditions):

* **Agent D (`StackedCX` — Locked Layer-2 Baseline):** Imported unmodified from `layer1_vs_layer2_arena.py`.
* **Agent E (`TangentLatchCX` — Layer 2.5 Embodied Frustration-Chirality Detour, *Zero Spatial Map*):** Adds **only 2 scalar ODEs** to `StackedCX`: a smooth line-of-sight frustration envelope $f_{\text{env}}$ (active when hungry, food is sensed, and toxin angularly overlaps the food bearing) and a single quartic double-well chirality latch $c \in \{-1, +1\}$ ($\tau_c \dot{c} = f_{\text{gate}}(c - c^3 + 0.85 F_{\text{asym}}) - 0.45(1 - f_{\text{gate}})c$) that rotates local sensed wall normals by $\pm 90^\circ$ ($S^{\text{tox}}_{i-4} - S^{\text{tox}}_{i+4}$) for persistent thigmotactic wall-contouring until line-of-sight angular overlap clears.
* **Agent F (`PlaceTraceCX` — Layer 2 + 63-Cell Allocentric Spatial Aversion Map):** Adds **66 continuous ODEs**—path-integrated internal coordinates $(\hat{x}, \hat{y}, \hat{\theta})$ plus a $9 \times 7 = 63$ separable Gaussian place-cell lattice whose weights $w_k(t)$ integrate local frustration hills ($\dot{w}_k = -w_k / 30 + 2.8\,\text{frust}\,\phi_k(\hat{x}, \hat{y})$) and push steering down the spatial memory difference $-\Delta M_i$ (continuous potential-well flooding / metadynamics).

## **A. Multi-Seed RK4 Detour & Regression Benchmark (`N = 20` seeds per arena)**

| Arena Condition | Agent | Survival % | Food Reached % | Mean Toxin Dmg | Final Energy | Mean Time-to-Goal |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: |
| **Arena 4A:** Holdout H1 Exact Replay *(Angled Ridge + 3s Blackout, $T=22\text{ s}$)* | `D: StackedCX (Locked L2)` | `100.0%` | `25.0%` | `0.002` | `0.508` | `19.94 s` |
| | **`E: TangentLatchCX (L2.5)`** | **`100.0%`** | **`100.0%`** | `0.002` | **`0.702`** | **`17.02 s`** |
| | `F: PlaceTraceCX (Map)` | `100.0%` | `10.0%` | `0.002` | `0.495` | `20.51 s` |
| **Arena 4B:** Deep Symmetric U-Canyon *(Requires $180^\circ$ Retreat, $T=24\text{ s}$)* | `D: StackedCX (Locked L2)` | `0.0%` | `0.0%` | `0.609` | `0.000` | `--` |
| | **`E: TangentLatchCX (L2.5)`** | **`100.0%`** | **`100.0%`** | **`0.268`** | **`0.961`** | **`12.86 s`** |
| | `F: PlaceTraceCX (Map)` | `0.0%` | `0.0%` | `0.584` | `0.000` | `--` |
| **Arena 4C:** Double-Baffle Alternating S-Maze *(Up-Over-1, Down-Under-2, $T=26\text{ s}$)* | `D: StackedCX (Locked L2)` | `10.0%` | `10.0%` | `0.427` | `0.096` | `12.55 s` |
| | **`E: TangentLatchCX (L2.5)`** | **`100.0%`** | **`100.0%`** | `0.054` | **`0.947`** | **`11.39 s`** |
| | `F: PlaceTraceCX (Map)` | **`100.0%`** | **`100.0%`** | **`0.011`** | `0.885` | `22.98 s` |
| **Arena 4D-1 [Control]:** Symmetric $\pm 45^\circ$ Fork + $0^\circ$ Hazard | `D: StackedCX (Locked L2)` | **`100.0%`** | **`100.0%`** | `0.005` | **`0.758`** | `11.61 s` |
| | **`E: TangentLatchCX (L2.5)`** | **`100.0%`** | **`100.0%`** | **`0.003`** | `0.670` | **`8.10 s`** |
| | `F: PlaceTraceCX (Map)` | **`100.0%`** | `30.0%` | `0.003` | `0.321` | `15.62 s` |
| **Arena 4D-2 [Control]:** Mild Toxin Band — Well-Fed ($E_0 = 0.85$, *Avoid*) | `D: StackedCX (Locked L2)` | **`100.0%`** | **`0.0%`** | `0.097` | **`0.480`** | `--` |
| | `E: TangentLatchCX (L2.5)` | **`100.0%`** | **`0.0%`** | `0.241` | `0.428` | `--` |
| | `F: PlaceTraceCX (Map)` | **`100.0%`** | **`0.0%`** | **`0.086`** | `0.466` | `--` |
| **Arena 4D-3 [Control]:** Mild Toxin Band — Starving ($E_0 = 0.20$, *Cross*) | `D: StackedCX (Locked L2)` | **`100.0%`** | **`100.0%`** | `0.372` | **`0.956`** | **`4.30 s`** |
| | `E: TangentLatchCX (L2.5)` | **`100.0%`** | **`100.0%`** | `0.372` | `0.954` | `4.31 s` |
| | `F: PlaceTraceCX (Map)` | **`100.0%`** | **`100.0%`** | **`0.368`** | `0.530` | **`4.30 s`** |

## **B. Key Theoretical Findings: Embodied Boundary Contouring Beats Premature Cognitive Maps**

1. **Two Scalar ODEs (`TangentLatchCX`) Clear `120 / 120` Trials Without Any Spatial Map:**
   * Reusing Layer 0's quartic double-well bistability ($c - c^3$) as a 1-bit handedness latch rotating sensed wall vectors by $\pm 90^\circ$ lifted **Holdout H1 (Arena 4A)** to **`100.0%` capture (`17.02 s`)**, solved the **Deep Symmetric U-Canyon (Arena 4B)** at **`100.0%` (`12.86 s`, executing a full $180^\circ$ retreat out the canyon mouth where `StackedCX` died `0/20`)**, and cleared the **Double-Baffle S-Maze (Arena 4C)** at **`100.0%` (`11.39 s`)**.
   * *Why the S-Maze didn't trap `TangentLatchCX`:* Because line-of-sight angular overlap (`los_tox`) dropped to zero in the clean corridor between Baffle 1's upper exit and Baffle 2, `f_gate` released and reset $c \to 0$ mid-corridor, allowing Baffle 2's upper-ceiling flank asymmetry to re-latch $c \to -1$ (downward CW detour)!
   * *Open-field preservation:* `TangentLatchCX` preserved `100.0%` starving crossings (`4.31 s`), accelerated symmetric fork bypass by `30%` (`8.10 s` vs. `11.61 s`), and held `0.0%` well-fed crossings (paying only a minor fringe-grazing cost, `0.241` vs. `0.097` dmg, in 4D-2).
2. **Three Honest Failure Modes of Unstacked Allocentric Flooding (`PlaceTraceCX`):**
   * *Where `PlaceTraceCX` excelled (Arena 4C):* In the asymmetric Double-Baffle S-Maze, continuous place-cell potential flooding achieved **`100.0%` capture** with **5x lower toxin damage than wall-following (`0.011` vs. `0.054`)**, because remembered spatial aversion kept the trajectory away from wall contact—at the cost of **2x slower basin-filling time (`22.98 s` vs. `11.39 s`)** and `33x` more ODE states (`66` vs. `2`).
   * *Failure 1 — Symmetric Centerline Oscillation (Arena 4B, `0.0%` survival):* Inside a reflection-symmetric U-canyon (`y = 0`), isotropic Gaussian hills flood `(2.0, 0.0)` symmetrically; $-\nabla M$ pushes the agent straight backward along `y = 0` to `(1.2, 0.0)`, where food pulls it straight back in along `y = 0` until starvation—proving scalar spatial maps still require chiral symmetry breaking to escape symmetric traps.
   * *Failure 2 — Open-Field Self-Sabotage (Arenas 4D-1 & 4D-3):* On the open symmetric fork (4D-1), brief `~0.4 s` initial hesitation facing the central hazard wrote a spurious aversive hill near `(0.5, 0)` that deflected trajectories wide (`Food%` regressed from **`100.0% -> 30.0%`**); in 4D-3, minor post-crossing toxin overlap near the goal partially poisoned the food's own place cells, pushing the agent off the patch early (`End E: 0.956 -> 0.530`).
   * *Design Lesson (Matching Insect Evolution):* Biology solves non-convex physical obstacles **first** with cheap, map-free Layer-2.5 thigmotactic chirality latches (`TangentLatchCX`), reserving expensive allocentric place maps (mushroom body / hippocampus) for landmark-guided route memory stacked *over* chiral wall-following rather than raw continuous aversion flooding.

## **C. Zero-Edit Chirality Failure Boundaries & Fan-Shaped Body Vector Memory (`experiment4b_chirality_limits.py`)**

Mirroring how Experiment 2 found the exact ceiling where Layer 1 broke, `experiment4b_chirality_limits.py` imports locked `D: StackedCX` and locked `E: TangentLatchCX` **with zero edits** and subjects them—alongside a minimal continuous arthropod path-integrator **`G: VectorHomeCX`** (adding 6 Fan-Shaped Body scalars: outbound displacement integrator $\dot{\mathbf{h}} = \mathbf{v}$, remaining-target vector integrator $\dot{\mathbf{g}} = \alpha\psi_{\text{vis}}(\mathbf{g}_{\text{est}} - \mathbf{g}) - \mathbf{v}$, heading $\dot{\hat{\theta}} = \omega$, and a double-well Forage-vs-Home motivational latch $q_{\text{home}}$, **still zero 2D grid map**, Stone et al. 2017; Lyu, Abbott & Maimon, *Nature* 2022)—to three unseen failure-boundary traps (`N = 20` seeds each):

| Failure-Boundary Trap | Agent | Survival % | Primary Goal % | Secondary Metric | Mean Toxin Dmg | Final Energy | Completion Time |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: | ----: |
| **Trap 4B-1:** Recurved G-Trap Spiral *(Topological Pledge-Loop Limit)* | **`D: StackedCX (Locked L2)`** | **`100.0%`** | **`100.0%` Food** | Passive lower-lip slip | **`0.068`** | **`0.954`** | **`9.13 s`** |
| | `E: TangentLatchCX (L2.5)` | `0.0%` | `0.0%` Food | Closed G-loop starvation | `0.475` | `0.000` | `--` |
| | `G: VectorHomeCX (PathInt)` | `0.0%` | `0.0%` Food | Closed G-loop starvation | `0.478` | `0.000` | `--` |
| **Trap 4B-2:** Silent-Nest Homing *(Outward Detour -> $E \ge 0.88$ -> Zero-Beacon Return)* | `D: StackedCX (Locked L2)` | `100.0%` | **`0.0%` HomeRet** | `100.0%` Fed $\ge 0.88$ | **`0.044`** | `0.964` | `--` |
| | `E: TangentLatchCX (L2.5)` | `100.0%` | **`0.0%` HomeRet** | `100.0%` Fed $\ge 0.88$ | `0.076` | `0.962` | `--` |
| | **`G: VectorHomeCX (PathInt)`** | **`100.0%`** | **`100.0%` HomeRet** | **`100.0%` Fed $\ge 0.88$** | `0.141` | `0.577` | **`14.99 s`** |
| **Trap 4B-3:** Disappearing Cue + Ridge Detour *(1.8s Broadcast -> Silent Wall)* | `D: StackedCX (Locked L2)` | `100.0%` | `0.0%` Food | Bump erased on wall | **`0.022`** | `0.090` | `--` |
| | `E: TangentLatchCX (L2.5)` | `100.0%` | `0.0%` Food | Zero `s_food` at wall | `0.029` | `0.080` | `--` |
| | **`G: VectorHomeCX (PathInt)`** | `95.0%` | **`40.0%` Food** | Open-loop range drift | `0.049` | **`0.418`** | **`16.09 s`** |

### **Three Exact Evolutionary Ceilings Isolated**

1. **Silent Central-Place Homing Closed Without Any 2D Map (`Trap 4B-2`, `0.0% -> 100.0%` in `14.99 s`):** Both `StackedCX` and `TangentLatchCX` reached the food patch around the boulder (`100%` satiated), *but* scored **`0.0%` return** to the odorless home shelter. Adding continuous velocity integration ($\dot{\mathbf{h}} = \mathbf{v}$) plus a double-well motivational latch $q_{\text{home}}$—whose hysteresis holds homing mode ON even as return-trip metabolism drains $E$ from `0.89 -> 0.58`—achieved **`100.0%` (`20/20`) round-trip homing**, smoothly detouring around the boulder on the inbound leg via $-\mathbf{h}$-driven chirality.
2. **Disappearing Cues & The Wehner–Srinivasan Terminal-Search Gap (`Trap 4B-3`, `0.0% -> 40.0%`):** When the food broadcast ceased at `1.8 s` *before* reaching the intervening toxin ridge, frontal ridge impact quenched `StackedCX`'s Ellipsoid Body bump (`0%`) and deprived `TangentLatchCX` of live `s_food` (`0%`). Fan-Shaped Body remaining-target integration ($\dot{\mathbf{g}} = \dots - \mathbf{v}$) preserved target coordinates across the lateral detour (**`40.0%` direct capture**), while the remaining `60%` parked at their dead-reckoned waypoint within `~0.3–0.9` units of the silent patch due to sensor noise during the brief `1.8 s` inverse-square range glimpse—mechanically recovering why desert ants (*Cataglyphis*) must pair vector path integration with an **expanding oscillatory terminal search spiral** once $\|\mathbf{g}\| \to 0$ (Wehner & Srinivasan, *J. Comp. Physiol.* 1981).
3. **The Chiral Pledge-Loop Trap — Why Endpoint Vectors Still Cannot Replace Topological Maps (`Trap 4B-1`, `0.0%` for `E` & `G` vs. `100.0%` for `D`):** Just as Layer-1 skin hysteresis created the Decentralized Hysteresis Trap (Section 8), Layer-2.5 chiral wall-following creates an exact higher-level trap predicted by Abelson & diSessa's (1981) Pledge Theorem. In Trap 4B-1, the slanted back wall's flank gradient (`tox_r > tox_l`) lured `TangentLatchCX` into latching `c_chir = +1` *upward* into a recurved G-roof whose inner drop-hook cleared `los_tox -> 0` *inside* the chamber—locking **both `TangentLatchCX` (`0%`) and `VectorHomeCX` (`0%`)** into a fatal closed orbit (`20/20` starved), whereas non-chiral `StackedCX` passively slipped under the short lower lip (`100%`, `9.13 s`). Because 2D endpoint vectors $(\mathbf{h}, \mathbf{g})$ record *where the goal is* but carry zero memory of *obstacle winding angle or visited dead-end topology*, recurved mazes isolate the exact ecological boundary requiring either unbounded cumulative turn-angle integration ($\int \omega\,dt \in \mathbb{R}$, the Pledge counter) or true allocentric/graph spatial memory (mushroom body / hippocampus) stacked *above* vector path integration.


# **11\. Empirical Audit V: The Map-Free Ceiling & The True Allocentric Map Threshold (`experiment5_pledge_and_map_boundary.py`)**

To find out how far **purely map-free continuous ODEs** can actually scale—and isolate the exact ecological task where spatially indexed 2D place memory becomes mathematically unavoidable—`experiment5_pledge_and_map_boundary.py` imports locked `G: VectorHomeCX` with **zero edits** and tests it against two final pure-RK4 controllers (`N = 20` seeds per arena, 600 trajectories total, zero `if/else`, `min/max`, or discrete pathfinders, one locked parameter set per agent across all 10 conditions):

* **Agent G (`VectorHomeCX` — Locked Baseline):** Imported unmodified from `experiment4b_chirality_limits.py` (40 scalar ODEs).
* **Agent H (`PledgeSearchCX` — The Map-Free Ceiling, 44 Scalar ODEs, *Zero 2D Grid*):** Extends `VectorHomeCX` with two classical arthropod/robotic continuous mechanisms (plus sharp `psi_vis = sigmoid(75*(msf - 0.14))` noise-floor rejection so silent phases do not integrate `r_est ~ 26` noise ghosts):
  1. *Branch-Free Continuous Pledge Winding Accumulator:* Tracks smoothed velocity $(u_{vx}, u_{vy})$ to integrate exact `atan2`-free 2D trajectory curvature $\omega_{\text{traj}} = \frac{u_{vx}\dot{u}_{vy} - u_{vy}\dot{u}_{vx}}{u_{vx}^2 + u_{vy}^2 + 0.025}$ into cumulative winding angle $\dot{\phi}_{\text{wind}} = f_{\text{gate}}\omega_{\text{traj}} - 1.2(1 - f_{\text{gate}})\phi_{\text{wind}}$. Whenever $\chi\phi_{\text{wind}} > 0.65\text{ rad}$, `wound_hold` blocks premature interior release and activates a normal isocontour spring (`15*(0.18 - mean_st)`) that wraps $180^\circ$ convex hook tips cleanly until $\phi_{\text{wind}}$ unwinds to zero.
  2. *Smooth Cataglyphis Terminal Search Oscillator:* When $\|\mathbf{g}\|$ enters the dead-reckoned arrival zone in silence, $\tau_{\text{srch}}$ sweeps a continuous expanding Archimedean spiral ($R = 1.85\tanh(0.45\tau_{\text{srch}})$) around $\mathbf{g} = \mathbf{0}$.
* **Agent I (`StackedPlaceCX` — Complete Stacked Hierarchy + Reward-Gated 63-Cell Place Map):** Layers a $9 \times 7 = 63$ Gaussian place-cell lattice $w_{\text{cache}, k}$ directly above `PledgeSearchCX`, fixing Experiment 4's open-field self-sabotage by gating writes strictly to **real interoceptive nutrient ingestion** (`reward_write = uptake * sigmoid(18*(uptake - 0.22))`, identically `0.000000` on empty ground!) and decoding remembered cache coordinates via continuous population-vector center-of-mass when hungry in silence.

## **A. Multi-Seed RK4 Benchmark Results (`N = 20` seeds per condition)**

| Arena Condition | Agent | Survival % | Primary Capture / Return % | Mean Toxin Dmg | Final Energy | Completion Time |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: |
| **Arena 5A:** Recurved G-Trap Spiral *(Trap 4B-1 Exact Replay)* | `G: VectorHomeCX (Locked)` | `0.0%` | `0.0%` Food | `0.478` | `0.000` | `--` |
| | **`H: PledgeSearchCX (NoMap)`** | **`100.0%`** | **`100.0%` Food** | **`0.154`** | **`0.633`** | **`10.84 s`** |
| | **`I: StackedPlaceCX (+Map)`** | **`100.0%`** | **`100.0%` Food** | `0.158` | `0.618` | **`10.76 s`** |
| **Arena 5B-1:** Disappearing Cue + Ridge Detour *(Trap 4B-3 Exact Replay)* | `G: VectorHomeCX (Locked)` | `100.0%` | `45.0%` Food | **`0.035`** | `0.354` | `17.23 s` |
| | **`H: PledgeSearchCX (NoMap)`** | **`100.0%`** | **`100.0%` Food** | `0.064` | **`0.834`** | `18.04 s` |
| | `I: StackedPlaceCX (+Map)` | **`100.0%`** | **`90.0%` Food** | `0.069` | `0.833` | `18.71 s` |
| **Arena 5B-2:** Silent-Nest Homing *(Trap 4B-2 Exact Replay)* | `G: VectorHomeCX (Locked)` | **`100.0%`** | **`100.0%` HomeRet** | `0.143` | `0.576` | **`15.01 s`** |
| | **`H: PledgeSearchCX (NoMap)`** | **`100.0%`** | **`100.0%` HomeRet** | **`0.129`** | **`0.578`** | `15.07 s` |
| | **`I: StackedPlaceCX (+Map)`** | **`100.0%`** | **`100.0%` HomeRet** | `0.132` | `0.558` | `15.09 s` |
| **Arena 5C:** Two-Trip Silent Cache + Distractor Puff *(The True Map Threshold)* | `G: VectorHomeCX (Locked)` | `40.0%` | `40.0%` Trip-2 Cache | `0.104` | `0.264` | `29.05 s` |
| | `H: PledgeSearchCX (NoMap)` | **`0.0%`** | **`0.0%` Trip-2 Cache** | `0.073` | `0.000` | `--` |
| | **`I: StackedPlaceCX (+Map)`** | **`100.0%`** | **`100.0%` Trip-2 Cache** | `0.109` | **`0.667`** | **`24.23 s`** |

### **Arena 5D: Six-Arena Regression Control Matrix (`N = 20` seeds each)**

| Regression Benchmark | `G: VectorHomeCX` (`Surv / Food / Dmg`) | `H: PledgeSearchCX` (`Surv / Food / Dmg`) | `I: StackedPlaceCX` (`Surv / Food / Dmg`) |
| :---- | ----: | ----: | ----: |
| **5D-1:** 4A Holdout H1 *(4-Beacon $1/r^2$ Halo, $22\text{ s}$)* | `100%` / `25%` / `0.002` | `100%` / `0%*` / `0.002` | `100%` / `0%*` / `0.002` |
| **5D-2:** 4B Deep Symmetric U-Canyon | **`100%` / `100%`** / `0.29` | **`100%` / `100%` / `0.20`** | **`100%` / `100%` / `0.21`** |
| **5D-3:** 4C Double-Baffle S-Maze | `95%` / `95%` / `0.10` | **`100%` / `100%` / `0.08`** | **`100%` / `100%` / `0.08`** |
| **5D-4:** 4D-1 Symmetric $\pm 45^\circ$ Fork | **`100%` / `100%` / `0.00`** | **`100%` / `100%` / `0.00`** | **`100%` / `100%` / `0.00`** |
| **5D-5:** 4D-2 Well-Fed Barrier ($E_0 = 0.85$, *Avoid*) | **`100%` / `0%` / `0.04`** | **`100%` / `0%` / `0.05`** | **`100%` / `0%` / `0.06`** |
| **5D-6:** 4D-3 Starving Barrier ($E_0 = 0.20$, *Cross*) | **`100%` / `100%`** / `0.48` | **`100%` / `100%` / `0.41`** | **`100%` / `100%` / `0.41`** |

*\*Honest 5D-1 timing note:* In `5D-1` (`4A_h1_replay`), all three agents survived `100%` with `0.002` damage and grazed the outer rim of the food patch (`End E = 0.47–0.57`), *but* because Holdout H1's four summed $1/r^2$ beacons cast a wide `mean_st > 0.035` halo across the arena, `PledgeSearchCX`'s wide `0.18`-isocontour loop took ~3 extra seconds around the halo and reached the `r = 1.12` rim right at the `22.0 s` clock cutoff without crossing `r <= 1.05`.

## **B. Where Map-Free Mechanics Tops Out & Why True Maps Finally Evolve**

1. **Map-Free ODEs Reach Surprising Heights (`0% -> 100%` on Both 5A and 5B-1):**
   * **Topological G-Spirals Do Not Require a 2D Grid Map (Arena 5A):** Integrating smooth velocity curvature into a single unwrapped scalar winding angle $\phi_{\text{wind}}$ plus an isocontour hairpin spring allowed `PledgeSearchCX` (`44` scalar ODEs, zero place cells) to wrap $180^\circ$ around the inner G-hook, unwind $+2\pi \to 0$ over the exterior roof, and lift survival/capture from **`0.0%` (`VectorHomeCX`) to `100.0%` (`10.84 s`)**.
   * **Terminal Local Search Closes Open-Loop Range Drift (Arena 5B-1):** Eliminating silent noise-ghost integration (`psi_vis`) and adding the expanding *Cataglyphis* spiral lifted blind post-detour capture from **`45.0%` to `100.0%` (`18.04 s`)** while keeping Silent-Nest Homing (**5B-2**) at **`100.0%` (`15.07 s`)**.
2. **The True Mathematical Threshold for Allocentric Place Memory — Multi-Trip Working-Memory Interference (`Arena 5C: 0.0% vs. 100.0%`):**
   * A map-free path integrator (`PledgeSearchCX`) has **vector capacity = 1** (`(gx, gy)`). In Arena 5C, after completing Trip 1 and offloading food at the nest, a `2.6 s` empty floral scent puff at `(0.4, -2.5)` overwrote `PledgeSearchCX`'s working-memory vector—luring it to barren ground where it spiraled until starving (**`0.0%` survival, `0.0%` Trip-2 cache return**).
   * `StackedPlaceCX` stored Trip 1's rewarded coordinates in its spatially indexed 63-cell place lattice strictly during real nutrient ingestion (`uptake * sigmoid(...)`). After checking and leaving the empty distractor puff, population-vector recall immediately recovered `(4.8, +1.6)`, detoured around the boulder a second time, and hit **`100.0%` survival and `100.0%` Trip-2 silent cache return (`24.23 s`, `End E = 0.667`)**—while completely curing Experiment 4's open-field fork regression (**`30.0% -> 100.0%` on 5D-4**).

## **C. Section 11B — Closing the Single-Vector Loophole: 1-Slot Feeder Vector vs. Distributed Place Map (`experiment5b_vector_vs_place_map.py`)**

A sharp skeptic could still raise one fair objection to Arena 5C: *did `StackedPlaceCX` win because it had a 2D spatial map, or simply because its memory was ingestion-gated while `PledgeSearchCX` only had an unshielded working-memory vector?* Real desert ants and bees maintain at least one **ingestion-gated long-term feeder vector** $\mathbf{c} = (c_x, c_y)$ in the Fan-Shaped Body / mushroom-body output without necessarily needing a 2D grid (Collett, Collett & Wehner 1998). To close this loophole rigorously—and diagnose why `I: StackedPlaceCX` scored `90.0%` (`18/20`) vs. `H: PledgeSearchCX`'s `100.0%` on Arena 5B-1—`experiment5b_vector_vs_place_map.py` runs four pure-RK4 tests (`N = 20` seeds each, zero `if/else` or `min/max` inside controllers, one locked parameter set per agent):

1. **Diagnostic & Exact-Zero Fix on Arena 5B-1 (`I = 90.0% -> 100.0%`):**
   * Inspecting all 20 seeds of Experiment 5's `5B-1` (`4B3_disappearing_cue_detour`) isolated the exact two misses (`seed 0` and `seed 19`), where `StackedPlaceCX` finished alive with *elevated* energy (`End E = 0.607` and `0.639` vs. `E_0 = 0.56`!) just outside the `r <= 1.05` center-capture radius. Two coupled continuous effects caused this **outer-rim spiral parking**: (a) prior to arrival ($\sum w_k = 0$), an unconditional `0.0008` map maintenance drain (`-0.014 E` over `17.5 s`) plus a tiny `sigmoid(12*(0 - 0.65)) = 0.00041` residual `psi_cache` leak slightly shifted detour spiral phase; and (b) when the *Cataglyphis* search spiral grazed the `r ≈ 1.10` outer rim of the `(5.6, 0.0)` silent Gaussian nectar pool (front pores at `R_body = 0.45` reaching `r = 0.65`), `uptake > 0.22` immediately crossed the low `w_tot > 0.65` gate, shutting off `search_gate` (`1 - psi_cache -> 0`) and parking the agent on its newly written `r = 1.10` rim coordinate!
   * Replacing the gate with exact zero-at-zero multiplication $\frac{w_{\text{tot}}}{0.02 + w_{\text{tot}}}\,\sigma(10(w_{\text{tot}} - 0.95))$ (identically `0.000000` when $w_{\text{tot}} = 0$, and requiring `~1.0 s` of central meal consolidation before suppressing terminal spiral search) plus activity-proportional maintenance lifted `I: StackedPlaceCX` (and `H+: DualVectorCX`) to **`100.0%` (`20/20`)** on `5B-1`.
2. **The Fair Map-Free Challenger `H+: DualVectorCX` (`47` Scalar ODEs, *Still Zero 2D Grid*):**
   * Extends locked `PledgeSearchCX` (`44` ODEs) with **one** foraging- & ingestion-gated long-term cache vector $(c_x, c_y)$ plus meal-consolidated confidence $c_{\text{conf}}$ ($\dot{\mathbf{c}} = 20\,r_{\text{write}}(\mathbf{h} - \mathbf{c})$, immune to empty distractor odors, with smooth local extinction $-2.6\,\text{at\_c}\cdot\text{empty}\cdot c_{\text{conf}}$ when standing at $\mathbf{c}$ with zero nutrient uptake).
   * Tested head-to-head against refined **`I: StackedPlaceCX`** (`63`-cell bounded Rescorla-Wagner lattice with fourth-power proximity readout $p_k = w_k^4 \exp(-0.75 d_k)$ so multiple stored caches select the nearest intact peak instead of averaging to an empty midpoint, plus local empty-site extinction $-2.6\,\text{empty}\cdot w_k \phi_k$).

### **Decisive 3-Arena Comparison (`H` vs. `H+` vs. `I`, `N = 20` seeds per arena)**

| Arena & Ecological Test | Agent | Survival % | Setup / Prior Trips % | Primary Test Goal % | Secondary Metric | Final Energy | Completion Time |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: | ----: |
| **Sanity Check 5B-1:** Disappearing Cue + Ridge *(Exact-Zero Map Gate)* | `H: PledgeSearchCX (NoMap)` | **`100.0%`** | -- | **`100.0%` Food** | Exact baseline | `0.834` | `18.04 s` |
| | **`H+: DualVectorCX (1-Slot)`** | **`100.0%`** | -- | **`100.0%` Food** | Zero rim-parking | `0.832` | `18.04 s` |
| | **`I: StackedPlaceCX (63-Map)`** | **`100.0%`** | -- | **`100.0%` Food** | Cured `90% -> 100%` | `0.833` | `18.04 s` |
| **Arena 5B-A:** Single-Cache Distractor *(Exact 5C Replay — Loophole Check)* | `H: PledgeSearchCX (NoMap)` | `0.0%` | `100.0%` Trip-1 | `0.0%` Trip-2 Cache | `0.073` Toxin Dmg | `0.000` | `--` |
| | **`H+: DualVectorCX (1-Slot)`** | **`100.0%`** | **`100.0%` Trip-1** | **`100.0%` Trip-2 Cache** | **`0.079` Toxin Dmg** | **`0.719`** | `24.35 s` |
| | **`I: StackedPlaceCX (63-Map)`** | **`100.0%`** | **`100.0%` Trip-1** | **`100.0%` Trip-2 Cache** | `0.111` Toxin Dmg | `0.685` | **`24.15 s`** |
| **Arena 5B-B:** Two Silent Caches + Depletion Switch *(A Partial -> B Satiate -> B Dry on Trip 2)* | `H: PledgeSearchCX (NoMap)` | `0.0%` | **`100.0%` Trip-1 A+B** | `0.0%` Trip-2 Cache A | Spirals at dry B | `0.000` | `--` |
| | `H+: DualVectorCX (1-Slot)` | `0.0%` | **`100.0%` Trip-1 A+B** | **`0.0%` Trip-2 Cache A** | **Overwrote A with B** | `0.000` | `--` |
| | **`I: StackedPlaceCX (63-Map)`** | **`100.0%`** | **`100.0%` Trip-1 A+B** | **`100.0%` Trip-2 Cache A** | **Extinguishes B -> A** | **`0.599`** | **`34.60 s`** |
| **Arena 5B-C:** Menzel Dual-Spoke Novel Cross-Arena Shortcut *(Spoke A, Spoke B -> B Dry -> B-to-A Direct)* | `H: PledgeSearchCX (NoMap)` | `0.0%` | **`100.0%` 2-Spokes** | `0.0%` Bout-3 Cache A | `0.0%` Shortcut (`1.53` $d_{\text{nest}}$) | `0.000` | `--` |
| | `H+: DualVectorCX (1-Slot)` | `0.0%` | **`100.0%` 2-Spokes** | **`0.0%` Bout-3 Cache A** | **`0.0%` Shortcut** (`1.83` $d_{\text{nest}}$) | `0.000` | `--` |
| | **`I: StackedPlaceCX (63-Map)`** | **`100.0%`** | **`100.0%` 2-Spokes** | **`100.0%` Bout-3 Cache A** | **`100.0%` True Shortcut (`2.42` $d_{\text{nest}}$)** | **`0.664`** | **`~34.8 s`** |

### **Three Sharp Lessons That Seal the Map-Free -> Allocentric Transition**

1. **Honest Concession — Single-Cache Distractor Immunity Does *Not* Require a 2D Map (`Arena 5B-A: H+ = 100.0%`):** Adding just 3 ingestion-gated scalar ODEs (`H+: DualVectorCX`, `47` ODEs, zero place cells) completely solved Arena 5C's distractor trap (`100.0%` Trip-2 cache return in `24.35 s`)—and even edged out `I: StackedPlaceCX` on final energy (`0.719` vs. `0.685`) and lower boulder-skirt toxin damage (`0.079` vs. `0.111`) because a continuous floating-point coordinate $(c_x, c_y)$ avoids the `0.9 x 1.1` spatial quantization offset of a 63-cell lattice. For a specialist insect exploiting **one** perennial feeder, dual-vector path integration is strictly cheaper and sharper than a cognitive map.
2. **Multi-Patch Depletion Switching Breaks 1-Slot Vector Memory (`Arena 5B-B: 0.0% vs. 100.0%`):** When Trip 1 required visiting farther Cache A `(4.6, -1.8)` (partial bolus, $E: 0.44 \to 0.70$) and then closer Cache B `(2.4, +1.5)` (satiation, $E \ge 0.88$), `100%` (`20/20`) of `DualVectorCX` runs completed Trip 1—*but* satiating at Cache B **overwrote its single long-term slot $\mathbf{c}$ from A to B**. When closer Cache B ran dry before Trip 2, both `DualVectorCX` and `StackedPlaceCX` marched to silent Cache B first: `DualVectorCX` extinguished $c_{\text{conf}} \to 0$, lost all trace of Cache A, and starved (`0.0%`), whereas `StackedPlaceCX` locally extinguished Peak B around `(2.4, +1.5)` without disturbing spatially separated Peak A `(4.6, -1.8)`, switching cleanly across the arena to hit **`100.0%` survival and `100.0%` Cache-A recovery (`34.60 s`)**.
3. **Menzel's Radar-Tracked Honeybee Novel Cross-Arena Shortcut Emerges From Pure Continuous ODEs (`Arena 5B-C: 0.0% vs. 100.0%`):** After learning Spoke 1 (`Nest <-> Cache A (5.0, +2.2)`) on Bout 1 and Spoke 2 (`Nest <-> closer Cache B (2.6, -1.6)`) on Bout 2 (`100.0%` two-spoke completion across all three agents), Bout 3 silenced both odors and depleted Cache B while placing a central boulder `[(3.80, +0.05), (3.80, +0.75)]` squarely across the **never-previously-traveled** chord from B to A. On `20/20` seeds (`100.0%`), `StackedPlaceCX` walked out Spoke 2 to dry Cache B, extinguished Peak B on contact, computed the novel allocentric vector $\hat{\mathbf{c}}_A - \mathbf{h}$ straight north-northeast across the arena, used its underlying Layer-2.5c Pledge winding loop to contour cleanly around the unseen central boulder **without ever returning toward the home nest** (`MinNestD = 2.42 >> 1.50`), and captured silent Cache A (`End E = 0.664`)—reproducing Menzel et al.'s (2005, *PNAS*) classic honeybee feeder-to-feeder shortcut purely from stacked continuous dynamics.

## **D. Section 11C — Exposing the Centroid Phantom-Midpoint Trap & Locking Direct Place-to-Ring Projection (`experiment6a_place_to_ring_readout.py`)**

Even after closing the single-vector loophole in Section 11B, `I: StackedPlaceCX` still contained an architectural inconsistency at its readout boundary: collapsing a multi-modal 63-cell spatial distribution into a **single Cartesian centroid** $(\hat{c}_x, \hat{c}_y) = \sum_k p_k \mathbf{x}_k / \sum_k p_k$ *before* projecting onto the Layer-2 compass ring destroys bimodal angular structure before the ring's lateral inhibition ever sees it. Linearizing $p_k = w_k^4 e^{-0.75 d_k}$ around $h_y = 0$ for two equally consolidated symmetric silent caches at $(X, \pm Y)$ predicts an exact stability bifurcation:
$$\hat{c}_y(h_y) - h_y \approx \left(0.75\,\frac{Y^2}{d} - 1\right) h_y$$
Whenever $d > d_{\text{crit}} = 0.75\,Y^2$, lateral deviations have **negative feedback** (pulling the centroid agent *back* onto the barren $y = 0$ centerline); and whenever $Y < 4/3 \approx 1.33$, $0.75\,Y^2 / d \le 0.75\,Y < 1$ *everywhere*, turning $(X, 0)$ into a **globally attracting phantom fixed point in barren space**!

To test this bifurcation honestly—without modifying a single byte of locked `I: StackedPlaceCX`—`experiment6a_place_to_ring_readout.py` compares locked `I` against **`J: RingPlaceCX`** (`107` continuous ODEs, **zero new memory states**, zero `if/else` or `min/max`, one locked parameter set across all 7 arenas):
* **Direct Nyquist-Matched Place-to-Ring Projection:** Each place cell $k$ projects its allocentric unit bearing $\mathbf{u}_k = (\mathbf{x}_k - \mathbf{h}) / d_k$ directly into the 16-sector compass ring via raised-cosine tuning $\kappa_{i,k} = \left(\frac{1 + \mathbf{n}_i \cdot \mathbf{u}_k}{2}\right)^{16}$ (`~20°` half-width, Nyquist-matched to the `22.5°` ring spacing and `0.9` lattice pitch so single patches blend smoothly without grid-crumb spikes while separate patches split into bimodal peaks), normalized across sectors by the smooth $L_4$ angular norm $S^{\text{place}}_i = 0.92\,B_i / \left(10^{-16} + \sum_j A_j^4\right)^{1/4}$.
* **Zero Hidden Centroid Leaks:** Empty-site extinction is gated purely by local place-field overlap $v_{\text{loc}}(\mathbf{h}) = \sum_k w_k \phi_k(\mathbf{h})$, and open-flight Pledge frustration (`los_tox`, `tox_l`, `tox_r`) is weighted by the ring-selected focus `s_focus[i]` rather than an averaged vector.

### **1. Symmetric Equidistant Silent-Cache Tests (`N = 20` seeds per arena)**

| Symmetric Silent-Cache Arena | Agent | Survival % | Cache Hit % | Branch Split (`+Y/-Y`) | Hazard / Midpoint Metric | Final Energy | Mean Hit Time |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: | ----: |
| **Arena 6A-1:** Wide Symmetric Fork `(3.8, ±2.4)` + Center Hazard `(2.25, 0)` *($d_{\text{crit}} = 4.32 \implies x_{\text{pitch}} = 0.22$)* | `I: StackedPlaceCX (Centroid)` | **`100.0%`** | **`100.0%`** | `7 / 13` | `0.080` Dmg (`1.04` $d_{\text{haz}}$) | **`0.743`** | `5.13 s` |
| | **`J: RingPlaceCX (DirectRing)`** | **`100.0%`** | **`100.0%`** | **`10 / 10`** | `0.083` Dmg (`1.09` $d_{\text{haz}}$) | `0.606` | **`4.93 s`** |
| **Arena 6A-2:** Narrow Phantom Midpoint `(4.0, ±1.25)`, *Zero Hazard* *($0.75 Y = 0.94 < 1$ Everywhere!)* | `I: StackedPlaceCX (Centroid)` | **`100.0%`** | **`80.0%`** | `11 / 5` *(4 trapped)* | `4.17 s` Midpoint oscillation | `0.411` | `7.97 s` |
| | **`J: RingPlaceCX (DirectRing)`** | **`100.0%`** | **`100.0%`** | **`9 / 11`** | **`+88.6%` Net Energy** | **`0.775`** | **`7.84 s`** |
| **Arena 6A-3:** Sub-Critical Fork `(5.2, ±1.85)` + Center Hazard `(2.45, 0)` *($d_{\text{crit}} = 2.57 \implies x_{\text{pitch}} = 3.43$)* | `I: StackedPlaceCX (Centroid)` | **`100.0%`** | **`100.0%`** | `8 / 12` | `0.073` Dmg (`1.07` $d_{\text{haz}}$) | `0.383` | `6.31 s` |
| | **`J: RingPlaceCX (DirectRing)`** | **`100.0%`** | **`100.0%`** | **`10 / 10`** | **`+105.2%` Net Energy** | **`0.786`** | **`6.06 s`** |

### **2. Zero-Edit Regression Verification on Same Locked Parameters (`N = 20` seeds each)**

| Experiment 5B Regression Benchmark | Locked `I: StackedPlaceCX (Centroid)` | Locked `J: RingPlaceCX (DirectRing)` |
| :---- | ----: | ----: |
| **5B-1:** Disappearing Cue + Ridge Detour | **`100.0%` surv / `100.0%` goal** | **`100.0%` surv / `100.0%` goal** |
| **5B-A:** Single-Cache Distractor *(Exact 5C Replay)* | **`100.0%` surv / `100.0%` Trip-2** | **`100.0%` surv / `100.0%` Trip-2** |
| **5B-B:** Two-Cache Depletion Switch *(B Dry -> A)* | **`100.0%` surv / `100.0%` Switch-A** | **`100.0%` surv / `100.0%` Switch-A** |
| **5B-C:** Menzel Novel Cross-Arena Shortcut *(B -> A)* | **`100.0%` True Shortcut** (`2.42` $d_{\text{nest}}$) | **`100.0%` True Shortcut** (`1.98` $d_{\text{nest}} > 1.50$) |

### **3. Honest Physical Nuances Uncovered by Experiment 6A**

1. **Why Lower-Layer Recoil & Pitchfork Geometry Cushioned `I` on `6A-1`, While Zero-Hazard `6A-2` & Sub-Critical `6A-3` Exposed the Centroid Flaw:**
   * *Wide Fork `6A-1` `(3.8, ±2.4)` (`100%` for both):* Because $d_{\text{crit}} = 0.75(2.4)^2 = 4.32$, the centroid pitchfork became unstable at $x = 0.22$ (`2.0` units *before* the hazard), letting initial heading noise split `I` early (`5.13 s`). Even on sub-critical **`6A-3` `(5.2, ±1.85)`** (where $y = 0$ stayed attracting up to $x = 3.43$, driving `I` straight toward the `(2.45, 0)` hazard), Layer 1/2 peripheral toxin repulsion deflected `I` laterally off `y = 0` at `x ≈ 1.3` (`MinHazD = 1.07`)—*but* after passing `(5.2, -1.85)`, centroid cancellation between `(5.2, ±1.85)` weakened `I`'s turnaround vector so severely that `I` swung on a `12 s` barren orbit out to `x ≈ 9.0`, slashing final energy in half (**`0.383` vs. `J`'s `0.786`, `+105%` energy gain for `J`**)!
   * *Zero-Hazard Narrow Fork `6A-2` `(4.0, ±1.25)` (`80.0%` vs. `100.0%`, `0.411` vs. `0.775` E):* With zero central hazard to kick `I` off $y = 0$, exact lattice evaluation confirmed strictly negative restoring drift across the entire gap ($\hat{c}_y - h_y = -0.28\,h_y < 0$ for $|h_y| \le 0.6$), compounded by Gaussian place-field overlap writing a phantom weight (`w = 0.940`) directly onto the barren center cell `(4.0, 0.0)`! Centroid `I` marched straight to `(4.0, 0.0)` and oscillated back and forth across barren ground (`(3.67, 0.05) -> (5.24, -0.05) -> (2.82, -0.24) -> (3.75, 0.38)`), failing capture permanently on **`20%` (`4/20`)** of seeds and only escaping late on `16/20` seeds after `4–8 s` of barren-midpoint starvation locally extinguished its own inner `(4.0, 0.0)` and `(4.0, ±1.1)` cells (leaving outer `±2.2` halo cells where $0.75 \times 2.2 = 1.65 > 1$). Direct-ring **`J: RingPlaceCX`** hit **`100.0%` (`20/20`) capture** and **`+88.6%` higher final energy (`0.775` vs. `0.411`)**—while holding **`100.0%` across all four `5B` regression suites (`80/80` trials)**.
2. **Two Clean Resolution Constraints on Direct Place-to-Ring Projection:**
   * *Nyquist Angular Matching ($q = 16$ vs. $q = 32$):* Making angular rays *narrower* than the discrete place-grid pitch ($q = 32$, `~14°` < $\arctan(0.9 / 2.5) = 19.8^\circ$) broke one wide patch into discrete grid-node spikes during local extinction (`95%` on `5B-B`), whereas Nyquist-matched $q = 16$ (`~20°` half-width, matching the `22.5°` 16-sector ring) restored **`100.0%` (`20/20`)** on `5B-B`.
   * *Rayleigh Limit of the 16-Node Ring (`SIGMA_W = 0.45 rad`):* In `6A-2`, because `(4.0, ±1.25)` subtends only `±17.4°` (`34.8° < 45°` excitatory core of `W_RING`) from `(0, 0)` under high starvation gain, `J` also travels forward along `y ≈ 0` until $x \approx 3.4$ where the subtended angle opens wide (`±68° -> ±90°`)—at which point `J`'s bimodal ring input immediately snaps onto `+90°` or `-90°` while `I`'s Cartesian centroid cancels `+90°` and `-90°` to `(0, 0)`.

## **E. Section 11D — Odometric Drift, Dark-Box Displacement & Continuous Landmark Loop Closure (`experiment6b_odometric_drift_and_loop_closure.py`)**

Even with direct place-to-ring projection sealed, `J: RingPlaceCX` is still an **odometer-indexed coordinate scratchpad**: its 63 place cells are addressed by open-loop velocity integration ($\dot{\hat{\theta}} = \omega_{\text{odom}}$, $\dot{\mathbf{h}} = R(\hat{\theta})\mathbf{v}_{\text{body}}$). In real arthropods and mammals, proprioceptive slip and vestibular/gyro drift accumulate continuously over multi-bout excursions, and an animal displaced inside a dark box (Menzel et al., *PNAS* 2005) wakes up with internal $(\mathbf{h}, \hat{\theta})$ completely decoupled from physical reality.

To test the evolutionary transition from an *odometric scratchpad* to a *world-anchored cognitive map* under strict sensory honesty (**zero GPS `(x, y)` or oracle heading `theta` anywhere inside any controller**), `experiment6b_odometric_drift_and_loop_closure.py` places $M = 4$ passive, non-nutritive peripheral landmarks around the arena—sensed strictly via four 16-sector perimeter intensity channels ($S^{\text{LM}}_{m,i}$ with $1/r^2$ falloff, cosine incidence, and band-limited sensor noise)—and compares unmodified **`J: RingPlaceCX`** against **`K: LandmarkMapCX`** (`+12` continuous associative ODEs = `119` total, zero `if/else` or `min/max`, one locked parameter set across all 5 conditions):

* **Egocentric 16-Sector Landmark Decoding & Online Novelty-Annealed Imprinting:** From each 16-sector channel $m$, `LandmarkMapCX` decodes body-frame bearing and inverse-square range $\mathbf{d}^{\text{body}}_m$ (compensating first-order $0.5 R_{\text{body}}$ front-pore offset) and rotates strictly by its **own internal heading** $\hat{\theta}$ ($\mathbf{d}^{\text{obs}}_m = R(\hat{\theta})\mathbf{d}^{\text{body}}_m$). Starting from zero (`L_m = 0, a_m = 0`), online associative plasticity ($\dot{a}_m = 2\psi_m(1 - a_m)$, $\dot{\hat{\mathbf{L}}}_m = 12\psi_m(1 - a_m)((\mathbf{h} + \mathbf{d}^{\text{obs}}_m) - \hat{\mathbf{L}}_m)$) imprints the surrounding landmark constellation in the agent's own home reference frame during initial exploration (analogous to *Drosophila* ER ring-neuron Hebbian visual remapping, Fisher et al., *Nature* 2019; Kim et al., *Nature* 2019).
* **Position-Independent Pairwise $SO(2)$ Compass Reset + $\mathbb{R}^2$ Vector Loop Closure:** When both $\mathbf{h}$ and $\hat{\theta}$ are simultaneously wrong (as after dark-box kidnapping!), naive single-landmark bearing comparison fails because $\hat{\mathbf{L}}_m - \mathbf{h}$ depends on the wrong $\mathbf{h}$. Subtracting pairwise landmark vectors cancels agent position identically ($\mathbf{d}^{\text{obs}}_p - \mathbf{d}^{\text{obs}}_q = R(\hat{\theta} - \theta)(\mathbf{L}_p - \mathbf{L}_q)$), yielding an exact position-independent $SO(2)$ restoring torque:
  $$\omega_{\text{corr}} = K_\theta \frac{\sum_{p<q} w_{pq}\big(\Delta d^{\text{obs}}_{pq,x}\Delta\hat{L}_{pq,y} - \Delta d^{\text{obs}}_{pq,y}\Delta\hat{L}_{pq,x}\big)}{1 + \sum_{p<q} w_{pq}\|\Delta\hat{\mathbf{L}}_{pq}\|^2} \approx -K_\theta \sin(\hat{\theta} - \theta_{\text{constellation}})$$
  which snaps $\hat{\theta}$ (and advects the compass ring bump) back onto the landmark constellation from arbitrary rotations up to $\pm 179^\circ$ in `~0.45 s`, while $\mathbb{R}^2$ triangulation simultaneously pulls $\dot{\mathbf{h}} = \mathbf{v}_{\text{odom}} + K_h \sum_m \tilde{w}_m ((\hat{\mathbf{L}}_m - \mathbf{d}^{\text{obs}}_m) - \mathbf{h})$ (hippocampal landmark-vector anchoring, O'Keefe & Burgess 1996).

### **1. Multi-Seed RK4 Loop-Closure, Kidnapping & Cue-Rotation Benchmark (`N = 20` seeds per arena)**

| Arena & Experimental Manipulation | Agent | Survival % | Setup / Prior Bouts % | Primary Test Metric | Odometric Error / Probe Angle | Final Energy |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: |
| **Arena 6B-1:** 2-Cache Depletion Switch + Continuous Gyro & Slip Drift *(`5B-B` + $\pm 2.3^\circ/\text{s}$ Bias + Slip)* | `J: RingPlaceCX (OdomOnly)` | `25.0%` | **`100.0%` Trip-1 A+B** | `25.0%` Trip-2 Cache A | `6.23 u` Max Odom Err | `0.136` |
| | **`K: LandmarkMapCX (+LoopClose)`** | **`100.0%`** | **`100.0%` Trip-1 A+B** | **`100.0%` Trip-2 Cache A** | **`0.64 u` Max Odom Err (`10x` lower)** | **`0.783`** |
| **Arena 6B-2:** True Menzel Dark-Box Kidnapping *(`5B-C` 2-Spokes -> `3.05 u` Teleport + $\pm 80^\circ$ Spin -> B Dry)* | `J: RingPlaceCX (OdomOnly)` | `0.0%` | **`100.0%` Kidnapped** | `0.0%` Cache A (`0.0%` SC) | `5.15 u` End Odom Err | `0.000` |
| | **`K: LandmarkMapCX (+LoopClose)`** | **`100.0%`** | **`100.0%` Kidnapped** | **`100.0%` True Shortcut** | **`0.40 u` End Odom Err** | **`0.636`** |
| **Arena 6B-3:** Silent Cue-Constellation Rotation *(Landmarks Rotated `+55.0° CCW` on Extinction-Free Probe)* | `J: RingPlaceCX (OdomOnly)` | -- | **`100.0%` Trip-1 OK** | **`100.0%` Orig (`0°`) / `0.0%` Rot** | **`-0.1°` Outbound Bearing** | -- |
| | **`K: LandmarkMapCX (+LoopClose)`** | -- | **`100.0%` Trip-1 OK** | **`0.0%` Orig / `100.0%` Rot (`+55°`)** | **`+51.8°` Outbound Bearing** | -- |
| **Arena 6B-4a [Control]:** Narrow Fork `(4.0, ±1.25)` *(0 Drift, 0 Landmarks)* | `J: RingPlaceCX` vs. `K: LandmarkMapCX` | **`100.0%` / `100.0%`** | -- | **`100.0%` / `100.0%` Hit** | Bit-for-bit graceful degradation | **`0.775` / `0.775`** |
| **Arena 6B-4b [Control]:** 1-Cache Distractor *(`5B-A`, 0 Drift, 0 Landmarks)* | `J: RingPlaceCX` vs. `K: LandmarkMapCX` | **`100.0%` / `100.0%`** | **`100.0%` / `100.0%`** | **`100.0%` / `100.0%` Trip-2** | `0.000000` zero-landmark leak | **`0.594` / `0.594`** |

### **2. What Experiment 6B Proves—and Where Layer 2.9 Still Tops Out**

1. **Continuous Loop Closure Separates World-Anchored Cognitive Maps From Odometric Scratchpads (`6B-1` & `6B-2`):**
   * Under realistic continuous gyro bias (`~±2.3°/s` + low-frequency wander) and `4–8%` translational slip over 54 seconds (**Arena 6B-1**), `J: RingPlaceCX` completed odor-guided Trip 1 (`100%`) *but* accumulated **`6.23` units** of internal position drift (`~6x` wider than the `1.05` capture radius), collapsing silent Trip-2 Cache-A recovery from `100.0%` to **`25.0%` (`End E = 0.136`)**. `K: LandmarkMapCX` clamped peak odometric drift 10-fold (`0.64 u`) and held **`100.0%` (`20/20`) Cache-A recovery (`End E = 0.783`, `5.8x` higher final energy)**.
   * Under Menzel dark-box kidnapping (**Arena 6B-2**: displaced `3.05 u` to `(+1.10, -2.85)` and spun `±80°` with internal controller states untouched), `J` scored **`0.0%` (`0/20`)**, marching blindly along its rotated vector into empty space. `K` re-locked $\hat{\theta}$ and $\mathbf{h}$ within `~0.5 s` from its 16-sector landmark array, checked nearby dry Cache B `(2.6, -1.6)`, locally extinguished Peak B, and contoured around the unseen central boulder straight into silent Cache A on **`20/20` (`100.0%`) seeds** (`EndOdomErr = 0.40 u`).
2. **Airtight Zero-Oracle Double Dissociation (`Arena 6B-3`) & Exact Zero-Landmark Degradation (`Arena 6B-4`):**
   * Rotating the 4 passive landmarks by `+55.0° CCW` during a silent, reward-free Trip-2 probe produced a **`100% / 0%` vs. `0% / 100%` double dissociation** (O'Keefe & Speakman 1987): `J` marched straight East (`-0.1°`) to the original world site `(3.30, 0.00)` (`20/20`), whereas `K` rotated its entire internal frame with the visual constellation (`+51.8°` mean outbound bearing at `r = 2.6`) and visited the `+55°` virtual site `(+1.89, +2.70)` on `20/20` seeds (`0%` at original site)—proving zero hidden access to world `(x, y, theta)`. Conversely, removing all landmarks and drift (**Arena 6B-4a/b**) caused $\psi_m \equiv 0$, reproducing `J`'s exact energies (`0.775` and `0.594`) to three decimal places with zero baseline regression.
3. **Honest Failure Boundaries of `K: LandmarkMapCX` (Defining the Ceiling Below Layer 4):**
   * *Cue-Spoofing & Dynamic-Landmark Vulnerability (`6B-3`):* Because `K`'s world frame *is* its learned sensory constellation, coherent movement or rotation of external landmarks deceives `K` `100%` of the time (and finite loop-closure stiffness $K_\theta = 7.5\text{ s}^{-1}$ leaves a `-3.2°` early-turn lag at `r = 2.6`).
   * *Early-Imprinting Anchoring & Metric-Only Barrier Blindness:* Novelty-annealed imprinting $(1 - a_m)$ locks the map to whatever drift occurs during the first `~1.5 s` of life; and fundamentally, `K` still stores a **flat metric reward surface** $w_k$ rather than a **topological/causal transition graph** $T(k \to k')$—when shortcutting from B to A in `6B-2`, it cannot *plan* around the central boulder ahead of time, relying instead on reactive Layer-2.5c chiral Pledge contouring upon physical encounter.

---

# **12\. Master Synthesis: The Empirically Verified Bottom-Up Ladder**

Across eight progressive continuous-RK4 simulation suites (`bistable_membrane_ode.py` through `experiment6b_odometric_drift_and_loop_closure.py`—zero `if/else`, `min/max`, or oracle coordinates inside any controller), every architectural layer is now anchored by **both** a lower survival necessity and an upper failure boundary that selects for the next layer:

| Stack Layer & Controller | Minimal Continuous ODE Primitive Added | Ecological Problem It Solves (`0% -> ~100%`) | Upper Failure Ceiling That Forces the Next Layer |
| :---- | :---- | :---- | :---- |
| **Layer 0–1:** `HystereticMembrane` | Quartic double-well pores & traction ($\dot{x} = x - x^3 + F$) | Pilot-rectified `INHIBIT`/`OR`/`NOR`/`SR-Latch`; noisy toxic wakes (**Arena 0:** `0% -> 100%` surv) | **Decentralized Hysteresis Trap:** Symmetric multi-sector lockup & rotated-skin drift (**Arenas 1–2:** `0%` food) |
| **Layer 2:** `StackedCX` *(Basal Consciousness Floor)* | 16-node Mexican-hat compass ring ($-\omega$ advection) + FB vigor gate + dNPF-gated L1 recoil + satiation `SET` | Symmetric forks, 8s rotational blackouts, well-fed vs. starving trade-offs (**Arenas 0–3B:** `100%` surv) | **Non-Convex Box-Canyon Ceiling:** Local-minimum trapping behind angled ridges & U-canyons (**4A/4B:** `0%`) |
| **Layer 2.5a:** `TangentLatchCX` *(Map-Free Detour)* | +2 ODEs: line-of-sight frustration + double-well chirality latch rotating wall normals $\pm 90^\circ$ | Angled ridges, $180^\circ$ U-canyon retreats, alternating S-mazes (**Arenas 4A–4C:** `100%` food, zero map) | **Beaconless & Topological Limits:** Silent-nest return (`0%`), disappearing cues (`0%`), Pledge G-loops (`0%`) |
| **Layer 2.5b:** `VectorHomeCX` *(FB Path Integration)* | +6 ODEs: velocity home/target integrators ($\dot{\mathbf{h}}=\mathbf{v}, \dot{\mathbf{g}}=\dots-\mathbf{v}$) + bistable homing latch $q_{\text{home}}$ | Silent-nest homing around obstacles (**4B-2:** `0% -> 100%` in `15.0 s`) | **Pledge G-Loop (`0%`) & Open-Loop Range Drift (`45%`)** on brief remote glimpses |
| **Layer 2.5c:** `PledgeSearchCX` *(Working-Vector Ceiling)* | +4 ODEs: `atan2`-free Pledge winding $\phi_{\text{wind}}$ + isocontour spring + *Cataglyphis* search spiral | Recurved G-trap spirals (**5A:** `0% -> 100%`) & silent post-detour search (**5B-1:** `45% -> 100%`) | **Working-Memory Distractor Overwrite:** Multi-trip silent cache return after empty floral puff (**5C/5B-A:** `0%`) |
| **Layer 2.5d:** `DualVectorCX` *(True Map-Free Ceiling)* | +3 ODEs: foraging/ingestion-gated 1-slot long-term feeder vector $(c_x, c_y, c_{\text{conf}})$ + local extinction | Single-cache distractor immunity (**5B-A:** `0% -> 100%`, zero grid quantization error) | **1-Slot Overwrite Ceiling:** Multi-cache depletion switch (**5B-B:** `0%`) & novel B-to-A shortcut (**5B-C:** `0%`) |
| **Layer 2.8:** `RingPlaceCX` *(Odometer Place-to-Ring)* | +63 ODEs: bounded RBF place lattice projecting $\mathbf{u}_k$ directly into L2 ring ($q=16, L_4$ norm) + local $v_{\text{loc}}$ extinction | Multi-cache depletion switch (**5B-B:** `100%`), Menzel novel shortcut (**5B-C:** `100%`), cures centroid phantom midpoint (**6A-2/3:** `100%`, `+89–105%` E) | **Odometric Drift & Kidnapping Ceiling:** Cumulative gyro/slip drift (**6B-1:** `25%`) & dark-box displacement (**6B-2:** `0%`) |
| **Layer 2.9:** `LandmarkMapCX` *(World-Anchored Cognitive Map)* | +12 ODEs: online 16-sector landmark imprinting + pairwise inter-landmark $SO(2)$ phase reset & $\mathbb{R}^2$ loop closure | Continuous gyro/slip drift (**6B-1:** `25% -> 100%`, `10x` lower err) & dark-box teleport + $\pm 80^\circ$ spin -> novel shortcut (**6B-2:** `0% -> 100%`) | Coherent cue-rotation spoofing (**6B-3:** `100%` follows rotated cues) & metric-only barrier blindness (reactive detour vs. **Layer-4** causal/topological graph planning) |
| **Layer 3:** `AnchoredBubble` *(Territory & Holdfast)* | Double-well outer perimeter ($R_{\text{bubble}} > R_{\text{body}}$) + substrate holdfast $g_{\text{sub}}$ under 1:1 Newton's 3rd Law | Fast shear plumes (`+83%` Net E), contested springs (`+53%` Net E), Maynard Smith prior residence (`100%`) | Bounded by Carpenter–MacMillen scarcity floor, multi-rival swamping ceiling, & Davies dual-resident deadlock |
