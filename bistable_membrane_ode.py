"""
Continuous Bistable Membrane & Fluidic Force-Logic Verifier
===========================================================
Tests which logical gates and sequential latches genuinely emerge from smooth,
overdamped double-well membrane mechanics and Poiseuille pore flow—with ZERO
discrete `if/else`, `min/max`, or boolean operators inside the physics ODEs.

Core Continuous Physics:
  1. Quartic double-well membrane elasticity:  dx/dt = x - x^3 + F_net
     (Saddle-node snap-through bifurcation at |F_crit| = 2 / (3 * sqrt(3)) ~= 0.3849)
  2. Smooth Boltzmann pore aperture:           g(x)  = 1 / (1 + exp(-beta * x))
  3. Chamber pressure conservation (RC flow):  C * dP/dt = sum(g_i * (P_in_i - P)) - g_leak * P
"""

import math

BETA = 8.0          # Smooth pore-opening steepness
G_LEAK = 0.05       # Passive downstream drain conductance
CAP = 0.25          # Fluidic chamber capacitance
BIAS = -0.55        # Monostable return-spring bias (< -F_crit so valve resets at P=0)
GAIN = 1.10         # Pressure-to-force coupling (BIAS + GAIN = +0.55 > +F_crit at P=1)
F_CRIT = 2.0 / (3.0 * math.sqrt(3.0))


def rk4_step(deriv, state, t, dt):
    k1 = deriv(state, t)
    s2 = [s + 0.5 * dt * k for s, k in zip(state, k1)]
    k2 = deriv(s2, t + 0.5 * dt)
    s3 = [s + 0.5 * dt * k for s, k in zip(state, k2)]
    k3 = deriv(s3, t + 0.5 * dt)
    s4 = [s + dt * k for s, k in zip(state, k3)]
    k4 = deriv(s4, t + dt)
    return [s + (dt / 6.0) * (a + 2.0 * b + 2.0 * c + d)
            for s, a, b, c, d in zip(state, k1, k2, k3, k4)]


def integrate(deriv, state0, t_end=18.0, dt=0.02):
    state, t = list(state0), 0.0
    steps = int(t_end / dt)
    for _ in range(steps):
        state = rk4_step(deriv, state, t, dt)
        t += dt
    return state


def pore_open(x):
    return 1.0 / (1.0 + math.exp(-BETA * x))


def pore_pinch(x):
    return 1.0 / (1.0 + math.exp(+BETA * x))


def test_hysteresis_loop():
    print(f"=== 1. LAYER 0 HYSTERESIS & NOISE IMMUNITY (Theoretical F_crit = +/-{F_CRIT:.4f}) ===")
    x = -1.0
    rem_up = rem_down = None
    # Sweep F smoothly from -0.70 -> +0.70 -> -0.70
    forces_up = [round(-0.70 + 0.05 * i, 2) for i in range(29)]
    forces_dn = list(reversed(forces_up))
    snap_up = snap_dn = None
    for f in forces_up:
        prev = x
        x = integrate(lambda s, _: [s[0] - s[0] ** 3 + f], [x], t_end=12.0)[0]
        if f == 0.0:
            rem_up = x
        if prev < 0.0 < x and snap_up is None:
            snap_up = f
    for f in forces_dn:
        prev = x
        x = integrate(lambda s, _: [s[0] - s[0] ** 3 + f], [x], t_end=12.0)[0]
        if f == 0.0:
            rem_down = x
        if prev > 0.0 > x and snap_dn is None:
            snap_dn = f
    # Sub-critical oscillatory noise test (+/-0.32 < F_crit) around F=0
    x_noisy = integrate(
        lambda s, t: [s[0] - s[0] ** 3 + 0.32 * math.sin(3.0 * t)], [-1.0], t_end=25.0
    )[0]
    print(f"  Ascending state at F=0.00 : x = {rem_up:+.4f} (snapped open around F = {snap_up:+.2f})")
    print(f"  Descending state at F=0.00: x = {rem_down:+.4f} (snapped shut around F = {snap_dn:+.2f})")
    print(f"  Sub-threshold noise (+/-0.32 sin): x = {x_noisy:+.4f} (stays locked in -1 basin)\n")


def eval_truth_table(name, expected_fn, sim_fn):
    print(f"  [{name}]")
    all_ok = True
    for a, b in [(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0)]:
        val = sim_fn(a, b)
        bit = 1 if val >= 0.5 else 0
        exp = expected_fn(int(a), int(b))
        mark = "PASS" if bit == exp else "FAIL"
        if bit != exp:
            all_ok = False
        print(f"    ({int(a)}, {int(b)}) -> analog={val:.3f} | bit={bit} (expected {exp}) [{mark}]")
    return all_ok


def test_gates_and_failures():
    print("=== 2. BROKEN NAIVE MAPPINGS (NEGATIVE CONTROLS) ===")
    # Naive 1: Static Pushing <-> Material Implication (!p || q)
    def sim_push(p, _q):
        def ode(s, _):
            x, p_out = s
            dx = x - x ** 3 + BIAS + GAIN * p
            dp = (pore_open(x) * (p - p_out) - G_LEAK * p_out) / CAP
            return [dx, dp]
        return integrate(ode, [-1.0, 0.0])[1]

    eval_truth_table("Naive Static Pushing vs. Material Implication (!p || q)",
                     lambda p, q: int((not p) or q), sim_push)

    # Naive 2: Passive Resisting ("without firing back", q_turgor fixed at 0) vs. IFF (p == q)
    def sim_passive_resist(p_ext, q_label):
        # Boundary tries to hold passively (0 active counter-pressure) even when q_label=1
        y = integrate(lambda s, _: [-1.0 * s[0] + 2.0 * (p_ext - 0.0)], [0.0])[0]
        return math.exp(-1.0 * y * y)

    eval_truth_table("Naive Passive Resisting (no counterforce) vs. IFF (p == q)",
                     lambda p, q: int(p == q), sim_passive_resist)

    # Naive 3: Unrectified open Y-pipe (no check valves) AND high-threshold differential valve
    def sim_leaky_or(p, q):
        # Both channels permanently open (g=1.0): inactive channel drains pressure backward!
        return integrate(lambda s, _: [((p - s[0]) + (q - s[0]) - G_LEAK * s[0]) / CAP], [0.0])[0]

    eval_truth_table("Unrectified Passive Y-Pipe (backflow leak) vs. Digital OR",
                     lambda p, q: int(p or q), sim_leaky_or)

    def sim_headloss_diff_or(p, q):
        # Differential drive (p - p_out) across a heavy bistable threshold self-throttles at ~0.16!
        def ode(st, _):
            xp, xq, p_out = st
            dxp = xp - xp ** 3 + BIAS + GAIN * (p - p_out)
            dxq = xq - xq ** 3 + BIAS + GAIN * (q - p_out)
            dp = (pore_open(xp) * (p - p_out) + pore_open(xq) * (q - p_out) - G_LEAK * p_out) / CAP
            return [dxp, dxq, dp]
        return integrate(ode, [-1.0, -1.0, 0.0], t_end=24.0)[2]

    eval_truth_table("Differential Bistable Valve (cracking-pressure head loss) vs. OR",
                     lambda p, q: int(p or q), sim_headloss_diff_or)
    print()

    print("=== 3. REPAIRED FORCE-MECHANICS GATES (CONTINUOUS ODEs) ===")
    # 1. Blocking -> INHIBIT (s && !p)
    def sim_inhibit(s_flux, p_block):
        def ode(st, _):
            x, p_out = st
            return [x - x ** 3 + BIAS + GAIN * p_block,
                    (pore_pinch(x) * (s_flux - p_out) - G_LEAK * p_out) / CAP]
        return integrate(ode, [-1.0, 0.0])[1]

    eval_truth_table("Blocking -> INHIBIT (s && !p) [tonic s=1 gives NOT !p]",
                     lambda s, p: int(s and (not p)), sim_inhibit)

    # 2. Gated Letting (Talmy Enablement) -> AND (s && g)
    def sim_gated_let(s_flux, g_open):
        def ode(st, _):
            x, p_out = st
            return [x - x ** 3 + BIAS + GAIN * g_open,
                    (pore_open(x) * (s_flux - p_out) - G_LEAK * p_out) / CAP]
        return integrate(ode, [-1.0, 0.0])[1]

    eval_truth_table("Gated Letting (Enablement) -> AND (s && g)",
                     lambda s, g: int(s and g), sim_gated_let)

    # 3. Pilot-Rectified Dual-Yield Merging (Preston-style ambient-referenced pores) -> OR (p || q)
    def sim_rectified_or(p, q):
        def ode(st, _):
            xp, xq, p_out = st
            # Upstream pressure actuates pilot membrane against ambient reference (zero head loss),
            # while closed inactive pore seals against backflow from p_out.
            dxp = xp - xp ** 3 + BIAS + GAIN * p
            dxq = xq - xq ** 3 + BIAS + GAIN * q
            dp = (pore_open(xp) * (p - p_out) + pore_open(xq) * (q - p_out) - G_LEAK * p_out) / CAP
            return [dxp, dxq, dp]
        return integrate(ode, [-1.0, -1.0, 0.0], t_end=24.0)[2]

    eval_truth_table("Pilot-Rectified Dual-Yield Merging -> OR (p || q)",
                     lambda p, q: int(p or q), sim_rectified_or)

    # 4. Dragging (Spring-Tethered Bistable Domains) -> AND (p && q)
    def sim_dragging_and(p, q):
        k_tether = 4.0  # Strong mechanical coupling: neither snaps without dragging the other
        def ode(st, _):
            x1, x2 = st
            dx1 = x1 - x1 ** 3 + BIAS + GAIN * p + k_tether * (x2 - x1)
            dx2 = x2 - x2 ** 3 + BIAS + GAIN * q + k_tether * (x1 - x2)
            return [dx1, dx2]
        x1_f, x2_f = integrate(ode, [-1.0, -1.0])
        return pore_open(0.5 * (x1_f + x2_f))

    eval_truth_table("Dragging (Tethered Bistable Domains) -> AND (p && q)",
                     lambda p, q: int(p and q), sim_dragging_and)

    # 5. Active Homeostatic Resisting (Load vs. Turgor) -> IFF / XNOR (p == q)
    def sim_active_resist(p_ext, q_turgor):
        y = integrate(lambda s, _: [-1.0 * s[0] + 2.0 * (p_ext - q_turgor)], [0.0])[0]
        return math.exp(-1.0 * y * y)  # Aligned bilayer channel stays intact near y=0

    eval_truth_table("Active Resisting (Load vs. Turgor Equilibrium) -> IFF (p == q)",
                     lambda p, q: int(p == q), sim_active_resist)
    print()


def test_chained_fsm_and_nor():
    print("=== 4. MULTI-STAGE COMPOSITION (UNIVERSAL NOR) & SEQUENTIAL SR-LATCH ===")
    # A. Two-stage coupled ODE: Pilot-Rectified OR chamber pressure drives Blocking INHIBIT (s=1) -> NOR
    def sim_chained_nor(p, q):
        def ode(st, _):
            xp, xq, p_mid, x_blk, p_out = st
            dxp = xp - xp ** 3 + BIAS + GAIN * p
            dxq = xq - xq ** 3 + BIAS + GAIN * q
            dp_mid = (pore_open(xp) * (p - p_mid) + pore_open(xq) * (q - p_mid) - G_LEAK * p_mid) / CAP
            dx_blk = x_blk - x_blk ** 3 + BIAS + GAIN * p_mid
            dp_out = (pore_pinch(x_blk) * (1.0 - p_out) - G_LEAK * p_out) / CAP
            return [dxp, dxq, dp_mid, dx_blk, dp_out]
        return integrate(ode, [-1.0, -1.0, 0.0, -1.0, 0.0], t_end=30.0)[4]

    eval_truth_table("Chained 2-Stage Universal NOR [OR -> Blocking(s=1)]",
                     lambda p, q: int(not (p or q)), sim_chained_nor)

    # B. Unbiased Bistable Latch (Pushing as Dynamical SET/RESET sealing a nutrient pore after toxin hit)
    state = [-1.0, 0.952]  # [m_latch, nutrient_flux_P_out] with tonic supply s=1.0
    phases = [
        ("Baseline (no toxin, shield open)",     0.0, 0.0),
        ("Transient Toxin Push (SET pulse)",     1.0, 0.0),
        ("Toxin Gone (hysteresis holds shield)", 0.0, 0.0),
        ("Homeostatic Counter-Push (RESET)",     0.0, 1.0),
        ("Post-Reset Recovery (shield open)",    0.0, 0.0),
    ]
    print("  [Sequential 'Smoke-Detector' Latch: Pushing = Dynamical SET / Counter-Push = RESET]")
    for label, p_set, p_rst in phases:
        def latch_ode(st, _):
            m, p_out = st
            dm = m - m ** 3 + 0.65 * (p_set - p_rst)  # Unbiased double-well (b = 0)
            dp = (pore_pinch(m) * (1.0 - p_out) - G_LEAK * p_out) / CAP
            return [dm, dp]
        state = integrate(latch_ode, state, t_end=28.0)
        print(f"    {label:<38} | set={int(p_set)}, rst={int(p_rst)} -> m={state[0]:+.3f}, flux={state[1]:.3f}")


if __name__ == "__main__":
    test_hysteresis_loop()
    test_gates_and_failures()
    test_chained_fsm_and_nor()
