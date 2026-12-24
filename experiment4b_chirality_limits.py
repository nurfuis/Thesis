"""
Experiment 4B: Geometric & Ecological Limits of Map-Free Chirality (`experiment4b_chirality_limits.py`)
=======================================================================================================
Finds the exact upper failure boundary of map-free Layer 2.5 (`TangentLatchCX`),
importing locked `D: StackedCX` and locked `E: TangentLatchCX` with ZERO edits
from `experiment4_detour_and_spatial_memory.py`, and testing them alongside
`G: VectorHomeCX` (Fan-Shaped Body 2D continuous vector path integration +
hysteretic central-place homing switch, STILL ZERO 2D obstacle grid map) across
three unseen failure-boundary traps (N = 20 seeds each):

  - Trap 4B-1 (Recurved G-Trap Spiral): An inward-curled G-chamber whose rear
    hook drops below the entrance line; rounding the inner hook clears local
    line-of-sight (`los_tox -> 0`) *inside* the chamber, testing whether 1-bit
    chiral wall-following enters a closed Pledge-trap limit cycle.
  - Trap 4B-2 (Silent-Nest Homing — Zero-Beacon Return): Agent detours outward
    around a boulder to a rich patch, feeds to satiation (E >= 0.88), and must
    return around the boulder to a completely silent home shelter at (0, 0).
  - Trap 4B-3 (Disappearing Cue + Intervening Ridge Detour): Food broadcasts
    for only 1.8s and goes silent *before* the agent reaches an intervening
    toxin ridge, requiring path-integrated target-vector compensation across
    a lateral detour.

STRICT ANTI-CHEAT INVARIANT:
  - Zero edits to `TangentLatchCX` or `StackedCX`.
  - Pure continuous RK4 ODEs; ZERO `if/else` or `min/max` inside controllers.
  - ONE single locked parameter set per agent across all 3 traps.
"""

import math
import random
import experiment4_detour_and_spatial_memory as E4
from layer1_vs_layer2_arena import (
    N_SEC, D_PHI, COS_PHI, SIN_PHI, R_BODY, MASS, DRAG_V, INERTIA, DRAG_W, F_MAX,
    K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG, TAU_P, BETA_P, B_SHIELD,
    ALPHA_TOX_P, ALPHA_CLR_P, W_RING, sigmoid,
)
from experiment4_detour_and_spatial_memory import (
    BaselineStackedAdapter, TangentLatchCX,
)


def smooth_pos_sqrt(z):
    # Smooth C^inf non-negative square root without min/max or branching
    pos = 0.5 * (z + math.sqrt(z * z + 0.04))
    return math.sqrt(pos)


class VectorHomeCX:
    """
    Agent G (Layer 2.5b — Chirality Detour + Fan-Shaped Body 2D Vector Memory):
      Extends TangentLatchCX with 6 continuous path-integration scalars (ZERO 2D grid map):
        - (hx, hy, th_h): Outbound displacement integrator (dhx = vx, dhy = vy)
        - (gx, gy): Remaining-target vector integrator (acquires visible target, subtracts v)
        - q_home: Bistable double-well Forage-vs-Home motivational latch (snaps to +1
          upon satiation E >= 0.88 and holds inbound homing mode via hysteresis).
    """
    name = "G: VectorHomeCX (PathInt)"

    def init_state(self):
        # 16 pores + 16 ring + [f_env, c_chir] + [hx, hy, th_h, gx, gy, q_home]
        return [-1.0] * N_SEC + [0.02] * N_SEC + [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0]

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, vx, vy):
        m = ctrl[0:N_SEC]
        r = ctrl[N_SEC:2 * N_SEC]
        f_env = ctrl[2 * N_SEC]
        c_chir = ctrl[2 * N_SEC + 1]
        hx, hy, th_h, gx, gy, q_home = ctrl[2 * N_SEC + 2:]

        ct_h, st_h = math.cos(th_h), math.sin(th_h)

        # Layer-1 bistable pore shields (identical to StackedCX & TangentLatchCX)
        pore_hunger = sigmoid(12.0 * (0.82 - energy))
        sat_close = 0.75 * sigmoid(15.0 * (energy - 0.90))
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + sat_close + ALPHA_TOX_P * s_tox[i]
               - ALPHA_CLR_P * pore_hunger * s_food[i]) / TAU_P for i in range(N_SEC)]

        # Bistable Forage (-1) vs. Inbound Homing (+1) motivational latch
        dq_home = ((q_home - q_home ** 3) - 0.08
                   + 1.85 * sigmoid(15.0 * (energy - 0.88))
                   - 1.85 * sigmoid(15.0 * (0.45 - energy))) / 0.20
        home_mode = sigmoid(5.5 * q_home)

        # Fan-Shaped Body target-vector acquisition (when cue visible) & -v path integration
        mean_sf_ext = sum(s_food) / N_SEC
        psi_vis = sigmoid(18.0 * (mean_sf_ext - 0.055))

        uf_x = uf_y = 0.0
        for i in range(N_SEC):
            nx_i = ct_h * COS_PHI[i] - st_h * SIN_PHI[i]
            ny_i = st_h * COS_PHI[i] + ct_h * SIN_PHI[i]
            uf_x += s_food[i] * nx_i
            uf_y += s_food[i] * ny_i
        uf_norm = math.sqrt(uf_x * uf_x + uf_y * uf_y + 1e-4)

        # Smooth range estimate from inverse-square sensory intensity
        r_est = 5.0 * smooth_pos_sqrt(0.76 / (0.025 + mean_sf_ext) - 1.0)
        g_est_x = r_est * (uf_x / uf_norm)
        g_est_y = r_est * (uf_y / uf_norm)

        dgx = 3.8 * psi_vis * (g_est_x - gx) - vx
        dgy = 3.8 * psi_vis * (g_est_y - gy) - vy

        # Project remembered target vector g and home vector -h onto 16 body sectors
        g_norm = math.sqrt(gx * gx + gy * gy + 0.01)
        h_norm = math.sqrt(hx * hx + hy * hy + 0.01)
        g_amp = 0.85 * math.tanh(0.8 * g_norm)
        h_amp = 0.95 * math.tanh(0.7 * h_norm)

        s_goal = [0.0] * N_SEC
        for i in range(N_SEC):
            nx_i = ct_h * COS_PHI[i] - st_h * SIN_PHI[i]
            ny_i = st_h * COS_PHI[i] + ct_h * SIN_PHI[i]
            inc_g = 0.5 * (1.0 + (nx_i * gx + ny_i * gy) / g_norm)
            inc_h = 0.5 * (1.0 + (nx_i * (-hx) + ny_i * (-hy)) / h_norm)
            s_forage_i = s_food[i] + (1.0 - psi_vis) * g_amp * inc_g
            s_goal[i] = (1.0 - home_mode) * s_forage_i + home_mode * (h_amp * inc_h)

        starve_mod = sigmoid(10.0 * (0.38 - energy))
        w_food_forage = 0.75 + 3.60 * starve_mod
        w_goal = (1.0 - home_mode) * w_food_forage + home_mode * 2.15
        w_tox_ring = 2.35
        w_recoil = 3.80 * (1.0 - 0.75 * starve_mod * (1.0 - home_mode))

        r_sum = 0.25 + sum(r)
        att_goal = sum(r[i] * s_goal[i] for i in range(N_SEC)) / r_sum
        att_tox = sum(r[i] * s_tox[i] for i in range(N_SEC)) / r_sum
        g_vigor = sigmoid(6.0 * (0.28 + w_goal * att_goal - 2.45 * att_tox))

        # Identical line-of-sight chiral frustration logic, evaluated on unified `s_goal`
        mean_sg = sum(s_goal) / N_SEC
        sg_sum = 0.10 + sum(s_goal)
        los_tox = sum(s_goal[i] * s_tox[i] for i in range(N_SEC)) / sg_sum
        motive = (1.0 - home_mode) * sigmoid(12.0 * (0.68 - energy)) + home_mode
        goal_near = sigmoid(12.0 * (mean_sg - 0.08))
        los_blocked = sigmoid(8.0 * (los_tox - 0.36))
        not_crossing = 1.0 - starve_mod * (1.0 - home_mode)
        frust = motive * goal_near * los_blocked * not_crossing

        df_env = (-f_env + frust) / 0.50
        f_gate = sigmoid(10.0 * (f_env - 0.08))

        tox_l = sum(s_goal[i] * (s_tox[(i + 2) % N_SEC] + s_tox[(i + 3) % N_SEC]) for i in range(N_SEC)) / sg_sum
        tox_r = sum(s_goal[i] * (s_tox[(i - 2) % N_SEC] + s_tox[(i - 3) % N_SEC]) for i in range(N_SEC)) / sg_sum
        f_asym = 1.50 * (tox_r - tox_l)

        dc_chir = (f_gate * ((c_chir - c_chir ** 3) + 0.85 * f_asym)
                   - 0.45 * (1.0 - f_gate) * c_chir) / 0.18
        chi = math.tanh(3.5 * c_chir)

        dr = []
        tau_r = 0.32
        for i in range(N_SEC):
            rec = sum(W_RING[i][j] * r[j] for j in range(N_SEC))
            tan_ring = 0.95 * f_gate * chi * (s_tox[(i - 4) % N_SEC] - s_tox[(i + 4) % N_SEC])
            val_in = w_goal * s_goal[i] - w_tox_ring * (1.0 - 0.45 * f_gate) * s_tox[i] + tan_ring
            advect = (omega / (2.0 * D_PHI)) * (r[(i + 1) % N_SEC] - r[(i - 1) % N_SEC])
            dr.append((-r[i] + sigmoid(5.0 * (rec - 0.45 + val_in))) / tau_r + advect)

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        tan_gain = 5.6 * f_gate * chi
        eff_recoil = w_recoil * (1.0 - 0.50 * f_gate)
        drive = [
            2.6 * g_vigor * r[i] - eff_recoil * s_tox[i]
            + tan_gain * (s_tox[(i - 4) % N_SEC] - s_tox[(i + 4) % N_SEC])
            for i in range(N_SEC)
        ]
        extra_cost = 0.0006 * f_gate * (chi * chi) + 0.0004
        return (dm + dr + [df_env, c_chir_d := dc_chir, vx, vy, omega, dgx, dgy, dq_home],
                pores, drive, extra_cost)


# ==============================================================================
# Three Unseen Chirality Failure-Boundary Traps (4B-1, 4B-2, 4B-3)
# ==============================================================================

def make_trap(trap_key):
    if trap_key == "4B1_recurved_g_trap":
        # Start entering lower-left mouth (0.0, -0.85); food outside at (6.0, 0.0).
        # Angled back wall cues CCW (+y) climb -> top roof (-x) -> inner drop-hook (-y)
        # whose tip at (-0.25, +0.15) releases line-of-sight *inside* the chamber!
        start_xy = (0.0, -0.85)
        e0, t_max = 0.58, 26.0
        foods = [(6.0, 0.0, 1.40)]
        g_pts = [
            (3.00, -1.80), (3.09, -0.96), (3.18, -0.12), (3.27, +0.72), (3.35, +1.55),
            (2.70, +1.65), (2.00, +1.65), (1.30, +1.65), (0.60, +1.65), (-0.10, +1.65),
            (-0.70, +1.50), (-0.75, +0.85), (-0.65, +0.20), (-0.15, +0.15),
        ]

        def fields(x, y, _t):
            prod_clear = 1.0
            for wx, wy in g_pts:
                d2 = (x - wx) ** 2 + (y - wy) ** 2
                prod_clear *= (1.0 - 0.95 * math.exp(-d2 / (0.62 ** 2)))
            return 1.0, 2.85 * (1.0 - prod_clear)

        return start_xy, e0, t_max, foods, fields

    if trap_key == "4B2_silent_nest_homing":
        # Start at silent home shelter (0.0, 0.0); detour around boulder to (4.8, +1.6),
        # feed until satiated (E >= 0.88), then return to silent nest (0.0, 0.0)!
        start_xy = (0.0, 0.0)
        e0, t_max = 0.56, 26.0
        foods = [(4.8, +1.6, 1.55)]
        boulder = [(2.30, +0.35), (2.30, +1.05), (2.30, +1.75)]

        def fields(x, y, _t):
            prod_clear = 1.0
            for wx, wy in boulder:
                d2 = (x - wx) ** 2 + (y - wy) ** 2
                prod_clear *= (1.0 - 0.95 * math.exp(-d2 / (0.62 ** 2)))
            return 1.0, 2.85 * (1.0 - prod_clear)

        return start_xy, e0, t_max, foods, fields

    if trap_key == "4B3_disappearing_cue_detour":
        # Food at (5.6, 0.0) broadcasts ONLY for t <= 1.8s, going silent before the
        # agent reaches the intervening vertical toxin ridge at x = 2.65!
        start_xy = (0.0, 0.0)
        e0, t_max = 0.56, 24.0
        foods = [(5.6, 0.0, 1.50)]
        ridge = [(2.65, -1.75), (2.65, -1.10), (2.65, -0.45), (2.65, +0.20), (2.65, +0.85)]

        def fields(x, y, t):
            occ = 1.0 - 0.998 * sigmoid(12.0 * (t - 1.8))
            prod_clear = 1.0
            for wx, wy in ridge:
                d2 = (x - wx) ** 2 + (y - wy) ** 2
                prod_clear *= (1.0 - 0.95 * math.exp(-d2 / (0.62 ** 2)))
            return occ, 2.85 * (1.0 - prod_clear)

        return start_xy, e0, t_max, foods, fields

    raise ValueError(trap_key)


def run_trap_trial(agent, trap_key, seed, dt=0.035):
    (sx0, sy0), e0, t_max, foods, fields_fn = make_trap(trap_key)
    key_id = sum((idx + 1) * ord(ch) for idx, ch in enumerate(trap_key))
    rng = random.Random(180000 + key_id + seed * 41)

    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    # Note: for VectorHomeCX, (hx, hy) integrates displacement from start_xy (the home nest!)
    state = [sx0, sy0, 0.0, 0.0, 0.0, 0.0, e0, 0.0] + agent.init_state()

    def full_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm = st[0:8]
        ctrl = st[8:]
        ct, st_sin = math.cos(th), math.sin(th)
        occ_global, _ = fields_fn(bx, by, t)

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny

            _, amb_tox = fields_fn(px, py, t)
            _, amb_ahead = fields_fn(px + 0.45 * nx, py + 0.45 * ny, t)

            sf = nc = 0.0
            for qx, qy, f_amp in foods:
                dx, dy = qx - px, qy - py
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                sf += (f_amp / (1.0 + r2 / 25.0)) * inc
                nc += (f_amp / 1.15) * math.exp(-r2 / (1.15 ** 2))

            s_food[i] = occ_global * sf + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = 0.5 * amb_tox + 0.65 * amb_ahead + 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i] = nc
            t_cont[i] = amb_tox

        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om, en, vx, vy
        )

        dx_thr = dy_thr = 0.0
        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            dx_thr += drive[i] * nx
            dy_thr += drive[i] * ny

        sc = F_MAX / math.sqrt(1.0 + dx_thr * dx_thr + dy_thr * dy_thr)
        fx_thr, fy_thr = dx_thr * sc, dy_thr * sc

        dvx = (-DRAG_V * vx + fx_thr) / MASS
        dvy = (-DRAG_V * vy + fy_thr) / MASS
        dom = (-DRAG_W * om) / INERTIA

        uptake = sum(pores[i] * n_cont[i] for i in range(N_SEC)) / N_SEC
        poison = sum(pores[i] * t_cont[i] for i in range(N_SEC)) / N_SEC
        f_mag2 = (fx_thr * fx_thr + fy_thr * fy_thr) / (F_MAX * F_MAX)

        d_en = K_EAT * uptake * (1.0 - en) - C_BASAL - C_MOVE * f_mag2 - extra_cost - K_TOX_E * poison
        d_dmg = K_DMG * poison
        return [vx, vy, dvx, dvy, om, dom, d_en, d_dmg] + d_ctrl

    t = 0.0
    steps = int(t_max / dt)
    alive = True
    food_time = None
    satiated = False
    nest_return_time = None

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

        bx, by, _, _, _, _, en, dmg = state[0:8]
        if en <= 0.0 or dmg >= 1.0:
            alive = False
            break

        if food_time is None:
            for qx, qy, _amp in foods:
                if math.hypot(bx - qx, by - qy) <= 1.05:
                    food_time = t
                    break

        if en >= 0.88:
            satiated = True

        if satiated and nest_return_time is None:
            if math.hypot(bx - sx0, by - sy0) <= 1.10:
                nest_return_time = t

    return {
        "alive": alive,
        "food_reached": alive and (food_time is not None),
        "food_time": food_time,
        "satiated": alive and satiated,
        "returned_home": alive and (nest_return_time is not None),
        "return_time": nest_return_time,
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


def main():
    agents = [BaselineStackedAdapter(), TangentLatchCX(), VectorHomeCX()]
    traps = [
        ("4B1_recurved_g_trap",         "Trap 4B-1: Recurved G-Trap Spiral (Topological Pledge-Loop Limit)"),
        ("4B2_silent_nest_homing",      "Trap 4B-2: Silent-Nest Homing (Outward Detour -> Satiate -> Silent Return)"),
        ("4B3_disappearing_cue_detour", "Trap 4B-3: Disappearing Cue + Ridge Detour (1.8s Broadcast -> Silent Wall)"),
    ]
    n_seeds = 20
    print(f"EXPERIMENT 4B: CHIRALITY FAILURE BOUNDARIES & VECTOR PATH INTEGRATION")
    print(f"  Importing locked StackedCX & TangentLatchCX zero-edit from {E4.__name__}.py\n")

    for t_key, t_title in traps:
        print(f"=== {t_title} ===")
        if t_key == "4B2_silent_nest_homing":
            print(f"  {'Agent':<26} | {'Survive':>8} | {'Fed>=.88':>8} | {'HomeRet%':>8} | {'Mean Dmg':>8} | {'End E':>7} | {'RoundTrip':>11}")
            print("  " + "-" * 92)
            for ag in agents:
                res = [run_trap_trial(ag, t_key, s) for s in range(n_seeds)]
                surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
                fed = 100.0 * sum(1 for r in res if r["satiated"]) / n_seeds
                ret = 100.0 * sum(1 for r in res if r["returned_home"]) / n_seeds
                dmg = sum(r["damage"] for r in res) / n_seeds
                end_e = sum(r["energy"] for r in res) / n_seeds
                rtimes = [r["return_time"] for r in res if r["returned_home"]]
                rt_str = f"{sum(rtimes) / len(rtimes):6.2f} s" if rtimes else "    --  "
                print(f"  {ag.name:<26} | {surv:6.1f}%  | {fed:6.1f}%  | {ret:6.1f}%  | {dmg:8.3f} | {end_e:7.3f} | {rt_str:>11}")
        else:
            print(f"  {'Agent':<26} | {'Survive':>8} | {'Food%':>7} | {'Mean Dmg':>8} | {'End E':>7} | {'Time-to-Goal':>12}")
            print("  " + "-" * 84)
            for ag in agents:
                res = [run_trap_trial(ag, t_key, s) for s in range(n_seeds)]
                surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
                food = 100.0 * sum(1 for r in res if r["food_reached"]) / n_seeds
                dmg = sum(r["damage"] for r in res) / n_seeds
                end_e = sum(r["energy"] for r in res) / n_seeds
                times = [r["food_time"] for r in res if r["food_reached"]]
                t_str = f"{sum(times) / len(times):6.2f} s" if times else "    --  "
                print(f"  {ag.name:<26} | {surv:6.1f}%  | {food:5.1f}%  | {dmg:8.3f} | {end_e:7.3f} | {t_str:>12}")
        print()


if __name__ == "__main__":
    main()
