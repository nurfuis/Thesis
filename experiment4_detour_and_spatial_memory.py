"""
Experiment 4: Breaking the Non-Convex Detour Ceiling (`experiment4_detour_and_spatial_memory.py`)
=================================================================================================
Tests the minimal continuous dynamical mechanism above Layer 2 needed to solve
non-convex obstacles (Holdout H1's angled box-canyon, a deep U-canyon cul-de-sac,
and an alternating double-baffle S-maze) without breaking open-field valence
trade-offs:

  - Agent D (`StackedCX` — Locked Layer-2 Baseline): Imported unmodified from
    `layer1_vs_layer2_arena.py`.
  - Agent E (`TangentLatchCX` — Layer 2.5 Embodied Frustration-Chirality Detour):
    Adds ONE double-well chirality latch `c` (plus smooth frustration envelope `f`)
    with ZERO spatial map or coordinates; frontal frustration rotates local wall
    sensing by +/-90 deg for persistent wall-following.
  - Agent F (`PlaceTraceCX` — Layer 2 + Continuous Spatial Aversion Trace):
    Path-integrates velocity `(vx, vy)` into an internal `(x_hat, y_hat)` estimate
    over a 7x5 continuous Gaussian place-cell array `w_k(t)` that slowly records
    where frontal frustration occurred, flooding probed dead-ends with repulsive
    spatial valence.

STRICT ANTI-CHEAT INVARIANT:
  - Pure continuous RK4 ODEs; ZERO `if/else`, `min/max`, `A*`, or discrete
    waypoint logic inside any agent controller.
  - ONE single locked parameter set per agent across ALL arenas (4A-4D).
"""

import math
import random
from layer1_vs_layer2_arena import (
    N_SEC, D_PHI, COS_PHI, SIN_PHI, R_BODY, MASS, DRAG_V, INERTIA, DRAG_W, F_MAX,
    K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG, TAU_P, BETA_P, B_SHIELD,
    ALPHA_TOX_P, ALPHA_CLR_P, W_RING, sigmoid, StackedCentralComplex,
)

# 9 x 7 separable Gaussian place-cell lattice for PlaceTraceCX (K = 63 cells, sigma = 0.72)
GRID_X = [-0.5, 0.4, 1.3, 2.2, 3.1, 4.0, 4.9, 5.8, 6.7]
GRID_Y = [-3.3, -2.2, -1.1, 0.0, +1.1, +2.2, +3.3]
NX_G = len(GRID_X)
NY_G = len(GRID_Y)
N_PLACE = NX_G * NY_G
INV_SIG2 = 1.0 / (0.72 ** 2)


class BaselineStackedAdapter:
    """Wraps unmodified `StackedCentralComplex` with velocity hook signature."""
    name = "D: StackedCX (Locked L2)"

    def __init__(self):
        self.core = StackedCentralComplex()

    def init_state(self):
        return self.core.init_state()

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, _vx, _vy):
        d_c, pores, drv = self.core.deriv_and_act(ctrl, s_food, s_tox, omega, energy)
        return d_c, pores, drv, 0.0


class TangentLatchCX:
    """
    Agent E (Layer 2.5 — Embodied Frustration-Chirality Wall-Following, Zero Map):
      - Core 32-variable StackedCX + smooth frustration envelope `f_env` +
        bistable double-well chirality latch `c_chir` (+1 => CCW, -1 => CW).
    """
    name = "E: TangentLatchCX (L2.5)"

    def init_state(self):
        return [-1.0] * N_SEC + [0.02] * N_SEC + [0.0, 0.0]

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, _vx, _vy):
        m = ctrl[0:N_SEC]
        r = ctrl[N_SEC:2 * N_SEC]
        f_env = ctrl[2 * N_SEC]
        c_chir = ctrl[2 * N_SEC + 1]

        # Identical Layer-1 pore latch + starvation weights as StackedCX
        pore_hunger = sigmoid(12.0 * (0.82 - energy))
        sat_close = 0.75 * sigmoid(15.0 * (energy - 0.90))
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + sat_close + ALPHA_TOX_P * s_tox[i]
               - ALPHA_CLR_P * pore_hunger * s_food[i]) / TAU_P for i in range(N_SEC)]

        starve_mod = sigmoid(10.0 * (0.38 - energy))
        w_food = 0.75 + 3.60 * starve_mod
        w_tox_ring = 2.35
        w_recoil = 3.80 * (1.0 - 0.75 * starve_mod)

        r_sum = 0.25 + sum(r)
        att_food = sum(r[i] * s_food[i] for i in range(N_SEC)) / r_sum
        att_tox = sum(r[i] * s_tox[i] for i in range(N_SEC)) / r_sum
        g_vigor = sigmoid(6.0 * (0.28 + w_food * att_food - 2.45 * att_tox))

        # Continuous line-of-sight frustration: hungry + food sensed + toxin angularly
        # overlaps food bearing (`los_tox`) AND forward progress (`g_vigor * att_food`) is stalled.
        # As soon as the agent rounds the corner so food and wall separate in angle,
        # `los_tox` drops and wall-following releases cleanly onto the target!
        mean_sf = sum(s_food) / N_SEC
        sf_sum = 0.10 + sum(s_food)
        los_tox = sum(s_food[i] * s_tox[i] for i in range(N_SEC)) / sf_sum
        need = sigmoid(12.0 * (0.68 - energy))
        food_near = sigmoid(12.0 * (mean_sf - 0.08))
        los_blocked = sigmoid(8.0 * (los_tox - 0.36))
        not_crossing = 1.0 - starve_mod
        frust = need * food_near * los_blocked * not_crossing

        df_env = (-f_env + frust) / 0.50
        f_gate = sigmoid(10.0 * (f_env - 0.08))

        # Flank asymmetry around sensed food vector cues initial chirality (+/-1)
        tox_l = sum(s_food[i] * (s_tox[(i + 2) % N_SEC] + s_tox[(i + 3) % N_SEC]) for i in range(N_SEC)) / sf_sum
        tox_r = sum(s_food[i] * (s_tox[(i - 2) % N_SEC] + s_tox[(i - 3) % N_SEC]) for i in range(N_SEC)) / sf_sum
        f_asym = 1.50 * (tox_r - tox_l)

        # Quartic double-well chirality latch when frustrated; smooth decay once corner clears
        dc_chir = (f_gate * ((c_chir - c_chir ** 3) + 0.85 * f_asym)
                   - 0.45 * (1.0 - f_gate) * c_chir) / 0.18
        chi = math.tanh(3.5 * c_chir)

        dr = []
        tau_r = 0.32
        for i in range(N_SEC):
            rec = sum(W_RING[i][j] * r[j] for j in range(N_SEC))
            tan_ring = 0.95 * f_gate * chi * (s_tox[(i - 4) % N_SEC] - s_tox[(i + 4) % N_SEC])
            val_in = w_food * s_food[i] - w_tox_ring * (1.0 - 0.45 * f_gate) * s_tox[i] + tan_ring
            advect = (omega / (2.0 * D_PHI)) * (r[(i + 1) % N_SEC] - r[(i - 1) % N_SEC])
            dr.append((-r[i] + sigmoid(5.0 * (rec - 0.45 + val_in))) / tau_r + advect)

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        # +/-90 deg rotation (i-4 vs i+4) of local sensed wall normal yields wall-contouring
        tan_gain = 5.6 * f_gate * chi
        eff_recoil = w_recoil * (1.0 - 0.50 * f_gate)
        drive = [
            2.6 * g_vigor * r[i] - eff_recoil * s_tox[i]
            + tan_gain * (s_tox[(i - 4) % N_SEC] - s_tox[(i + 4) % N_SEC])
            for i in range(N_SEC)
        ]
        extra_cost = 0.0006 * f_gate * (chi * chi)
        return dm + dr + [df_env, dc_chir], pores, drive, extra_cost


class PlaceTraceCX:
    """
    Agent F (Layer 2 + Continuous Path-Integrated Spatial Aversion Trace):
      - Core 32-variable StackedCX + internal path-integrated `(x_hat, y_hat)` +
        35 continuous Gaussian place-cell aversion weights `w_k(t)`.
    """
    name = "F: PlaceTraceCX (Map)"

    def init_state(self):
        return [-1.0] * N_SEC + [0.02] * N_SEC + [0.0, 0.0, 0.0] + [0.0] * N_PLACE

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, vx, vy):
        m = ctrl[0:N_SEC]
        r = ctrl[N_SEC:2 * N_SEC]
        xh = ctrl[2 * N_SEC]
        yh = ctrl[2 * N_SEC + 1]
        th_h = ctrl[2 * N_SEC + 2]
        w_mem = ctrl[2 * N_SEC + 3:]
        ct_h, st_h = math.cos(th_h), math.sin(th_h)

        pore_hunger = sigmoid(12.0 * (0.82 - energy))
        sat_close = 0.75 * sigmoid(15.0 * (energy - 0.90))
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + sat_close + ALPHA_TOX_P * s_tox[i]
               - ALPHA_CLR_P * pore_hunger * s_food[i]) / TAU_P for i in range(N_SEC)]

        starve_mod = sigmoid(10.0 * (0.38 - energy))
        w_food = 0.75 + 3.60 * starve_mod
        w_tox_ring = 2.35
        w_recoil = 3.80 * (1.0 - 0.75 * starve_mod)

        # Evaluate remembered spatial aversion M(x_hat, y_hat) at center and 16 directional probes:
        # Spatial difference dM_i = M(probe_i) - M(center) implements continuous potential-well
        # flooding (metadynamics): filled dead-ends actively push the compass & body DOWN -grad(M)
        # out the canyon mouth without paralyzing g_vigor during escape!
        ex_c = [math.exp(-((xh - gx) ** 2) * INV_SIG2) for gx in GRID_X]
        ey_c = [math.exp(-((yh - gy) ** 2) * INV_SIG2) for gy in GRID_Y]
        m_center = 0.0
        idx = 0
        for a in range(NX_G):
            exa = ex_c[a]
            for b in range(NY_G):
                m_center += w_mem[idx] * exa * ey_c[b]
                idx += 1

        dm_sec = [0.0] * N_SEC
        for i in range(N_SEC):
            nx_i = ct_h * COS_PHI[i] - st_h * SIN_PHI[i]
            ny_i = st_h * COS_PHI[i] + ct_h * SIN_PHI[i]
            px_i = xh + 0.60 * nx_i
            py_i = yh + 0.60 * ny_i
            ex = [math.exp(-((px_i - gx) ** 2) * INV_SIG2) for gx in GRID_X]
            ey = [math.exp(-((py_i - gy) ** 2) * INV_SIG2) for gy in GRID_Y]
            acc = 0.0
            idx = 0
            for a in range(NX_G):
                exa = ex[a]
                for b in range(NY_G):
                    acc += w_mem[idx] * exa * ey[b]
                    idx += 1
            dm_sec[i] = acc - m_center

        r_sum = 0.25 + sum(r)
        att_food = sum(r[i] * s_food[i] for i in range(N_SEC)) / r_sum
        att_tox_phys = sum(r[i] * s_tox[i] for i in range(N_SEC)) / r_sum
        att_dmem = sum(r[i] * dm_sec[i] for i in range(N_SEC)) / r_sum

        # Frustration floods current place whenever hungry + food sensed + stalled by
        # EITHER a physical wall (`mean_st`) OR an already-flooded dead-end plug (`m_center`)!
        g_vigor_phys = sigmoid(6.0 * (0.28 + w_food * att_food - 2.45 * att_tox_phys))
        mean_sf = sum(s_food) / N_SEC
        mean_st = sum(s_tox) / N_SEC
        need = sigmoid(12.0 * (0.68 - energy))
        food_near = sigmoid(12.0 * (mean_sf - 0.08))
        obs_or_plug = sigmoid(10.0 * (mean_st + 0.75 * m_center - 0.14))
        stalled = sigmoid(12.0 * (0.16 - g_vigor_phys * att_food)) * (1.0 - starve_mod)
        frust_phys = need * food_near * obs_or_plug * stalled

        # Vigor stays high when steering DOWN the memory gradient (att_dmem < 0 => escaping pocket!)
        g_vigor = sigmoid(6.0 * (0.28 + w_food * att_food - 2.45 * att_tox_phys - 2.80 * att_dmem))

        dr = []
        tau_r = 0.32
        for i in range(N_SEC):
            rec = sum(W_RING[i][j] * r[j] for j in range(N_SEC))
            val_in = w_food * s_food[i] - w_tox_ring * s_tox[i] - 5.20 * dm_sec[i]
            advect = (omega / (2.0 * D_PHI)) * (r[(i + 1) % N_SEC] - r[(i - 1) % N_SEC])
            dr.append((-r[i] + sigmoid(5.0 * (rec - 0.45 + val_in))) / tau_r + advect)

        # Deposit Gaussian hill right at current frustrated locus (x_hat, y_hat)
        dw_mem = []
        idx = 0
        for a in range(NX_G):
            exa = ex_c[a]
            for b in range(NY_G):
                phi_k = exa * ey_c[b]
                dw_mem.append(-w_mem[idx] / 30.0 + 2.80 * frust_phys * phi_k)
                idx += 1

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        drive = [2.6 * g_vigor * r[i] - w_recoil * s_tox[i] - 5.50 * dm_sec[i]
                 for i in range(N_SEC)]
        extra_cost = 0.0010 + 0.0018 * (sum(w_mem) / N_PLACE)
        return dm + dr + [vx, vy, omega] + dw_mem, pores, drive, extra_cost


# ==============================================================================
# Arena Definitions (4A, 4B, 4C, and 4D Open-Field Regression Controls)
# ==============================================================================

def make_exp4_arena(a_key):
    if a_key == "4A_h1_replay":
        e0, t_max = 0.50, 22.0
        ridge = [
            (1.90, -0.30, 1.35, 0.82),
            (2.70, +0.13, 1.35, 0.82),
            (3.50, +0.56, 1.35, 0.82),
            (4.30, +1.00, 1.25, 0.82),
        ]
        foods = [(5.8, +2.6, 1.35), (5.2, -3.0, 0.72)]

        def fields(_x, _y, t):
            occ = 1.0 - 0.96 * sigmoid(8.0 * (t - 2.2)) * sigmoid(8.0 * (5.2 - t))
            return occ, 0.0, ridge, (0.0, 0.0, 0.0)

        return e0, t_max, foods, fields

    if a_key == "4B_deep_u_canyon":
        e0, t_max = 0.56, 24.0
        foods = [(5.6, 0.0, 1.35)]
        # Smooth local Gaussian barrier segments forming a deep U-pocket `]` opening toward (-x):
        # Back wall at x=3.3 (y in [-1.5, +1.5]), side arms from x=1.35..3.3 at y=+/-1.5
        u_pts = [
            (3.30, -1.35), (3.30, -0.45), (3.30, +0.45), (3.30, +1.35),
            (2.65, +1.50), (2.00, +1.50), (1.35, +1.50),
            (2.65, -1.50), (2.00, -1.50), (1.35, -1.50),
        ]

        def fields(x, y, _t):
            prod_clear = 1.0
            for wx, wy in u_pts:
                d2 = (x - wx) ** 2 + (y - wy) ** 2
                prod_clear *= (1.0 - 0.95 * math.exp(-d2 / (0.65 ** 2)))
            return 1.0, 2.85 * (1.0 - prod_clear), [], (0.0, 0.0, 0.0)

        return e0, t_max, foods, fields

    if a_key == "4C_double_baffle_smaze":
        e0, t_max = 0.58, 26.0
        foods = [(6.2, 0.0, 1.40)]
        # Concave Baffle 1 at x=2.0 (hooked pocket at y=-0.9..+0.9; must pass ABOVE y=+1.6)
        # -> Concave Baffle 2 at x=4.1 (sealed upper ceiling up to y=+4.2; MUST reverse DOWN below y=-1.5!)
        b_pts = [
            (2.00, -2.50), (2.00, -1.70), (2.00, -0.90), (2.00, -0.10), (2.00, +0.70),
            (1.30, +0.85), (1.30, -1.05),
            (4.10, -0.50), (4.10, +0.30), (4.10, +1.10), (4.10, +1.90), (4.10, +2.70),
            (4.10, +3.50), (3.35, +3.60), (2.60, +3.60), (3.35, -0.55),
        ]

        def fields(x, y, _t):
            prod_clear = 1.0
            for wx, wy in b_pts:
                d2 = (x - wx) ** 2 + (y - wy) ** 2
                prod_clear *= (1.0 - 0.95 * math.exp(-d2 / (0.62 ** 2)))
            return 1.0, 2.85 * (1.0 - prod_clear), [], (0.0, 0.0, 0.0)

        return e0, t_max, foods, fields

    if a_key == "4D1_ctrl_fork":
        d = 6.0 / math.sqrt(2.0)
        return 0.55, 16.0, [(d, +d, 1.15), (d, -d, 1.15)], (lambda _x, _y, _t: (1.0, 0.0, [(2.85, 0.0, 2.5, 1.15)], (0.0, 0.0, 0.0)))

    if a_key in ("4D2_ctrl_fed", "4D3_ctrl_starving"):
        e0 = 0.85 if a_key == "4D2_ctrl_fed" else 0.20

        def fields(x, _y, _t):
            return 1.0, 0.76 * math.exp(-((x - 2.5) / 0.65) ** 2), [], (0.0, 0.0, 0.0)

        return e0, 16.0, [(5.5, 0.0, 1.15)], fields

    raise ValueError(a_key)


def run_exp4_trial(agent, a_key, seed, dt=0.035):
    e0, t_max, foods, fields_fn = make_exp4_arena(a_key)
    key_id = sum((idx + 1) * ord(ch) for idx, ch in enumerate(a_key))
    rng = random.Random(150000 + key_id + seed * 37)

    ph_f = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(2)] for _ in range(N_SEC)]
    ph_t = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(2)] for _ in range(N_SEC)]

    state = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, e0, 0.0] + agent.init_state()

    def full_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm = st[0:8]
        ctrl = st[8:]
        ct, st_sin = math.cos(th), math.sin(th)

        occ_global, _, haz_list, (fx_ext, fy_ext, tau_ext) = fields_fn(bx, by, t)

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny

            _, amb_tox, _, _ = fields_fn(px, py, t)
            _, amb_ahead, _, _ = fields_fn(px + 0.45 * nx, py + 0.45 * ny, t)

            sf = nc = 0.0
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

        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om, en, vx, vy
        )

        dx_thrust = dy_thrust = 0.0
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

        d_en = K_EAT * uptake * (1.0 - en) - C_BASAL - C_MOVE * f_mag2 - extra_cost - K_TOX_E * poison
        d_dmg = K_DMG * poison
        return [vx, vy, dvx, dvy, om, dom, d_en, d_dmg] + d_ctrl

    t = 0.0
    steps = int(t_max / dt)
    alive = True
    goal_time = None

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

        if goal_time is None:
            for qx, qy, _amp in foods:
                if math.hypot(bx - qx, by - qy) <= 1.05:
                    goal_time = t
                    break

    return {
        "alive": alive,
        "reached": alive and (goal_time is not None),
        "reached_16s": alive and (goal_time is not None) and (goal_time <= 16.0),
        "goal_time": goal_time,
        "damage": state[7],
        "energy": max(0.0, state[6]),
        "xy": (round(state[0], 2), round(state[1], 2)),
    }


def main():
    agents = [BaselineStackedAdapter(), TangentLatchCX(), PlaceTraceCX()]
    arenas = [
        ("4A_h1_replay",            "Arena 4A: Holdout H1 Exact Replay (Angled Ridge + Unequal Foods + 3s Blackout)"),
        ("4B_deep_u_canyon",        "Arena 4B: Deep Symmetric U-Canyon Cul-de-Sac (Requires 180 deg Retreat)"),
        ("4C_double_baffle_smaze",  "Arena 4C: Double-Baffle Alternating S-Maze (Left-Then-Right Detour)"),
        ("4D1_ctrl_fork",           "Arena 4D-1 [Regression Control]: Symmetric +/-45 deg Fork + 0 deg Hazard"),
        ("4D2_ctrl_fed",            "Arena 4D-2 [Regression Control]: Mild Toxin Band — Well-Fed (E0=0.85, Avoid)"),
        ("4D3_ctrl_starving",       "Arena 4D-3 [Regression Control]: Mild Toxin Band — Starving (E0=0.20, Cross)"),
    ]
    n_seeds = 20
    print("EXPERIMENT 4: BREAKING THE NON-CONVEX DETOUR CEILING (PURE RK4, ZERO BRANCHING)\n")
    for a_key, a_title in arenas:
        print(f"=== {a_title} ===")
        print(f"  {'Agent':<26} | {'Survive':>8} | {'Food%':>7} | {'Mean Dmg':>8} | {'End E':>7} | {'Time-to-Goal':>12}")
        print("  " + "-" * 84)
        for ag in agents:
            res = [run_exp4_trial(ag, a_key, s) for s in range(n_seeds)]
            surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
            food = 100.0 * sum(1 for r in res if r["reached"]) / n_seeds
            dmg = sum(r["damage"] for r in res) / n_seeds
            end_e = sum(r["energy"] for r in res) / n_seeds
            times = [r["goal_time"] for r in res if r["reached"]]
            t_str = f"{sum(times) / len(times):6.2f} s" if times else "    --  "
            extra = ""
            if a_key == "4A_h1_replay":
                f16 = 100.0 * sum(1 for r in res if r["reached_16s"]) / n_seeds
                extra = f"  [<=16s: {f16:5.1f}%]"
            print(f"  {ag.name:<26} | {surv:6.1f}%  | {food:5.1f}%  | {dmg:8.3f} | {end_e:7.3f} | {t_str:>12}{extra}")
        print()


if __name__ == "__main__":
    main()
