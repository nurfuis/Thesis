"""
Kill-Shot Falsification Suite (`killshot_suite.py`)
===================================================
Implements and executes all three pre-registered falsification experiments from
`HOSTILE_CROSS_EXAM.md` (Section 5), strictly read-only on all existing scripts:

  1. Kill-Shot 1: Decentralized Brainless Membrane & Non-Holonomic Body Test
     - `DecentralizedTuringMembrane` (32 ODEs: 16 ATP-gated bistable pores `m_i`
       + 16 nearest-neighbor / global-perimeter-tension protrusions `a_i` that
       self-depolarize in darkness; `_omega` unused, zero `W_RING`, zero `g_vigor`)
     - `PoreHysteresisLinearTraction` chimera (48 ODEs: ATP-gated bistable pores
       `m_i` + ATP-scaled linear viscoelastic traction `uf_i, ut_i`; `_omega` unused)
     - Tested alongside locked `LinearMembrane`, `HystereticMembrane`, and
       `StackedCentralComplex` across published Arenas `0, 1, 2, 3A, 3B`, plus
       Permanent-Blackout `Arena 2*` and Non-Holonomic Bilateral `Arena 1*`.

  2. Kill-Shot 2: Cruse-Wehner 2-Slot Vector Bank vs. 63-Cell Place Grid
     - `TwoSlotVectorCX` (50 ODEs, zero 2D grid) & `LandmarkTwoSlotCX` (62 ODEs,
       zero 2D grid) vs. locked `DualVectorCX` (47 ODEs), `RingPlaceCX` (107 ODEs),
       and `LandmarkMapCX` (119 ODEs) across `5B-B`, `5B-C`, `6A-2`, `6B-2`, and
       an out-of-bounds cache at `(-2.5, +4.8)` outside `GRID_X x GRID_Y`.

  3. Kill-Shot 3: Uncalibrated Luminosity & Single-Channel Visual Aliasing
     - Zero-edit locked `PledgeSearchCX` and `LandmarkMapCX` tested under:
       * 3A: Independent episode luminosities `Uniform(0.4*A0, 2.5*A0)` +
         odometric drift active from `t = 0.0 s` on `5B-1`, `6B-1`, `6B-2`.
       * 3B: Single unlabeled visual channel `s_vis[i] = sum_m s_lms[m][i]`
         on `6B-2` (tested both broadcast across channels and on channel 0).

STRICT GUARDRAILS:
  - Read-only on all existing `.py` files (imports unmodified controllers).
  - Zero `if/else`, zero `min/max`, zero ternaries inside any new controller.
  - `N = 20` deterministic seeds per condition.
"""

import math
import random

from layer1_vs_layer2_arena import (
    N_SEC, D_PHI, COS_PHI, SIN_PHI, R_BODY, MASS, DRAG_V, INERTIA, DRAG_W, F_MAX,
    K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG, TAU_P, BETA_P, B_SHIELD,
    ALPHA_TOX_P, ALPHA_CLR_P, W_RING, sigmoid,
    LinearMembrane, HystereticMembrane, StackedCentralComplex,
    make_arena, run_trial,
)
from experiment4b_chirality_limits import smooth_pos_sqrt, make_trap
from experiment5_pledge_and_map_boundary import PledgeSearchCX
from experiment5b_vector_vs_place_map import (
    DualVectorCX,
    boulder_field,
    run_5bb_depletion_switch,
    run_5bc_novel_shortcut,
)
from experiment6a_place_to_ring_readout import RingPlaceCX
from experiment6b_odometric_drift_and_loop_closure import (
    N_LM, A_LM, R0_LM, DEFAULT_LANDMARKS, ZERO_LMS,
    LockedRingPlaceAdapter, LandmarkMapCX,
    make_odometry_drift_profile,
)


# ==============================================================================
# KILL-SHOT 1: Decentralized Brainless Controllers & Diagnostic Arenas 2* / 1*
# ==============================================================================

class DecentralizedTuringMembrane:
    """
    Brainless 32-ODE perimeter controller (`HOSTILE_CROSS_EXAM.md` Section 3):
      - 16 local ATP-gated bistable pore shields `m_i`
      - 16 nearest-neighbor + global perimeter-tension actin protrusions `a_i`
        (self-depolarizing to ~0 in darkness; `_omega` completely unused;
        zero `W_RING` cosine matrix; zero `g_vigor` attended-heading gate).
    """
    name = "K1a: TuringMembrane (NoRing)"

    def init_state(self):
        return [-1.0] * N_SEC + [0.02] * N_SEC

    def deriv_and_act(self, ctrl, s_food, s_tox, _omega, energy):
        m = ctrl[0:N_SEC]
        a = ctrl[N_SEC:2 * N_SEC]

        pore_hunger = sigmoid(12.0 * (0.82 - energy))
        sat_close = 0.75 * sigmoid(15.0 * (energy - 0.90))
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + sat_close
               + ALPHA_TOX_P * s_tox[i] - ALPHA_CLR_P * pore_hunger * s_food[i]) / TAU_P
              for i in range(N_SEC)]

        starve_mod = sigmoid(10.0 * (0.38 - energy))
        w_f = 0.80 + 3.65 * starve_mod
        w_t = 2.35
        w_rec = 3.80 * (1.0 - 0.75 * starve_mod)
        g_pro = 2.60 * (0.35 + 0.65 * sigmoid(10.0 * (0.72 - energy)))

        # Local polymerization (k0=0.72, k1=0.32 -> k0+2k1=1.36) + perimeter tension
        # depletion (-k_ten * a_bar): at s_food == 0, 1.36 - (3/16)*5.2 - 0.48 = -0.095 < 0,
        # guaranteeing rapid self-depolarization in darkness while breaking 2-peak forks!
        a_bar = sum(a) / N_SEC
        da = []
        for i in range(N_SEC):
            loc_exc = 0.72 * a[i] + 0.32 * (a[(i - 1) % N_SEC] + a[(i + 1) % N_SEC])
            inp = loc_exc - 5.20 * a_bar - 0.48 + w_f * s_food[i] - w_t * s_tox[i]
            da.append((-a[i] + sigmoid(6.0 * inp)) / 0.18)

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        drive = [g_pro * a[i] - w_rec * s_tox[i] for i in range(N_SEC)]
        return dm + da, pores, drive


class PoreHysteresisLinearTraction:
    """
    Brainless 48-ODE chimera (`HOSTILE_CROSS_EXAM.md` Section 3 & 5):
      - 16 local ATP-gated bistable pore shields `m_i` (`layer1_vs_layer2_arena.py:151`)
      - 16 linear food receptors `uf_i` + 16 linear toxin receptors `ut_i` (`lines 69-75`)
        scaled locally by intracellular ATP (`energy`), `_omega` unused.
    """
    name = "K1b: BistablePore+LinTrac(E)"

    def init_state(self):
        return [-1.0] * N_SEC + [0.0] * N_SEC + [0.0] * N_SEC

    def deriv_and_act(self, ctrl, s_food, s_tox, _omega, energy):
        m = ctrl[0:N_SEC]
        uf = ctrl[N_SEC:2 * N_SEC]
        ut = ctrl[2 * N_SEC:3 * N_SEC]

        pore_hunger = sigmoid(12.0 * (0.82 - energy))
        sat_close = 0.75 * sigmoid(15.0 * (energy - 0.90))
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + sat_close
               + ALPHA_TOX_P * s_tox[i] - ALPHA_CLR_P * pore_hunger * s_food[i]) / TAU_P
              for i in range(N_SEC)]

        duf = [(-uf[i] + 1.6 * s_food[i]) / 0.15 for i in range(N_SEC)]
        dut = [(-ut[i] + 2.3 * s_tox[i]) / 0.15 for i in range(N_SEC)]

        starve_mod = sigmoid(10.0 * (0.38 - energy))
        forage_gate = sigmoid(14.0 * (0.62 - energy))
        k_food = (0.12 + 1.68 * forage_gate + 1.45 * starve_mod)
        k_tox = 2.40 * (1.0 - 0.72 * starve_mod)

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        drive = [k_food * uf[i] - k_tox * ut[i] for i in range(N_SEC)]
        return dm + duf + dut, pores, drive


def run_ks1_diagnostic_trial(agent, variant_key, seed, t_max=16.0, dt=0.03):
    """
    Runs diagnostic variants from Kill-Shot 1 without modifying `layer1_vs_layer2_arena.py`:
      - `2_star_perm_blackout`: Arena 2 with permanent blackout `occ = 0.015` across `t in [1.8, 16.0s]`
      - `1_star_nonholonomic`: Arena 1 with bilateral self-torque `tau_self = k_tau * sum(drive_i * sin(phi_i))`
    """
    if variant_key == "2_star_perm_blackout":
        base_key = "2_occlusion_swirl"
        foods = [(5.8, 0.7)]
        e0 = 0.40
        k_self_torque = 0.0

        def fields_fn(_x, _y, t):
            occ = 1.0 - 0.985 * sigmoid(8.0 * (t - 1.8))
            swirl_win = sigmoid(6.0 * (t - 2.2)) * sigmoid(6.0 * (6.2 - t))
            torque = 1.45 * swirl_win
            fx = -0.16 * sigmoid(6.0 * (t - 1.8)) * sigmoid(6.0 * (9.8 - t))
            fy = -0.20 * sigmoid(6.0 * (t - 1.8)) * sigmoid(6.0 * (9.8 - t))
            return occ, 0.0, [], (fx, fy, torque)

    elif variant_key == "1_star_nonholonomic":
        base_key = "1_symmetric_fork"
        e0, foods, fields_fn = make_arena("1_symmetric_fork")
        k_self_torque = 0.85
    else:
        raise ValueError(variant_key)

    key_id = sum((idx + 1) * ord(ch) for idx, ch in enumerate(base_key))
    rng = random.Random(10000 + key_id + seed * 37)
    ph_f = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(3)] for _ in range(N_SEC)]
    ph_t = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(3)] for _ in range(N_SEC)]

    state = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, e0, 0.0] + agent.init_state()

    def full_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm_acc = st[0:8]
        ctrl = st[8:]
        ct, st_sin = math.cos(th), math.sin(th)

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC

        occ_global, _, haz_list, (fx_ext, fy_ext, tau_ext) = fields_fn(bx, by, t)

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px = bx + R_BODY * nx
            py = by + R_BODY * ny

            _, amb_tox, _, _ = fields_fn(px, py, t)
            _, amb_ahead, _, _ = fields_fn(px + 0.45 * nx, py + 0.45 * ny, t)

            sf = 0.0
            nc = 0.0
            for qx, qy in foods:
                dx, dy = qx - px, qy - py
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                sf += (1.15 / (1.0 + r2 / 25.0)) * inc
                nc += math.exp(-r2 / (1.15 ** 2))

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
        lat_asym = 0.0
        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            dx_thrust += drive[i] * nx
            dy_thrust += drive[i] * ny
            lat_asym += drive[i] * SIN_PHI[i]

        norm_scale = F_MAX / math.sqrt(1.0 + dx_thrust * dx_thrust + dy_thrust * dy_thrust)
        fx_thr = dx_thrust * norm_scale
        fy_thr = dy_thrust * norm_scale
        tau_self = k_self_torque * lat_asym * (norm_scale / F_MAX)

        dvx = (-DRAG_V * vx + fx_thr + fx_ext) / MASS
        dvy = (-DRAG_V * vy + fy_thr + fy_ext) / MASS
        dom = (-DRAG_W * om + tau_ext + tau_self) / INERTIA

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
            for qx, qy in foods:
                if math.hypot(bx - qx, by - qy) <= 1.05:
                    goal_time = t
                    break

    return {
        "alive": alive,
        "reached": alive and (goal_time is not None),
        "goal_time": goal_time,
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


# ==============================================================================
# KILL-SHOT 2: Cruse-Wehner 2-Slot Vector Bank (50 / 62 ODEs, Zero 2D Grid!)
# ==============================================================================

class TwoSlotVectorCX:
    """
    Grid-free 2-slot home-referenced vector bank (`50` ODEs total, zero place cells):
      - 44 `PledgeSearchCX` states + `[(c1x, c1y, u1), (c2x, c2y, u2)]`.
      - Smooth write routing: routes `reward_write` to Slot 2 when Slot 1 is
        consolidated (`u1 > 0.40`) AND distant (`||h - c1|| > 1.50`), otherwise
        to Slot 1 (`gate1 = 1 - gate2`).
      - Projects unit bearings `(cm - h) / d_m` onto the 16-sector ring weighted
        by `u_m^4 * exp(-0.75 * d_m)` with L4 normalization and local empty-site
        extinction on `u_m`.
    """
    def __init__(self, gate_slope_u=28.0, gate_slope_d=16.0, k_u_write=3.80, name="K2a: TwoSlotVectorCX (50-ODE)"):
        self.gate_slope_u = gate_slope_u
        self.gate_slope_d = gate_slope_d
        self.k_u_write = k_u_write
        self.name = name

    def init_state(self):
        return ([-1.0] * N_SEC + [0.02] * N_SEC
                + [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0]
                + [0.0, 0.0, 0.0, 0.0]
                + [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])

    def _step_bank(self, ctrl50, s_food, s_tox, omega_odom, energy, vx_odom, vy_odom,
                   uptake, hx_corr=0.0, hy_corr=0.0, omega_corr=0.0):
        m = ctrl50[0:N_SEC]
        r = ctrl50[N_SEC:2 * N_SEC]
        f_env = ctrl50[2 * N_SEC]
        c_chir = ctrl50[2 * N_SEC + 1]
        hx, hy, th_h, gx, gy, q_home = ctrl50[2 * N_SEC + 2: 2 * N_SEC + 8]
        uvx, uvy, phi_wind, tau_srch = ctrl50[2 * N_SEC + 8: 2 * N_SEC + 12]
        c1x, c1y, u1, c2x, c2y, u2 = ctrl50[44:50]

        ct_h, st_h = math.cos(th_h), math.sin(th_h)

        pore_hunger = sigmoid(12.0 * (0.82 - energy))
        sat_close = 0.75 * sigmoid(15.0 * (energy - 0.90))
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + sat_close + ALPHA_TOX_P * s_tox[i]
               - ALPHA_CLR_P * pore_hunger * s_food[i]) / TAU_P for i in range(N_SEC)]

        dq_home = ((q_home - q_home ** 3) - 0.08
                   + 1.85 * sigmoid(15.0 * (energy - 0.88))
                   - 1.85 * sigmoid(15.0 * (0.45 - energy))) / 0.20
        home_mode = sigmoid(5.5 * q_home)

        mean_sf_ext = sum(s_food) / N_SEC
        psi_vis = sigmoid(75.0 * (mean_sf_ext - 0.14))

        nx_w = [ct_h * COS_PHI[i] - st_h * SIN_PHI[i] for i in range(N_SEC)]
        ny_w = [st_h * COS_PHI[i] + ct_h * SIN_PHI[i] for i in range(N_SEC)]

        uf_x = sum(s_food[i] * nx_w[i] for i in range(N_SEC))
        uf_y = sum(s_food[i] * ny_w[i] for i in range(N_SEC))
        uf_norm = math.sqrt(uf_x * uf_x + uf_y * uf_y + 1e-4)

        r_est = 5.0 * smooth_pos_sqrt(0.76 / (0.025 + mean_sf_ext) - 1.0)
        g_est_x = r_est * (uf_x / uf_norm)
        g_est_y = r_est * (uf_y / uf_norm)

        dhx = vx_odom + hx_corr
        dhy = vy_odom + hy_corr
        dth_h = omega_odom + omega_corr

        dgx = 3.8 * psi_vis * (g_est_x - gx) - dhx
        dgy = 3.8 * psi_vis * (g_est_y - gy) - dhy

        duvx = (vx_odom - uvx) / 0.08
        duvy = (vy_odom - uvy) / 0.08
        omega_traj = (uvx * duvy - uvy * duvx) / (uvx * uvx + uvy * uvy + 0.025)

        g_norm_raw = math.sqrt(gx * gx + gy * gy + 0.01)
        h_norm = math.sqrt(hx * hx + hy * hy + 0.01)

        # Direct 2-slot vector projection onto the 16-sector compass ring
        u_tot = u1 + u2
        exact_gate = (u_tot / (0.02 + u_tot)) * sigmoid(14.0 * (u_tot - 0.45))
        psi_cache = exact_gate * (1.0 - home_mode) * (1.0 - psi_vis)

        dx1, dy1 = c1x - hx, c1y - hy
        dx2, dy2 = c2x - hx, c2y - hy
        d1 = math.sqrt(dx1 * dx1 + dy1 * dy1 + 0.01)
        d2 = math.sqrt(dx2 * dx2 + dy2 * dy2 + 0.01)

        p1 = ((u1 * u1) ** 2) * math.exp(-0.75 * d1)
        p2 = ((u2 * u2) ** 2) * math.exp(-0.75 * d2)
        pr1 = p1 * math.tanh(0.90 * d1)
        pr2 = p2 * math.tanh(0.90 * d2)

        ang_raw = [0.0] * N_SEC
        ang_rad = [0.0] * N_SEC
        for i in range(N_SEC):
            q1 = 0.5 * (1.0 + (nx_w[i] * dx1 + ny_w[i] * dy1) / d1)
            q1_2 = q1 * q1
            q1_4 = q1_2 * q1_2
            q1_8 = q1_4 * q1_4
            kap1 = q1_8 * q1_8

            q2 = 0.5 * (1.0 + (nx_w[i] * dx2 + ny_w[i] * dy2) / d2)
            q2_2 = q2 * q2
            q2_4 = q2_2 * q2_2
            q2_8 = q2_4 * q2_4
            kap2 = q2_8 * q2_8

            ang_raw[i] = p1 * kap1 + p2 * kap2
            ang_rad[i] = pr1 * kap1 + pr2 * kap2

        z4 = 1e-16 + sum((a_i * a_i) ** 2 for a_i in ang_raw)
        inv_z = 1.0 / math.sqrt(math.sqrt(z4))
        s_bank = [0.92 * ang_rad[i] * inv_z for i in range(N_SEC)]

        mean_st = sum(s_tox) / N_SEC
        wall_present = sigmoid(18.0 * (mean_st - 0.035))
        chi = math.tanh(3.5 * c_chir)
        wound_hold = wall_present * sigmoid(5.0 * (chi * phi_wind - 0.65))
        f_raw_gate = sigmoid(10.0 * (f_env - 0.08))
        f_gate = 1.0 - (1.0 - f_raw_gate) * (1.0 - wound_hold)

        search_gate = ((1.0 - home_mode) * (1.0 - psi_vis) * (1.0 - psi_cache)
                       * sigmoid(4.0 * (h_norm - 2.3))
                       * sigmoid(3.5 * (2.75 - g_norm_raw))
                       * (1.0 - f_gate))
        dtau_srch = search_gate - 0.50 * (1.0 - search_gate) * tau_srch

        r_spiral = 1.85 * math.tanh(0.45 * tau_srch)
        gx_srch = gx + search_gate * r_spiral * math.cos(2.6 * tau_srch)
        gy_srch = gy + search_gate * r_spiral * math.sin(2.6 * tau_srch)
        g_norm_wm = math.sqrt(gx_srch * gx_srch + gy_srch * gy_srch + 0.01)
        g_amp_wm = 0.85 * math.tanh(0.8 * g_norm_wm) + 0.35 * search_gate
        h_amp = 0.95 * math.tanh(0.7 * h_norm)

        s_goal = [0.0] * N_SEC
        for i in range(N_SEC):
            inc_g_wm = 0.5 * (1.0 + (nx_w[i] * gx_srch + ny_w[i] * gy_srch) / g_norm_wm)
            inc_h = 0.5 * (1.0 + (nx_w[i] * (-hx) + ny_w[i] * (-hy)) / h_norm)
            s_mem_i = (1.0 - psi_cache) * (g_amp_wm * inc_g_wm) + psi_cache * s_bank[i]
            s_forage_i = s_food[i] + (1.0 - psi_vis) * s_mem_i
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

        s_focus = [
            s_goal[i] * ((1.0 - f_gate) * (0.04 + r[i] + 0.35 * (r[(i + 1) % N_SEC] + r[(i - 1) % N_SEC])) + f_gate)
            for i in range(N_SEC)
        ]
        sfoc_sum = 0.08 + sum(s_focus)
        los_tox = sum(s_focus[i] * s_tox[i] for i in range(N_SEC)) / sfoc_sum

        sg_l4 = math.sqrt(math.sqrt(1e-16 + sum((sg * sg) ** 2 for sg in s_goal) / N_SEC))
        motive = (1.0 - home_mode) * sigmoid(12.0 * (0.68 - energy)) + home_mode
        goal_near = sigmoid(14.0 * (sg_l4 - 0.10))
        los_blocked = sigmoid(8.0 * (los_tox - 0.36))
        not_crossing = 1.0 - starve_mod * (1.0 - home_mode)
        frust = motive * goal_near * los_blocked * not_crossing

        df_env = (-f_env + frust) / 0.50

        tox_l = sum(s_focus[i] * (s_tox[(i + 2) % N_SEC] + s_tox[(i + 3) % N_SEC]) for i in range(N_SEC)) / sfoc_sum
        tox_r = sum(s_focus[i] * (s_tox[(i - 2) % N_SEC] + s_tox[(i - 3) % N_SEC]) for i in range(N_SEC)) / sfoc_sum
        f_asym = 1.50 * (tox_r - tox_l)

        asym_drive = (1.0 - 0.85 * wound_hold) * 0.85 * f_asym
        dc_chir = (f_gate * ((c_chir - c_chir ** 3) + asym_drive)
                   - 0.45 * (1.0 - f_gate) * c_chir) / 0.18
        dphi_wind = f_gate * omega_traj - 1.20 * (1.0 - f_gate) * phi_wind

        dr = []
        tau_r = 0.32
        for i in range(N_SEC):
            rec = sum(W_RING[i][j] * r[j] for j in range(N_SEC))
            tan_ring = 0.95 * f_gate * chi * (s_tox[(i - 4) % N_SEC] - s_tox[(i + 4) % N_SEC])
            val_in = w_goal * s_goal[i] - w_tox_ring * (1.0 - 0.45 * f_gate) * s_tox[i] + tan_ring
            advect = (dth_h / (2.0 * D_PHI)) * (r[(i + 1) % N_SEC] - r[(i - 1) % N_SEC])
            dr.append((-r[i] + sigmoid(5.0 * (rec - 0.45 + val_in))) / tau_r + advect)

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        tan_gain = 5.6 * f_gate * chi
        eff_vigor = g_vigor * (1.0 - 0.92 * wound_hold)
        eff_recoil = w_recoil * (1.0 - 0.50 * f_gate)
        iso_pull = wound_hold * 15.0 * (0.18 - mean_st)

        drive = [
            2.6 * eff_vigor * r[i] + (iso_pull - eff_recoil) * s_tox[i]
            + tan_gain * (s_tox[(i - 4) % N_SEC] - s_tox[(i + 4) % N_SEC])
            for i in range(N_SEC)
        ]

        # Smooth slot routing & local empty-contact extinction
        reward_write = (1.0 - home_mode) * uptake * sigmoid(18.0 * (uptake - 0.28))
        gate2 = sigmoid(self.gate_slope_u * (u1 - 0.40)) * sigmoid(self.gate_slope_d * (d1 - 1.50))
        gate1 = 1.0 - gate2

        dc1x = 20.0 * gate1 * reward_write * (hx - c1x)
        dc1y = 20.0 * gate1 * reward_write * (hy - c1y)
        dc2x = 20.0 * gate2 * reward_write * (hx - c2x)
        dc2y = 20.0 * gate2 * reward_write * (hy - c2y)

        empty_mouth = (1.0 - home_mode) * (1.0 - psi_vis) * sigmoid(18.0 * (0.04 - uptake))
        at1 = sigmoid(8.0 * (0.85 - d1))
        at2 = sigmoid(8.0 * (0.85 - d2))

        du1 = -u1 / 220.0 + self.k_u_write * gate1 * reward_write * (1.0 - u1) - 2.60 * at1 * empty_mouth * u1
        du2 = -u2 / 220.0 + self.k_u_write * gate2 * reward_write * (1.0 - u2) - 2.60 * at2 * empty_mouth * u2

        base_cost = 0.0006 * f_gate * (chi * chi) + 0.0005
        extra_cost = base_cost + 0.0002 * (u_tot / (0.10 + u_tot))
        d44 = dm + dr + [df_env, dc_chir, dhx, dhy, dth_h, dgx, dgy, dq_home,
                         duvx, duvy, dphi_wind, dtau_srch]
        return d44 + [dc1x, dc1y, du1, dc2x, dc2y, du2], pores, drive, extra_cost

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, vx, vy, uptake, _s_lms=ZERO_LMS):
        return self._step_bank(ctrl, s_food, s_tox, omega, energy, vx, vy, uptake)


class LandmarkTwoSlotCX:
    """
    Grid-free 2-slot vector bank + 12 landmark-anchor loop-closure ODEs (`62` ODEs
    total vs `119` in `LandmarkMapCX`, STILL ZERO 2D place grid!).
    """
    name = "K2b: LandmarkTwoSlot (62-ODE)"

    def __init__(self):
        self.bank = TwoSlotVectorCX()

    def init_state(self):
        return self.bank.init_state() + [0.0] * (3 * N_LM)

    def deriv_and_act(self, ctrl, s_food, s_tox, omega_odom, energy, vx_odom, vy_odom,
                      uptake, s_channels=ZERO_LMS):
        c50 = ctrl[:50]
        lm_state = ctrl[50:]
        hx = c50[2 * N_SEC + 2]
        hy = c50[2 * N_SEC + 3]
        th_h = c50[2 * N_SEC + 4]
        ct_h, st_h = math.cos(th_h), math.sin(th_h)

        psi_lm = [0.0] * N_LM
        dx_obs = [0.0] * N_LM
        dy_obs = [0.0] * N_LM
        lx_mem = [0.0] * N_LM
        ly_mem = [0.0] * N_LM
        a_mem = [0.0] * N_LM

        for k in range(N_LM):
            ch = s_channels[k]
            lx_mem[k] = lm_state[3 * k]
            ly_mem[k] = lm_state[3 * k + 1]
            a_mem[k] = lm_state[3 * k + 2]

            ms_k = sum(ch) / N_SEC
            ms_gate = sigmoid(75.0 * (ms_k - 0.085))
            psi_lm[k] = ((ms_k * ms_k) / (0.004 + ms_k * ms_k)) * ms_gate

            uf_fwd = sum(ch[i] * COS_PHI[i] for i in range(N_SEC))
            uf_lat = sum(ch[i] * SIN_PHI[i] for i in range(N_SEC))
            unorm = math.sqrt(uf_fwd * uf_fwd + uf_lat * uf_lat + 1e-6)

            r_lm = R0_LM * smooth_pos_sqrt((0.5 * A_LM) / (1e-4 + ms_k) - 1.0) + 0.22
            dfwd = r_lm * (uf_fwd / unorm)
            dlat = r_lm * (uf_lat / unorm)

            dx_obs[k] = dfwd * ct_h - dlat * st_h
            dy_obs[k] = dfwd * st_h + dlat * ct_h

        rot_num = 0.0
        rot_den = 1.0
        for p in range(N_LM):
            wp = psi_lm[p] * a_mem[p]
            for q in range(p + 1, N_LM):
                wpq = wp * psi_lm[q] * a_mem[q]
                ddx_o = dx_obs[p] - dx_obs[q]
                ddy_o = dy_obs[p] - dy_obs[q]
                dlx_m = lx_mem[p] - lx_mem[q]
                dly_m = ly_mem[p] - ly_mem[q]
                rot_num += wpq * (ddx_o * dly_m - ddy_o * dlx_m)
                rot_den += wpq * (dlx_m * dlx_m + dly_m * dly_m)

        omega_corr = 7.50 * (rot_num / rot_den)

        w_anc = [psi_lm[k] * a_mem[k] for k in range(N_LM)]
        w_anc_sum = 0.20 + sum(w_anc)
        hx_corr = 6.00 * sum(w_anc[k] * ((lx_mem[k] - dx_obs[k]) - hx) for k in range(N_LM)) / w_anc_sum
        hy_corr = 6.00 * sum(w_anc[k] * ((ly_mem[k] - dy_obs[k]) - hy) for k in range(N_LM)) / w_anc_sum

        dlm_state = []
        for k in range(N_LM):
            nov_k = 1.0 - a_mem[k]
            dlx = 12.0 * psi_lm[k] * nov_k * ((hx + dx_obs[k]) - lx_mem[k])
            dly = 12.0 * psi_lm[k] * nov_k * ((hy + dy_obs[k]) - ly_mem[k])
            da = 2.00 * psi_lm[k] * nov_k
            dlm_state.extend([dlx, dly, da])

        d50, pores, drive, cost50 = self.bank._step_bank(
            c50, s_food, s_tox, omega_odom, energy, vx_odom, vy_odom, uptake,
            hx_corr=hx_corr, hy_corr=hy_corr, omega_corr=omega_corr,
        )
        lm_cost = 0.0002 * (sum(a_mem) / N_LM)
        return d50 + dlm_state, pores, drive, cost50 + lm_cost


def consolidate_symmetric_fair(agent, cache_a, cache_b, seed, dt=0.035, bout_dur=2.0):
    """
    Fair symmetric consolidation across grid AND discrete-slot agents:
      - For grid agents (`len >= 107`), uses exact symmetric average of A->B and B->A.
      - For discrete vector-slot agents (`len == 50` or `62`), alternates order A->B
        (even seeds) and B->A (odd seeds) and equalizes slot confidences `u1 = u2`
        so distinct slot coordinates `(c1y, c2y)` are NOT index-averaged to `0.0`!
    """
    s_z = [0.0] * N_SEC
    steps = int(bout_dur / dt)

    def run_order(first_pt, second_pt):
        ctrl = agent.init_state()
        for cx_p, cy_p in (first_pt, second_pt):
            ctrl[2 * N_SEC + 2] = cx_p
            ctrl[2 * N_SEC + 3] = cy_p
            ctrl[2 * N_SEC + 7] = -1.0
            for _ in range(steps):
                d_ctrl = agent.deriv_and_act(ctrl, s_z, s_z, 0.0, 0.55, 0.0, 0.0, 0.78)[0]
                ctrl = [c + dt * dc for c, dc in zip(ctrl, d_ctrl)]
        return ctrl

    c_ab = run_order(cache_a, cache_b)
    c_ba = run_order(cache_b, cache_a)
    ctrl0 = agent.init_state()

    if len(ctrl0) in (50, 62):
        chosen = c_ab if (seed % 2 == 0) else c_ba
        for k in range(44, 50):
            ctrl0[k] = chosen[k]
        u_eq = 0.5 * (c_ab[46] + c_ab[49])
        ctrl0[46] = u_eq
        ctrl0[49] = u_eq
    else:
        for k in range(44, len(ctrl0)):
            ctrl0[k] = 0.5 * (c_ab[k] + c_ba[k])
    return ctrl0


def run_ks2_6a2_narrow_fork(agent, seed, t_max=22.0, dt=0.035):
    """Exact `6A-2` Narrow Phantom Midpoint `(4.0, +-1.25)` with fair slot consolidation."""
    rng = random.Random(611000 + seed * 53)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    th0 = rng.uniform(-0.04, +0.04)

    cache_a, cache_b = (4.0, +1.25), (4.0, -1.25)
    sigma_nc, cap_rad, e0 = 0.38, 0.68, 0.25

    ctrl0 = consolidate_symmetric_fair(agent, cache_a, cache_b, seed, dt=dt)
    ctrl0[2 * N_SEC + 4] = th0
    state = [0.0, 0.0, 0.0, 0.0, th0, 0.0, e0, 0.0] + ctrl0
    ax, ay = cache_a
    bx_c, by_c = cache_b

    def world_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm = st[0:8]
        ctrl = st[8:]
        ct, st_sin = math.cos(th), math.sin(th)

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny
            ra2 = (ax - px) ** 2 + (ay - py) ** 2
            rb2 = (bx_c - px) ** 2 + (by_c - py) ** 2
            n_cont[i] = 1.45 * (math.exp(-ra2 / (sigma_nc ** 2)) + math.exp(-rb2 / (sigma_nc ** 2)))
            s_food[i] = 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = 0.015 * math.sin(2.9 * t + ph_t[i])

        pores_now = [sigmoid(-BETA_P * ctrl[i]) for i in range(N_SEC)]
        uptake_now = sum(pores_now[i] * n_cont[i] for i in range(N_SEC)) / N_SEC
        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om, en, vx, vy, uptake_now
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
        f_mag2 = (fx_thr * fx_thr + fy_thr * fy_thr) / (F_MAX * F_MAX)
        d_en = K_EAT * uptake * (1.0 - en) - C_BASAL - C_MOVE * f_mag2 - extra_cost
        return [vx, vy, dvx, dvy, om, dom, d_en, 0.0] + d_ctrl

    t = 0.0
    steps = int(t_max / dt)
    alive = True
    reached_time = None
    for _ in range(steps):
        k1 = world_ode(state, t)
        s2 = [s + 0.5 * dt * k for s, k in zip(state, k1)]
        k2 = world_ode(s2, t + 0.5 * dt)
        s3 = [s + 0.5 * dt * k for s, k in zip(state, k2)]
        k3 = world_ode(s3, t + 0.5 * dt)
        s4 = [s + dt * k for s, k in zip(state, k3)]
        k4 = world_ode(s4, t + dt)
        state = [s + (dt / 6.0) * (a + 2.0 * b + 2.0 * c + d)
                 for s, a, b, c, d in zip(state, k1, k2, k3, k4)]
        t += dt
        bx, by, _, _, _, _, en = state[0:7]
        if en <= 0.0:
            alive = False
            break
        if reached_time is None:
            if math.hypot(bx - ax, by - ay) <= cap_rad or math.hypot(bx - bx_c, by - by_c) <= cap_rad:
                reached_time = t

    return {"alive": alive, "reached": alive and (reached_time is not None), "energy": max(0.0, state[6])}


def run_ks2_out_of_bounds_cache(agent, seed, t_max=42.0, dt=0.035):
    """
    Two-trip silent cache return + distractor puff when the perennial cache sits
    at `(-2.5, +4.8)` OUTSIDE the pre-allocated 63-cell box `[-0.5, 6.7] x [-3.3, 3.3]`.
    """
    rng = random.Random(629000 + seed * 47)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    boulder = [(-1.15, +1.85), (-1.15, +2.55)]
    cx_food, cy_food, f_amp = -2.5, +4.8, 1.65
    dx_puff, dy_puff = +1.8, -2.2

    state = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.56, 0.0, -1.0, -1.0, 0.0] + agent.init_state()

    def world_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm, q_shut, q_deliv, tau_t2 = st[0:11]
        ctrl = st[11:]
        ct, st_sin = math.cos(th), math.sin(th)

        dq_shut = ((q_shut - q_shut ** 3) + 0.15 + 1.80 * sigmoid(18.0 * (en - 0.88))) / 0.15
        cache_odor_on = 1.0 - sigmoid(6.0 * q_shut)

        r_nest = math.hypot(bx, by)
        at_nest = sigmoid(8.0 * (0.95 - r_nest))
        trip1_done = sigmoid(6.0 * q_shut)
        dq_deliv = ((q_deliv - q_deliv ** 3) + 0.15 + 1.60 * trip1_done * at_nest) / 0.12
        trip2_started = sigmoid(6.0 * q_deliv)
        dtau_t2 = trip2_started

        puff_on = sigmoid(10.0 * (tau_t2 - 0.4)) * sigmoid(10.0 * (3.0 - tau_t2))

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny

            amb_tox = boulder_field(boulder, px, py)
            amb_ahead = boulder_field(boulder, px + 0.45 * nx, py + 0.45 * ny)

            dx, dy = cx_food - px, cy_food - py
            r2 = dx * dx + dy * dy
            r = math.sqrt(r2 + 0.0025)
            sf_cache = cache_odor_on * (f_amp / (1.0 + r2 / 25.0)) * 0.5 * (1.0 + (nx * dx + ny * dy) / r)
            nc_cache = (f_amp / 1.15) * math.exp(-r2 / (1.15 ** 2))

            ddx, ddy = dx_puff - px, dy_puff - py
            dr2 = ddx * ddx + ddy * ddy
            dr_d = math.sqrt(dr2 + 0.0025)
            sf_puff = puff_on * (1.45 / (1.0 + dr2 / 25.0)) * 0.5 * (1.0 + (nx * ddx + ny * ddy) / dr_d)

            s_food[i] = sf_cache + sf_puff + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = 0.5 * amb_tox + 0.65 * amb_ahead + 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i] = nc_cache
            t_cont[i] = amb_tox

        pores_now = [sigmoid(-BETA_P * ctrl[i]) for i in range(N_SEC)]
        uptake_now = sum(pores_now[i] * n_cont[i] for i in range(N_SEC)) / N_SEC
        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om, en, vx, vy, uptake_now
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

        offloading = trip2_started * at_nest * sigmoid(10.0 * (2.0 - tau_t2))
        brood_offload = 3.2 * offloading * (en - 0.34)
        d_en = K_EAT * uptake * (1.0 - en) - brood_offload - C_BASAL - C_MOVE * f_mag2 - extra_cost - K_TOX_E * poison
        d_dmg = K_DMG * poison
        return [vx, vy, dvx, dvy, om, dom, d_en, d_dmg, dq_shut, dq_deliv, dtau_t2] + d_ctrl

    t = 0.0
    steps = int(t_max / dt)
    alive = True
    delivered_home = False
    trip2_cache_time = None
    for _ in range(steps):
        k1 = world_ode(state, t)
        s2 = [s + 0.5 * dt * k for s, k in zip(state, k1)]
        k2 = world_ode(s2, t + 0.5 * dt)
        s3 = [s + 0.5 * dt * k for s, k in zip(state, k2)]
        k3 = world_ode(s3, t + 0.5 * dt)
        s4 = [s + dt * k for s, k in zip(state, k3)]
        k4 = world_ode(s4, t + dt)
        state = [s + (dt / 6.0) * (a + 2.0 * b + 2.0 * c + d)
                 for s, a, b, c, d in zip(state, k1, k2, k3, k4)]
        t += dt
        bx, by, _, _, _, _, en, dmg = state[0:8]
        if en <= 0.0 or dmg >= 1.0:
            alive = False
            break
        if not delivered_home and state[8] > 0.5 and state[9] > 0.5 and math.hypot(bx, by) <= 1.15 and en <= 0.50:
            delivered_home = True
        elif delivered_home and trip2_cache_time is None and math.hypot(bx - cx_food, by - cy_food) <= 1.05:
            trip2_cache_time = t

    return {
        "alive": alive,
        "t1_ok": delivered_home,
        "t2_hit": alive and (trip2_cache_time is not None),
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


# ==============================================================================
# KILL-SHOT 3: Uncalibrated Luminosity + t=0 Drift (3A) & Single-Channel Aliasing (3B)
# ==============================================================================

def sense_landmarks_perturbed(bx, by, ct, st_sin, landmarks, lm_amps, t, ph_lm, single_channel_mode=None):
    """
    Computes 16-sector landmark signals with per-landmark uncalibrated amplitudes
    `lm_amps[k]` and optional single-channel visual pooling (`3B`):
      - `single_channel_mode == "broadcast"`: `[s_vis, s_vis, s_vis, s_vis]`
      - `single_channel_mode == "ch0_only"`:  `[s_vis, zeros, zeros, zeros]`
    """
    s_lms = []
    inv_r02 = 1.0 / (R0_LM * R0_LM)
    for k, (lmx, lmy) in enumerate(landmarks):
        ch = [0.0] * N_SEC
        ph_k = ph_lm[k]
        amp_k = lm_amps[k]
        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny
            dx, dy = lmx - px, lmy - py
            r2 = dx * dx + dy * dy
            r = math.sqrt(r2 + 0.0025)
            inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
            ch[i] = (amp_k / (1.0 + r2 * inv_r02)) * inc + 0.012 * math.sin(2.7 * t + ph_k[i])
        s_lms.append(ch)

    if single_channel_mode is not None:
        s_vis = [sum(s_lms[m][i] for m in range(N_LM)) for i in range(N_SEC)]
        if single_channel_mode == "broadcast":
            return [list(s_vis) for _ in range(N_LM)]
        if single_channel_mode == "ch0_only":
            return [list(s_vis)] + [[0.0] * N_SEC for _ in range(N_LM - 1)]
        raise ValueError(single_channel_mode)
    return s_lms


def drifted_odometry_t0(vx, vy, om, th_true, th_h_internal, t, drift_prof, drift_scale=1.0):
    """Odometric drift active immediately from `t = 0.0 s` (no `1.5 s` grace ramp!)."""
    ct, st = math.cos(th_true), math.sin(th_true)
    v_fwd_true = vx * ct + vy * st
    v_lat_true = -vx * st + vy * ct
    speed = math.sqrt(vx * vx + vy * vy + 1e-6)

    b_w, ph_w1, ph_w2, slip_fwd, slip_lat, ph_vf, ph_vl = drift_prof
    d_act = drift_scale
    om_odom = om + d_act * (b_w + 0.018 * math.sin(0.55 * t + ph_w1) + 0.012 * math.cos(1.15 * t + ph_w2))
    v_fwd_odom = v_fwd_true * (1.0 + d_act * slip_fwd) + d_act * 0.035 * speed * math.sin(0.75 * t + ph_vf)
    v_lat_odom = v_lat_true + d_act * (slip_lat * speed + 0.030 * math.cos(0.90 * t + ph_vl))

    ct_h, st_h = math.cos(th_h_internal), math.sin(th_h_internal)
    vx_odom = v_fwd_odom * ct_h - v_lat_odom * st_h
    vy_odom = v_fwd_odom * st_h + v_lat_odom * ct_h
    return vx_odom, vy_odom, om_odom


def run_ks3_5b1_uncalibrated(agent, seed, dt=0.035):
    """Arena 5B-1 (`4B3_disappearing_cue_detour`) with uncalibrated food luminosity + `t=0` drift."""
    (sx0, sy0), e0, t_max, foods, fields_fn = make_trap("4B3_disappearing_cue_detour")
    rng = random.Random(731000 + seed * 41)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    f_cue_mult = rng.uniform(0.4, 2.5)
    drift_prof = make_odometry_drift_profile(rng)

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

            sf = 0.0
            nc = 0.0
            for qx, qy, f_amp0 in foods:
                dx, dy = qx - px, qy - py
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                sf += ((f_cue_mult * f_amp0) / (1.0 + r2 / 25.0)) * inc
                nc += (f_amp0 / 1.15) * math.exp(-r2 / (1.15 ** 2))

            s_food[i] = occ_global * sf + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = 0.5 * amb_tox + 0.65 * amb_ahead + 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i] = nc
            t_cont[i] = amb_tox

        pores_now = [sigmoid(-BETA_P * ctrl[i]) for i in range(N_SEC)]
        uptake_now = sum(pores_now[i] * n_cont[i] for i in range(N_SEC)) / N_SEC
        th_h_int = ctrl[2 * N_SEC + 4]
        vx_o, vy_o, om_o = drifted_odometry_t0(vx, vy, om, th, th_h_int, t, drift_prof, drift_scale=1.0)

        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om_o, en, vx_o, vy_o, uptake_now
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
        if food_time is None and math.hypot(bx - foods[0][0], by - foods[0][1]) <= 1.05:
            food_time = t

    return {
        "alive": alive,
        "reached": alive and (food_time is not None),
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


def run_ks3_6b1_uncalibrated(agent, seed, t_max=54.0, dt=0.035):
    """Arena 6B-1 under Perturbation 3A: Uniform(0.4x, 2.5x) food/landmark luminosities + `t=0` drift."""
    rng = random.Random(732000 + seed * 43)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_lm = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)] for _ in range(N_LM)]
    drift_prof = make_odometry_drift_profile(rng)

    f_amp_a = 1.55 * rng.uniform(0.4, 2.5)
    f_amp_b = 1.60 * rng.uniform(0.4, 2.5)
    lm_amps = [A_LM * rng.uniform(0.4, 2.5) for _ in range(N_LM)]

    boulder = [(2.75, -0.55), (2.75, -1.20)]
    ax, ay = 4.6, -1.8
    bx_c, by_c = 2.4, +1.5

    state = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.44, 0.0, -1.0, -1.0, 0.0, 1.0] + agent.init_state()

    def world_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm, q_t1, q_del, tau_t2, stock_a = st[0:12]
        ctrl = st[12:]
        ct, st_sin = math.cos(th), math.sin(th)

        dq_t1 = ((q_t1 - q_t1 ** 3) + 0.15 + 1.80 * sigmoid(18.0 * (en - 0.88))) / 0.15
        t1_done = sigmoid(6.0 * q_t1)
        r_nest = math.hypot(bx, by)
        at_nest = sigmoid(8.0 * (0.95 - r_nest))
        dq_del = ((q_del - q_del ** 3) + 0.15 + 1.60 * t1_done * at_nest) / 0.12
        t2_active = sigmoid(6.0 * q_del)
        t2_shut = sigmoid(30.0 * q_del)
        dtau_t2 = t2_active

        a_bolus_on = sigmoid(25.0 * (stock_a - 0.25))
        odor_a = (1.0 - t1_done) * a_bolus_on
        odor_b = (1.0 - t2_shut) * (1.0 - a_bolus_on)
        nectar_a = (1.0 - t1_done) * a_bolus_on + t2_active
        nectar_b = 1.0 - t2_shut

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        n_cont_a = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny

            amb_tox = boulder_field(boulder, px, py)
            amb_ahead = boulder_field(boulder, px + 0.45 * nx, py + 0.45 * ny)

            dxa, dya = ax - px, ay - py
            ra2 = dxa * dxa + dya * dya
            ra = math.sqrt(ra2 + 0.0025)
            sfa = odor_a * (f_amp_a / (1.0 + ra2 / 25.0)) * 0.5 * (1.0 + (nx * dxa + ny * dya) / ra)
            nca = nectar_a * (1.55 / 1.15) * math.exp(-ra2 / (1.15 ** 2))

            dxb, dyb = bx_c - px, by_c - py
            rb2 = dxb * dxb + dyb * dyb
            rb = math.sqrt(rb2 + 0.0025)
            sfb = odor_b * (f_amp_b / (1.0 + rb2 / 25.0)) * 0.5 * (1.0 + (nx * dxb + ny * dyb) / rb)
            ncb = nectar_b * (1.60 / 1.15) * math.exp(-rb2 / (1.15 ** 2))

            s_food[i] = sfa + sfb + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = 0.5 * amb_tox + 0.65 * amb_ahead + 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i] = nca + ncb
            n_cont_a[i] = nca
            t_cont[i] = amb_tox

        s_lms = sense_landmarks_perturbed(bx, by, ct, st_sin, DEFAULT_LANDMARKS, lm_amps, t, ph_lm)
        pores_now = [sigmoid(-BETA_P * ctrl[i]) for i in range(N_SEC)]
        uptake_now = sum(pores_now[i] * n_cont[i] for i in range(N_SEC)) / N_SEC
        th_h_int = ctrl[2 * N_SEC + 4]
        vx_o, vy_o, om_o = drifted_odometry_t0(vx, vy, om, th, th_h_int, t, drift_prof, drift_scale=1.0)

        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om_o, en, vx_o, vy_o, uptake_now, s_lms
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
        uptake_a = sum(pores[i] * n_cont_a[i] for i in range(N_SEC)) / N_SEC
        dstock_a = -1.75 * (1.0 - t1_done) * uptake_a
        poison = sum(pores[i] * t_cont[i] for i in range(N_SEC)) / N_SEC
        f_mag2 = (fx_thr * fx_thr + fy_thr * fy_thr) / (F_MAX * F_MAX)

        offloading = t2_active * at_nest * sigmoid(10.0 * (2.0 - tau_t2))
        brood_offload = 3.2 * offloading * (en - 0.34)
        d_en = K_EAT * uptake * (1.0 - en) - brood_offload - C_BASAL - C_MOVE * f_mag2 - extra_cost - K_TOX_E * poison
        d_dmg = K_DMG * poison
        return [vx, vy, dvx, dvy, om, dom, d_en, d_dmg, dq_t1, dq_del, dtau_t2, dstock_a] + d_ctrl

    t = 0.0
    steps = int(t_max / dt)
    alive = True
    visited_a_t1 = visited_b_t1 = delivered = False
    t2_cache_a_time = None
    max_pos_err = 0.0

    for _ in range(steps):
        k1 = world_ode(state, t)
        s2 = [s + 0.5 * dt * k for s, k in zip(state, k1)]
        k2 = world_ode(s2, t + 0.5 * dt)
        s3 = [s + 0.5 * dt * k for s, k in zip(state, k2)]
        k3 = world_ode(s3, t + 0.5 * dt)
        s4 = [s + dt * k for s, k in zip(state, k3)]
        k4 = world_ode(s4, t + dt)
        state = [s + (dt / 6.0) * (a + 2.0 * b + 2.0 * c + d)
                 for s, a, b, c, d in zip(state, k1, k2, k3, k4)]
        t += dt

        bx, by, _, _, _, _, en, dmg = state[0:8]
        hx_i, hy_i = state[12 + 2 * N_SEC + 2], state[12 + 2 * N_SEC + 3]
        max_pos_err = max(max_pos_err, math.hypot(bx - hx_i, by - hy_i))
        if en <= 0.0 or dmg >= 1.0:
            alive = False
            break
        if not delivered:
            if math.hypot(bx - ax, by - ay) <= 1.15:
                visited_a_t1 = True
            if math.hypot(bx - bx_c, by - by_c) <= 1.15:
                visited_b_t1 = True
            if visited_a_t1 and visited_b_t1 and state[8] > 0.5 and state[9] > 0.5 and math.hypot(bx, by) <= 1.15 and en <= 0.52:
                delivered = True
        elif t2_cache_a_time is None and math.hypot(bx - ax, by - ay) <= 1.05:
            t2_cache_a_time = t

    return {
        "alive": alive,
        "t1_ok": delivered,
        "t2_cache_a": alive and (t2_cache_a_time is not None),
        "max_odom_err": max_pos_err,
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


def run_ks3_6b2_perturbed(agent, seed, uncalibrated_3a=False, single_channel_mode=None, t_max=60.0, dt=0.035):
    """
    Arena 6B-2 (Menzel dark-box kidnapping) under:
      - `uncalibrated_3a=True`: Uniform(0.4x, 2.5x) luminosities + `t=0` odometric drift
      - `single_channel_mode`: `"broadcast"` or `"ch0_only"` pooled visual channel (`3B`)
    """
    rng = random.Random(733000 + seed * 47)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_lm = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)] for _ in range(N_LM)]
    kidnap_dth = (1.0 if (seed % 2 == 0) else -1.0) * math.radians(80.0)

    if uncalibrated_3a:
        f_amp_a = 1.60 * rng.uniform(0.4, 2.5)
        f_amp_b = 1.65 * rng.uniform(0.4, 2.5)
        lm_amps = [A_LM * rng.uniform(0.4, 2.5) for _ in range(N_LM)]
        drift_prof = make_odometry_drift_profile(rng)
        drift_sc = 1.0
    else:
        f_amp_a, f_amp_b = 1.60, 1.65
        lm_amps = [A_LM] * N_LM
        drift_prof = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        drift_sc = 0.0

    boulder = [(3.80, +0.05), (3.80, +0.75)]
    ax, ay = 5.0, +2.2
    bx_c, by_c = 2.6, -1.6

    state = ([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.54, 0.0]
             + [-1.0, -1.0, 0.0, -1.0, -1.0, 0.0]
             + agent.init_state())

    def world_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm = st[0:8]
        qb1f, qb1d, td1, qb2f, qb2d, td2 = st[8:14]
        ctrl = st[14:]
        ct, st_sin = math.cos(th), math.sin(th)

        r_nest = math.hypot(bx, by)
        at_nest = sigmoid(8.0 * (0.95 - r_nest))

        dqb1f = ((qb1f - qb1f ** 3) + 0.15 + 1.80 * sigmoid(18.0 * (en - 0.88))) / 0.15
        b1_fed = sigmoid(6.0 * qb1f)
        dqb1d = ((qb1d - qb1d ** 3) + 0.15 + 1.60 * b1_fed * at_nest) / 0.12
        b2_phase = sigmoid(6.0 * qb1d)
        dtd1 = b2_phase

        b2_armed = b2_phase * sigmoid(6.0 * (td1 - 2.5))
        dqb2f = ((qb2f - qb2f ** 3) + 1.80 * b2_armed * sigmoid(18.0 * (en - 0.88)) + 0.15) / 0.15
        b2_fed = sigmoid(6.0 * qb2f)
        dqb2d = ((qb2d - qb2d ** 3) + 0.15 + 1.60 * b2_fed * at_nest) / 0.12
        b3_phase = sigmoid(6.0 * qb2d)
        dtd2 = b3_phase

        odor_a = 1.0 - b1_fed
        odor_b = b2_phase * (1.0 - b2_fed)
        nectar_a = (1.0 - b2_phase) + b3_phase
        nectar_b = b2_phase * (1.0 - b3_phase)

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny

            amb_tox = boulder_field(boulder, px, py)
            amb_ahead = boulder_field(boulder, px + 0.45 * nx, py + 0.45 * ny)

            dxa, dya = ax - px, ay - py
            ra2 = dxa * dxa + dya * dya
            ra = math.sqrt(ra2 + 0.0025)
            sfa = odor_a * (f_amp_a / (1.0 + ra2 / 25.0)) * 0.5 * (1.0 + (nx * dxa + ny * dya) / ra)
            nca = nectar_a * (1.60 / 1.15) * math.exp(-ra2 / (1.15 ** 2))

            dxb, dyb = bx_c - px, by_c - py
            rb2 = dxb * dxb + dyb * dyb
            rb = math.sqrt(rb2 + 0.0025)
            sfb = odor_b * (f_amp_b / (1.0 + rb2 / 25.0)) * 0.5 * (1.0 + (nx * dxb + ny * dyb) / rb)
            ncb = nectar_b * (1.65 / 1.15) * math.exp(-rb2 / (1.15 ** 2))

            s_food[i] = sfa + sfb + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = 0.5 * amb_tox + 0.65 * amb_ahead + 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i] = nca + ncb
            t_cont[i] = amb_tox

        s_lms = sense_landmarks_perturbed(
            bx, by, ct, st_sin, DEFAULT_LANDMARKS, lm_amps, t, ph_lm,
            single_channel_mode=single_channel_mode,
        )
        pores_now = [sigmoid(-BETA_P * ctrl[i]) for i in range(N_SEC)]
        uptake_now = sum(pores_now[i] * n_cont[i] for i in range(N_SEC)) / N_SEC
        th_h_int = ctrl[2 * N_SEC + 4]
        vx_o, vy_o, om_o = drifted_odometry_t0(vx, vy, om, th, th_h_int, t, drift_prof, drift_scale=drift_sc)

        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om_o, en, vx_o, vy_o, uptake_now, s_lms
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

        off1 = b2_phase * at_nest * sigmoid(10.0 * (2.0 - td1))
        off2 = b3_phase * at_nest * sigmoid(10.0 * (2.0 - td2))
        brood_offload = 3.2 * (off1 + off2) * (en - 0.36)

        d_en = K_EAT * uptake * (1.0 - en) - brood_offload - C_BASAL - C_MOVE * f_mag2 - extra_cost - K_TOX_E * poison
        d_dmg = K_DMG * poison
        return ([vx, vy, dvx, dvy, om, dom, d_en, d_dmg]
                + [dqb1f, dqb1d, dtd1, dqb2f, dqb2d, dtd2]
                + d_ctrl)

    t = 0.0
    steps = int(t_max / dt)
    alive = True
    kidnapped = False
    min_nest_dist_after_kidnap = 99.0
    b3_reached_a_time = None
    max_pos_err = 0.0

    for _ in range(steps):
        k1 = world_ode(state, t)
        s2 = [s + 0.5 * dt * k for s, k in zip(state, k1)]
        k2 = world_ode(s2, t + 0.5 * dt)
        s3 = [s + 0.5 * dt * k for s, k in zip(state, k2)]
        k3 = world_ode(s3, t + 0.5 * dt)
        s4 = [s + dt * k for s, k in zip(state, k3)]
        k4 = world_ode(s4, t + dt)
        state = [s + (dt / 6.0) * (a + 2.0 * b + 2.0 * c + d)
                 for s, a, b, c, d in zip(state, k1, k2, k3, k4)]
        t += dt

        bx, by, _, _, _, _, en, dmg = state[0:8]
        hx_i, hy_i = state[14 + 2 * N_SEC + 2], state[14 + 2 * N_SEC + 3]
        max_pos_err = max(max_pos_err, math.hypot(bx - hx_i, by - hy_i))
        if en <= 0.0 or dmg >= 1.0:
            alive = False
            break

        if not kidnapped and state[12] > 0.5 and math.hypot(bx, by) <= 1.15 and en <= 0.48:
            kidnapped = True
            state[0] = +1.10
            state[1] = -2.85
            state[2] = 0.0
            state[3] = 0.0
            state[4] = state[4] + kidnap_dth
            state[5] = 0.0
        elif kidnapped and b3_reached_a_time is None:
            min_nest_dist_after_kidnap = min(min_nest_dist_after_kidnap, math.hypot(bx, by))
            if math.hypot(bx - ax, by - ay) <= 1.05:
                b3_reached_a_time = t

    end_err = math.hypot(state[0] - state[14 + 2 * N_SEC + 2], state[1] - state[14 + 2 * N_SEC + 3])
    true_shortcut = alive and kidnapped and (b3_reached_a_time is not None) and (min_nest_dist_after_kidnap > 1.50)
    return {
        "alive": alive,
        "kidnapped": kidnapped,
        "b3_reached_a": alive and (b3_reached_a_time is not None),
        "true_shortcut": true_shortcut,
        "max_odom_err": max_pos_err,
        "end_odom_err": end_err,
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


def main():
    n_seeds = 20
    print("=" * 100)
    print("KILL-SHOT FALSIFICATION SUITE (N = 20 DETERMINISTIC SEEDS PER CONDITION)")
    print("=" * 100)

    # ------------------------------------------------------------------
    # 1. KILL-SHOT 1
    # ------------------------------------------------------------------
    print("\n### KILL-SHOT 1: DECENTRALIZED MEMBRANE & NON-HOLONOMIC BODY TEST ###\n")
    ks1_agents = [
        LinearMembrane(),
        HystereticMembrane(),
        DecentralizedTuringMembrane(),
        PoreHysteresisLinearTraction(),
        StackedCentralComplex(),
    ]
    pub_arenas = [
        ("0_noisy_baseline",    "Arena 0: Noisy Foraging + Wave"),
        ("1_symmetric_fork",    "Arena 1: Symmetric +-45d Fork (Holonomic)"),
        ("2_occlusion_swirl",   "Arena 2: 8s Blackout + Swirl (Clears 9.8s)"),
        ("3A_barrier_fed",      "Arena 3A: Mild Toxin Band (Well-Fed E0=0.85)"),
        ("3B_barrier_starving", "Arena 3B: Mild Toxin Band (Starving E0=0.20)"),
    ]
    for a_key, a_title in pub_arenas:
        print(f"=== {a_title} ===")
        print(f"  {'Controller':<30} | {'Survive':>8} | {'Capture%':>8} | {'Mean Dmg':>8} | {'End E':>7} | {'GoalTime':>9}")
        print("  " + "-" * 84)
        for ag in ks1_agents:
            res = [run_trial(ag, a_key, s) for s in range(n_seeds)]
            surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
            cap = 100.0 * sum(1 for r in res if r["reached"]) / n_seeds
            dmg = sum(r["damage"] for r in res) / n_seeds
            ee = sum(r["energy"] for r in res) / n_seeds
            ts = [r["goal_time"] for r in res if r["reached"]]
            t_s = f"{sum(ts)/len(ts):6.2f}s" if ts else "   --  "
            print(f"  {ag.name:<30} | {surv:6.1f}%  | {cap:6.1f}%  | {dmg:8.3f} | {ee:7.3f} | {t_s:>9}")
        print()

    diag_arenas = [
        ("2_star_perm_blackout", "Arena 2*: Permanent Blackout [1.8s, 16.0s] + Swirl"),
        ("1_star_nonholonomic",  "Arena 1*: Non-Holonomic Bilateral Self-Torque Fork"),
    ]
    for v_key, v_title in diag_arenas:
        print(f"=== {v_title} ===")
        print(f"  {'Controller':<30} | {'Survive':>8} | {'Capture%':>8} | {'Mean Dmg':>8} | {'End E':>7} | {'GoalTime':>9}")
        print("  " + "-" * 84)
        for ag in ks1_agents:
            res = [run_ks1_diagnostic_trial(ag, v_key, s) for s in range(n_seeds)]
            surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
            cap = 100.0 * sum(1 for r in res if r["reached"]) / n_seeds
            dmg = sum(r["damage"] for r in res) / n_seeds
            ee = sum(r["energy"] for r in res) / n_seeds
            ts = [r["goal_time"] for r in res if r["reached"]]
            t_s = f"{sum(ts)/len(ts):6.2f}s" if ts else "   --  "
            print(f"  {ag.name:<30} | {surv:6.1f}%  | {cap:6.1f}%  | {dmg:8.3f} | {ee:7.3f} | {t_s:>9}")
        print()

    # ------------------------------------------------------------------
    # 2. KILL-SHOT 2
    # ------------------------------------------------------------------
    print("\n### KILL-SHOT 2: CRUSE-WEHNER 2-SLOT VECTOR BANK vs. 63-CELL PLACE GRID ###\n")
    ag_dual = DualVectorCX()
    ag_2slot_soft = TwoSlotVectorCX(gate_slope_u=14.0, gate_slope_d=8.0, k_u_write=2.20, name="K2a0: TwoSlot (SoftGate)")
    ag_2slot = TwoSlotVectorCX()
    ag_ring = RingPlaceCX()
    ag_lm_2slot = LandmarkTwoSlotCX()
    ag_lm_grid = LandmarkMapCX()

    from experiment6b_odometric_drift_and_loop_closure import run_6b2_dark_box_kidnapping

    print("=== Arena 5B-B: Two Silent Caches + Depletion Switch ===")
    for ag in (ag_dual, ag_2slot_soft, ag_2slot, ag_ring):
        res = [run_5bb_depletion_switch(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        t1 = 100.0 * sum(1 for r in res if r["t1_ok"]) / n_seeds
        sw = 100.0 * sum(1 for r in res if r["t2_cache_a"]) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        dmg = sum(r["damage"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | Surv={surv:5.1f}% | T1Both={t1:5.1f}% | SwitchA={sw:5.1f}% | Dmg={dmg:5.3f} | EndE={ee:5.3f}")
    print()

    print("=== Arena 5B-C: Menzel Dual-Spoke Novel Cross-Arena Shortcut ===")
    for ag in (ag_dual, ag_2slot, ag_ring):
        res = [run_5bc_novel_shortcut(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        sp = 100.0 * sum(1 for r in res if r["b2_done"]) / n_seeds
        sc = 100.0 * sum(1 for r in res if r["true_shortcut"]) / n_seeds
        mnd_l = [r["min_nest_d"] for r in res if r["min_nest_d"] > 0]
        mnd = sum(mnd_l) / len(mnd_l) if mnd_l else 0.0
        dmg = sum(r["damage"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | Surv={surv:5.1f}% | 2Spk={sp:5.1f}% | TrueSC={sc:5.1f}% | MinND={mnd:4.2f} | Dmg={dmg:5.3f} | EndE={ee:5.3f}")
    print()

    print("=== Arena 6A-2: Narrow Symmetric Fork (4.0, +-1.25), Zero Hazard ===")
    for ag in (ag_2slot, ag_ring):
        res = [run_ks2_6a2_narrow_fork(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        hit = 100.0 * sum(1 for r in res if r["reached"]) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | Surv={surv:5.1f}% | Hit={hit:5.1f}% | EndE={ee:5.3f}")
    print()

    print("=== Arena 6B-2: Dark-Box Kidnapping (3.05u Shift + +-80 deg Spin) -> Shortcut A ===")
    for ag in (LockedRingPlaceAdapter(), ag_lm_2slot, ag_lm_grid):
        res = [run_6b2_dark_box_kidnapping(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        sc = 100.0 * sum(1 for r in res if r["true_shortcut"]) / n_seeds
        eerr = sum(r["end_odom_err"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | Surv={surv:5.1f}% | TrueSC={sc:5.1f}% | EndOdomErr={eerr:4.2f}u | EndE={ee:5.3f}")
    print()

    print("=== Out-of-Bounds Cache (-2.5, +4.8) Outside GRID_X x GRID_Y + Distractor Puff ===")
    for ag in (ag_dual, ag_2slot, ag_ring, ag_lm_grid):
        res = [run_ks2_out_of_bounds_cache(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        t1 = 100.0 * sum(1 for r in res if r["t1_ok"]) / n_seeds
        t2 = 100.0 * sum(1 for r in res if r["t2_hit"]) / n_seeds
        dmg = sum(r["damage"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | Surv={surv:5.1f}% | T1Deliv={t1:5.1f}% | T2Hit={t2:5.1f}% | Dmg={dmg:5.3f} | EndE={ee:5.3f}")
    print()

    # ------------------------------------------------------------------
    # 3. KILL-SHOT 3
    # ------------------------------------------------------------------
    print("\n### KILL-SHOT 3: UNCALIBRATED LUMINOSITY + t=0 DRIFT (3A) & SINGLE-CHANNEL ALIASING (3B) ###\n")
    ag_pledge = PledgeSearchCX()

    print("=== 3A-1: Arena 5B-1 (Disappearing Cue + Ridge) w/ Uniform(0.4x, 2.5x) Luminosity + t=0 Drift ===")
    res_3a1 = [run_ks3_5b1_uncalibrated(ag_pledge, s) for s in range(n_seeds)]
    print(f"  {ag_pledge.name:<30} | Surv={100*sum(r['alive'] for r in res_3a1)/n_seeds:5.1f}% | Capture={100*sum(r['reached'] for r in res_3a1)/n_seeds:5.1f}% | Dmg={sum(r['damage'] for r in res_3a1)/n_seeds:5.3f} | EndE={sum(r['energy'] for r in res_3a1)/n_seeds:5.3f}\n")

    print("=== 3A-2: Arena 6B-1 (Depletion Switch) w/ Uniform(0.4x, 2.5x) Food/LM Luminosity + t=0 Drift ===")
    for ag in (LockedRingPlaceAdapter(), ag_lm_grid):
        res = [run_ks3_6b1_uncalibrated(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        t1 = 100.0 * sum(1 for r in res if r["t1_ok"]) / n_seeds
        sw = 100.0 * sum(1 for r in res if r["t2_cache_a"]) / n_seeds
        merr = sum(r["max_odom_err"] for r in res) / n_seeds
        dmg = sum(r["damage"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | Surv={surv:5.1f}% | T1Both={t1:5.1f}% | SwitchA={sw:5.1f}% | MaxErr={merr:5.2f}u | Dmg={dmg:5.3f} | EndE={ee:5.3f}")
    print()

    print("=== 3A-3: Arena 6B-2 (Kidnapping) w/ Uniform(0.4x, 2.5x) Food/LM Luminosity + t=0 Drift ===")
    for ag in (LockedRingPlaceAdapter(), ag_lm_grid):
        res = [run_ks3_6b2_perturbed(ag, s, uncalibrated_3a=True) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        kd = 100.0 * sum(1 for r in res if r["kidnapped"]) / n_seeds
        hit = 100.0 * sum(1 for r in res if r["b3_reached_a"]) / n_seeds
        sc = 100.0 * sum(1 for r in res if r["true_shortcut"]) / n_seeds
        merr = sum(r["max_odom_err"] for r in res) / n_seeds
        dmg = sum(r["damage"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | Surv={surv:5.1f}% | Kidnap={kd:5.1f}% | HitA={hit:5.1f}% | TrueSC={sc:5.1f}% | MaxErr={merr:5.2f}u | Dmg={dmg:5.3f} | EndE={ee:5.3f}")
    print()

    print("=== 3B: Arena 6B-2 (Kidnapping) w/ Single Unlabeled Visual Channel s_vis = sum_m s_lms[m] ===")
    for mode_label, sc_mode in [("Broadcast [s_vis]*4", "broadcast"), ("Ch0-Only [s_vis,0,0,0]", "ch0_only")]:
        res = [run_ks3_6b2_perturbed(ag_lm_grid, s, uncalibrated_3a=False, single_channel_mode=sc_mode) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        kd = 100.0 * sum(1 for r in res if r["kidnapped"]) / n_seeds
        hit = 100.0 * sum(1 for r in res if r["b3_reached_a"]) / n_seeds
        sc = 100.0 * sum(1 for r in res if r["true_shortcut"]) / n_seeds
        eerr = sum(r["end_odom_err"] for r in res) / n_seeds
        dmg = sum(r["damage"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  K ({mode_label:<21}) | Surv={surv:5.1f}% | Kidnap={kd:5.1f}% | HitA={hit:5.1f}% | TrueSC={sc:5.1f}% | EndErr={eerr:5.2f}u | Dmg={dmg:5.3f} | EndE={ee:5.3f}")


if __name__ == "__main__":
    main()
