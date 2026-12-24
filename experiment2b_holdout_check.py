"""
Experiment 2B Zero-Edit Out-of-Distribution Holdout Check
=========================================================
Imports the exact locked 4 agent controllers (A-D) and shared physical body
constants directly from `layer1_vs_layer2_arena.py` WITHOUT modifying a single
parameter or line of controller code, and evaluates them across 3 unseen
out-of-distribution holdout arenas (20 deterministic seeds each):

  - Holdout H1 (Asymmetric Corridor): Two unequal food targets separated by an
    angled toxin ridge + brief 3s sensory occlusion.
  - Holdout H2 (Drifting Target + Cross-Current): Moving food source under
    continuous rotational shear and opposing cross-flow.
  - Holdout H3 (Mid-Range Energy Ambiguity, E0 = 0.50): Mild vertical toxin
    barrier at intermediate initial hunger to test smooth dynamic transition
    vs. limit-cycle oscillation or boundary trapping.
"""

import math
import random
import layer1_vs_layer2_arena as L12

from layer1_vs_layer2_arena import (
    N_SEC, COS_PHI, SIN_PHI, R_BODY, MASS, DRAG_V, INERTIA, DRAG_W, F_MAX,
    K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG, sigmoid,
    LinearMembrane, HystereticMembrane, CentralComplex, StackedCentralComplex,
)


def make_holdout(h_key):
    """Returns (e0, foods_fn, fields_fn) for unseen holdout arenas."""
    if h_key == "H1_asymmetric_corridor":
        e0 = 0.50
        # Angled toxin ridge running obliquely from (1.9, -0.3) to (4.3, +1.0)
        ridge = [
            (1.90, -0.30, 1.35, 0.82),
            (2.70, +0.13, 1.35, 0.82),
            (3.50, +0.56, 1.35, 0.82),
            (4.30, +1.00, 1.25, 0.82),
        ]

        def foods_fn(_t):
            # Rich upper-corridor target (amp 1.35) vs. leaner lower target (amp 0.72)
            return [(5.8, +2.6, 1.35), (5.2, -3.0, 0.72)]

        def fields(_x, _y, t):
            # Brief 3.0s occlusion across t in [2.2, 5.2] during ridge bypass
            occ = 1.0 - 0.96 * sigmoid(8.0 * (t - 2.2)) * sigmoid(8.0 * (5.2 - t))
            return occ, 0.0, ridge, (0.0, 0.0, 0.0)

        return e0, foods_fn, fields

    if h_key == "H2_drifting_target_shear":
        e0 = 0.52

        def foods_fn(t):
            # Smoothly drifting target sweeping across y in [-2.0, +3.1]
            return [(5.0 + 0.08 * t, -2.0 + 0.32 * t, 1.20)]

        def fields(_x, _y, t):
            # Opposing cross-current + continuous rotational shear
            torque = 0.55 + 0.35 * math.sin(1.1 * t)
            return 1.0, 0.0, [], (-0.10, -0.22, torque)

        return e0, foods_fn, fields

    if h_key == "H3_mid_energy_ambiguity":
        e0 = 0.50  # Ambiguous intermediate energy between 3A (0.85) and 3B (0.20)

        def foods_fn(_t):
            return [(5.5, 0.0, 1.15)]

        def fields(x, _y, _t):
            band = 0.76 * math.exp(-((x - 2.5) / 0.65) ** 2)
            return 1.0, band, [], (0.0, 0.0, 0.0)

        return e0, foods_fn, fields

    raise ValueError(h_key)


def run_holdout_trial(agent, h_key, seed, t_max=16.0, dt=0.03):
    e0, foods_fn, fields_fn = make_holdout(h_key)
    key_id = sum((idx + 1) * ord(ch) for idx, ch in enumerate(h_key))
    rng = random.Random(25000 + key_id + seed * 41)

    ph_f = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(2)] for _ in range(N_SEC)]
    ph_t = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(2)] for _ in range(N_SEC)]

    state = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, e0, 0.0] + agent.init_state()

    def full_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm = st[0:8]
        ctrl = st[8:]
        ct, st_sin = math.cos(th), math.sin(th)

        foods = foods_fn(t)
        occ_global, _, haz_list, (fx_ext, fy_ext, tau_ext) = fields_fn(bx, by, t)

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px = bx + R_BODY * nx
            py = by + R_BODY * ny

            _, amb_tox, _, _ = fields_fn(px, py, t)
            _, amb_ahead, _, _ = fields_fn(px + 0.45 * nx, py + 0.45 * ny, t)

            sf = 0.0
            nc = 0.0
            for qx, qy, f_amp in foods:
                dx, dy = qx - px, qy - py
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                sf += (f_amp / (1.0 + r2 / 25.0)) * inc
                nc += (f_amp / 1.15) * math.exp(-r2 / (1.15 ** 2))

            tc = amb_tox
            stx = 0.5 * amb_tox + 0.65 * amb_ahead
            for hx, hy, h_amp, h_rad in haz_list:
                dx, dy = hx - px, hy - py
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                tc += h_amp * math.exp(-r2 / (h_rad ** 2))
                stx += h_amp * (1.1 / (1.0 + r2 / (1.55 ** 2))) * inc

            nf = 0.018 * (math.sin(3.1 * t + ph_f[i][0]) + math.sin(5.7 * t + ph_f[i][1]))
            nt = 0.018 * (math.sin(2.9 * t + ph_t[i][0]) + math.sin(6.3 * t + ph_t[i][1]))

            s_food[i] = occ_global * sf + nf
            s_tox[i] = stx + nt
            n_cont[i] = nc
            t_cont[i] = tc

        d_ctrl, pores, drive = agent.deriv_and_act(ctrl, s_food, s_tox, om, en)

        dx_thrust = 0.0
        dy_thrust = 0.0
        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            dx_thrust += drive[i] * nx
            dy_thrust += drive[i] * ny

        norm_scale = F_MAX / math.sqrt(1.0 + dx_thrust * dx_thrust + dy_thrust * dy_thrust)
        fx_thr = dx_thrust * norm_scale
        fy_thr = dy_thrust * norm_scale

        dvx = (-DRAG_V * vx + fx_thr + fx_ext) / MASS
        dvy = (-DRAG_V * vy + fy_thr + fy_ext) / MASS
        dom = (-DRAG_W * om + tau_ext) / INERTIA

        uptake = sum(pores[i] * n_cont[i] for i in range(N_SEC)) / N_SEC
        poison = sum(pores[i] * t_cont[i] for i in range(N_SEC)) / N_SEC
        f_mag2 = (fx_thr * fx_thr + fy_thr * fy_thr) / (F_MAX * F_MAX)

        d_en = K_EAT * uptake * (1.0 - en) - C_BASAL - C_MOVE * f_mag2 - K_TOX_E * poison
        d_dmg = K_DMG * poison
        return [vx, vy, dvx, dvy, om, dom, d_en, d_dmg] + d_ctrl

    t = 0.0
    steps = int(t_max / dt)
    alive = True
    goal_time = None
    which_goal = None
    vx_flips = 0
    prev_vx = 0.0

    for _ in range(steps):
        k1 = full_ode(state, t)
        s2 = [s + 0.5 * dt * k for s, k in zip(state, k1)]
        k2 = full_ode(s2, t + 0.5 * dt)
        s3 = [s + 0.5 * dt * k for s, k in zip(state, k2)]
        k3 = full_ode(s3, t + 0.5 * dt)
        s4 = [s + dt * k for s, k in zip(state, k3)]
        k4 = full_ode(s4, t + dt)
        state = [s + (dt / 6.0) * (a + 2.0 * b + 2.0 * c + d)
                 for s, a, b, c, d in zip(state, k1, k2, k3, k4)]
        t += dt

        bx, by, vx, _, _, _, en, dmg = state[0:8]
        if 0.6 <= bx <= 2.8 and abs(vx) > 0.03:
            if prev_vx * vx < 0.0:
                vx_flips += 1
            prev_vx = vx

        if en <= 0.0 or dmg >= 1.0:
            alive = False
            break

        if goal_time is None:
            for idx, (qx, qy, _amp) in enumerate(foods_fn(t)):
                if math.hypot(bx - qx, by - qy) <= 1.05:
                    goal_time = t
                    which_goal = idx
                    break

    return {
        "alive": alive,
        "reached": alive and (goal_time is not None),
        "goal_time": goal_time,
        "which_goal": which_goal,
        "damage": state[7],
        "energy": max(0.0, state[6]),
        "vx_flips": vx_flips,
    }


def main():
    agents = [LinearMembrane(), HystereticMembrane(), CentralComplex(), StackedCentralComplex()]
    holdouts = [
        ("H1_asymmetric_corridor",   "Holdout H1: Asymmetric Corridor (Unequal Foods + Angled Ridge + 3s Blackout)"),
        ("H2_drifting_target_shear", "Holdout H2: Drifting Food Target + Continuous Rotational Shear & Cross-Flow"),
        ("H3_mid_energy_ambiguity",  "Holdout H3: Mid-Range Energy Ambiguity (E0=0.50 at Mild Toxin Barrier)"),
    ]
    n_seeds = 20
    print(f"ZERO-EDIT HOLDOUT CHECK (importing locked controllers directly from {L12.__name__}.py)\n")
    for h_key, h_title in holdouts:
        print(f"=== {h_title} ===")
        print(f"  {'Agent':<24} | {'Survive':>8} | {'Food%':>7} | {'Mean Dmg':>8} | {'End E':>7} | {'Time-to-Goal':>12} | {'Extra Diagnostic'}")
        print("  " + "-" * 102)
        for ag in agents:
            res = [run_holdout_trial(ag, h_key, s) for s in range(n_seeds)]
            surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
            food = 100.0 * sum(1 for r in res if r["reached"]) / n_seeds
            dmg = sum(r["damage"] for r in res) / n_seeds
            end_e = sum(r["energy"] for r in res) / n_seeds
            times = [r["goal_time"] for r in res if r["reached"]]
            t_str = f"{sum(times) / len(times):6.2f} s" if times else "    --  "
            if h_key == "H1_asymmetric_corridor":
                hi = sum(1 for r in res if r["reached"] and r["which_goal"] == 0)
                lo = sum(1 for r in res if r["reached"] and r["which_goal"] == 1)
                extra = f"Rich={hi}/{n_seeds}, Lean={lo}/{n_seeds}"
            elif h_key == "H3_mid_energy_ambiguity":
                flips = sum(r["vx_flips"] for r in res) / n_seeds
                extra = f"Mean Vx flips={flips:.2f}"
            else:
                extra = "Moving target pursuit"
            print(f"  {ag.name:<24} | {surv:6.1f}%  | {food:5.1f}%  | {dmg:8.3f} | {end_e:7.3f} | {t_str:>12} | {extra}")
        print()


if __name__ == "__main__":
    main()
