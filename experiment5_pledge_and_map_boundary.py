"""
Experiment 5: The Map-Free Ceiling & True Allocentric Map Threshold
===================================================================
Tests how far purely map-free continuous ODEs can scale—and isolates the exact
multi-trip ecological boundary where spatially indexed place memory finally
becomes mathematically unavoidable:

  - Agent G (`VectorHomeCX` — Locked Baseline): Imported unmodified from
    `experiment4b_chirality_limits.py`.
  - Agent H (`PledgeSearchCX` — Map-Free Ceiling, +4 Scalar ODEs, Zero 2D Grid):
    Extends VectorHomeCX with:
      1) Continuous `atan2`-free Pledge Winding Accumulator (`phi_wind`) +
         smooth isocontour hairpin tracking while wound (`chi * phi_wind > 0.65`),
         preventing premature interior release inside recurved G-traps.
      2) Smooth Cataglyphis Terminal Search Oscillator (`tau_srch`), sweeping an
         expanding Archimedean spiral around dead-reckoned `g -> 0` when external
         cues are silent.
  - Agent I (`StackedPlaceCX` — Chiral + Vector + Reward-Gated Place Memory):
    Layers a 9x7 continuous Gaussian place-cell reward map `w_cache` above
    `PledgeSearchCX`, writing strictly upon interoceptive nutrient ingestion
    (`uptake > 0.22`) so open-field navigation suffers zero hesitation self-sabotage
    while multi-trip silent food caches survive working-memory distractor overwrite.

STRICT ANTI-CHEAT INVARIANT:
  - Zero edits to `VectorHomeCX` (imported directly).
  - Pure continuous RK4 ODEs; ZERO `if/else`, `min/max`, or discrete pathfinders
    inside any agent controller.
  - ONE single locked parameter set per agent across all arenas (5A-5D).
"""

import math
import random
import experiment4b_chirality_limits as E4B
from layer1_vs_layer2_arena import (
    N_SEC, D_PHI, COS_PHI, SIN_PHI, R_BODY, MASS, DRAG_V, INERTIA, DRAG_W, F_MAX,
    K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG, TAU_P, BETA_P, B_SHIELD,
    ALPHA_TOX_P, ALPHA_CLR_P, W_RING, sigmoid,
)
from experiment4_detour_and_spatial_memory import make_exp4_arena
from experiment4b_chirality_limits import VectorHomeCX, smooth_pos_sqrt, make_trap

# 9 x 7 separable Gaussian place-cell lattice for StackedPlaceCX (K = 63 cells)
GRID_X = [-0.5, 0.4, 1.3, 2.2, 3.1, 4.0, 4.9, 5.8, 6.7]
GRID_Y = [-3.3, -2.2, -1.1, 0.0, +1.1, +2.2, +3.3]
NX_G = len(GRID_X)
NY_G = len(GRID_Y)
N_PLACE = NX_G * NY_G
INV_SIG2 = 1.0 / (0.80 ** 2)


class LockedVectorHomeAdapter:
    """Zero-edit adapter around locked `VectorHomeCX`."""
    name = "G: VectorHomeCX (Locked)"

    def __init__(self):
        self.core = VectorHomeCX()

    def init_state(self):
        return self.core.init_state()

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, vx, vy, _uptake):
        return self.core.deriv_and_act(ctrl, s_food, s_tox, omega, energy, vx, vy)


class PledgeSearchCX:
    """
    Agent H (Map-Free Ceiling — Zero 2D Grid):
      VectorHomeCX + continuous Pledge winding accumulator (`phi_wind` via smooth
      velocity curvature) + Cataglyphis expanding terminal search spiral (`tau_srch`).
    """
    name = "H: PledgeSearchCX (NoMap)"

    def init_state(self):
        # 40 VectorHomeCX states + [uvx, uvy, phi_wind, tau_srch] = 44 scalar ODEs
        return ([-1.0] * N_SEC + [0.02] * N_SEC
                + [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0]
                + [0.0, 0.0, 0.0, 0.0])

    def _core_step(self, ctrl44, s_food, s_tox, omega, energy, vx, vy,
                   cache_vec=(0.0, 0.0), psi_cache=0.0):
        m = ctrl44[0:N_SEC]
        r = ctrl44[N_SEC:2 * N_SEC]
        f_env = ctrl44[2 * N_SEC]
        c_chir = ctrl44[2 * N_SEC + 1]
        hx, hy, th_h, gx, gy, q_home = ctrl44[2 * N_SEC + 2: 2 * N_SEC + 8]
        uvx, uvy, phi_wind, tau_srch = ctrl44[2 * N_SEC + 8: 2 * N_SEC + 12]

        ct_h, st_h = math.cos(th_h), math.sin(th_h)

        # Layer-1 bistable pore shields
        pore_hunger = sigmoid(12.0 * (0.82 - energy))
        sat_close = 0.75 * sigmoid(15.0 * (energy - 0.90))
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + sat_close + ALPHA_TOX_P * s_tox[i]
               - ALPHA_CLR_P * pore_hunger * s_food[i]) / TAU_P for i in range(N_SEC)]

        # Bistable Forage (-1) vs. Inbound Homing (+1) motivational latch
        dq_home = ((q_home - q_home ** 3) - 0.08
                   + 1.85 * sigmoid(15.0 * (energy - 0.88))
                   - 1.85 * sigmoid(15.0 * (0.45 - energy))) / 0.20
        home_mode = sigmoid(5.5 * q_home)

        # Working-memory target vector acquisition & -v path integration:
        # Sharp visibility threshold (msf > 0.14) prevents integrating r_est~26 noise ghosts in silence!
        mean_sf_ext = sum(s_food) / N_SEC
        psi_vis = sigmoid(75.0 * (mean_sf_ext - 0.14))

        uf_x = uf_y = 0.0
        for i in range(N_SEC):
            nx_i = ct_h * COS_PHI[i] - st_h * SIN_PHI[i]
            ny_i = st_h * COS_PHI[i] + ct_h * SIN_PHI[i]
            uf_x += s_food[i] * nx_i
            uf_y += s_food[i] * ny_i
        uf_norm = math.sqrt(uf_x * uf_x + uf_y * uf_y + 1e-4)

        r_est = 5.0 * smooth_pos_sqrt(0.76 / (0.025 + mean_sf_ext) - 1.0)
        g_est_x = r_est * (uf_x / uf_norm)
        g_est_y = r_est * (uf_y / uf_norm)

        dgx = 3.8 * psi_vis * (g_est_x - gx) - vx
        dgy = 3.8 * psi_vis * (g_est_y - gy) - vy

        # Smooth velocity filter -> branch-free 2D trajectory angular turning rate
        duvx = (vx - uvx) / 0.08
        duvy = (vy - uvy) / 0.08
        omega_traj = (uvx * duvy - uvy * duvx) / (uvx * uvx + uvy * uvy + 0.025)

        g_norm_raw = math.sqrt(gx * gx + gy * gy + 0.01)
        h_norm = math.sqrt(hx * hx + hy * hy + 0.01)

        # Cataglyphis expanding terminal search spiral when g -> 0 in silence
        # (suppressed if a confident long-term place-cache vector `psi_cache` is guiding!)
        mean_st = sum(s_tox) / N_SEC
        wall_present = sigmoid(18.0 * (mean_st - 0.035))
        chi = math.tanh(3.5 * c_chir)
        wound_hold = wall_present * sigmoid(5.0 * (chi * phi_wind - 0.65))
        f_raw_gate = sigmoid(10.0 * (f_env - 0.08))
        f_gate = 1.0 - (1.0 - f_raw_gate) * (1.0 - wound_hold)

        # Allow spiral radius (up to 1.85) to expand without `g_norm_raw == r_spiral` self-cutting off at 1.45!
        search_gate = ((1.0 - home_mode) * (1.0 - psi_vis) * (1.0 - psi_cache)
                       * sigmoid(4.0 * (h_norm - 2.3))
                       * sigmoid(3.5 * (2.75 - g_norm_raw))
                       * (1.0 - f_gate))
        dtau_srch = search_gate - 0.50 * (1.0 - search_gate) * tau_srch

        r_spiral = 1.85 * math.tanh(0.45 * tau_srch)
        gx_srch = gx + search_gate * r_spiral * math.cos(2.6 * tau_srch)
        gy_srch = gy + search_gate * r_spiral * math.sin(2.6 * tau_srch)

        # Blend working-memory target vector with optional place-cache vector (0 for Agent H)
        gx_act = (1.0 - psi_cache) * gx_srch + psi_cache * cache_vec[0]
        gy_act = (1.0 - psi_cache) * gy_srch + psi_cache * cache_vec[1]
        g_norm = math.sqrt(gx_act * gx_act + gy_act * gy_act + 0.01)
        g_amp = (0.85 * math.tanh(0.8 * g_norm)
                 + 0.35 * search_gate)  # Keeps brisk search speed during local spiral
        h_amp = 0.95 * math.tanh(0.7 * h_norm)

        s_goal = [0.0] * N_SEC
        for i in range(N_SEC):
            nx_i = ct_h * COS_PHI[i] - st_h * SIN_PHI[i]
            ny_i = st_h * COS_PHI[i] + ct_h * SIN_PHI[i]
            inc_g = 0.5 * (1.0 + (nx_i * gx_act + ny_i * gy_act) / g_norm)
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

        mean_sg = sum(s_goal) / N_SEC
        sg_sum = 0.10 + sum(s_goal)
        los_tox = sum(s_goal[i] * s_tox[i] for i in range(N_SEC)) / sg_sum
        motive = (1.0 - home_mode) * sigmoid(12.0 * (0.68 - energy)) + home_mode
        goal_near = sigmoid(12.0 * (mean_sg - 0.08))
        los_blocked = sigmoid(8.0 * (los_tox - 0.36))
        not_crossing = 1.0 - starve_mod * (1.0 - home_mode)
        frust = motive * goal_near * los_blocked * not_crossing

        df_env = (-f_env + frust) / 0.50

        tox_l = sum(s_goal[i] * (s_tox[(i + 2) % N_SEC] + s_tox[(i + 3) % N_SEC]) for i in range(N_SEC)) / sg_sum
        tox_r = sum(s_goal[i] * (s_tox[(i - 2) % N_SEC] + s_tox[(i - 3) % N_SEC]) for i in range(N_SEC)) / sg_sum
        f_asym = 1.50 * (tox_r - tox_l)

        # While wound (`wound_hold` active), resist premature chirality reset or sign-flip!
        asym_drive = (1.0 - 0.85 * wound_hold) * 0.85 * f_asym
        dc_chir = (f_gate * ((c_chir - c_chir ** 3) + asym_drive)
                   - 0.45 * (1.0 - f_gate) * c_chir) / 0.18

        # Pledge winding accumulator integrates trajectory turning while contouring
        dphi_wind = f_gate * omega_traj - 1.20 * (1.0 - f_gate) * phi_wind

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
        # Suppress direct chamber-leaping vigor while still wound (> 0.65 rad), and add
        # smooth isocontour normal spring so 180 deg convex hook tips are wrapped cleanly!
        eff_vigor = g_vigor * (1.0 - 0.92 * wound_hold)
        eff_recoil = w_recoil * (1.0 - 0.50 * f_gate)
        iso_pull = wound_hold * 15.0 * (0.18 - mean_st)

        drive = [
            2.6 * eff_vigor * r[i] + (iso_pull - eff_recoil) * s_tox[i]
            + tan_gain * (s_tox[(i - 4) % N_SEC] - s_tox[(i + 4) % N_SEC])
            for i in range(N_SEC)
        ]
        extra_cost = 0.0006 * f_gate * (chi * chi) + 0.0005
        d44 = dm + dr + [df_env, dc_chir, vx, vy, omega, dgx, dgy, dq_home,
                         duvx, duvy, dphi_wind, dtau_srch]
        return d44, pores, drive, extra_cost, home_mode, psi_vis

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, vx, vy, _uptake):
        d44, pores, drive, extra_cost, _hm, _pv = self._core_step(
            ctrl, s_food, s_tox, omega, energy, vx, vy
        )
        return d44, pores, drive, extra_cost


class StackedPlaceCX:
    """
    Agent I (Complete Stacked Navigation Hierarchy):
      Layers a 9x7 continuous RBF place-reward memory `w_cache` above `PledgeSearchCX`.
      Writes STRICTLY upon genuine interoceptive nutrient ingestion (`uptake > 0.22`)
      at path-integrated `(hx, hy)`, preventing open-field hesitation self-sabotage
      while preserving multi-trip silent food-cache coordinates across distractor puffs.
    """
    name = "I: StackedPlaceCX (+Map)"

    def __init__(self):
        self.pledge = PledgeSearchCX()

    def init_state(self):
        return self.pledge.init_state() + [0.0] * N_PLACE

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, vx, vy, uptake):
        c44 = ctrl[:44]
        w_cache = ctrl[44:]

        hx = c44[2 * N_SEC + 2]
        hy = c44[2 * N_SEC + 3]
        q_home = c44[2 * N_SEC + 7]
        home_mode_est = sigmoid(5.5 * q_home)
        mean_sf_ext = sum(s_food) / N_SEC
        psi_vis_est = sigmoid(75.0 * (mean_sf_ext - 0.14))

        # Population-vector decode of rewarded cache center (cx_hat, cy_hat)
        w_tot = sum(w_cache)
        cx_num = cy_num = 0.0
        idx = 0
        for a in range(NX_G):
            gxa = GRID_X[a]
            for b in range(NY_G):
                wk = w_cache[idx]
                cx_num += wk * gxa
                cy_num += wk * GRID_Y[b]
                idx += 1
        denom = 0.15 + w_tot
        cx_hat, cy_hat = cx_num / denom, cy_num / denom

        # Confident cache recall only when a cache has been rewarded (w_tot > 0.65),
        # agent is hungry/foraging, and no live external odor is broadcasting!
        psi_cache = (sigmoid(12.0 * (w_tot - 0.65))
                     * (1.0 - home_mode_est)
                     * (1.0 - psi_vis_est))
        cache_vec = (cx_hat - hx, cy_hat - hy)

        d44, pores, drive, base_cost, _hm, _pv = self.pledge._core_step(
            c44, s_food, s_tox, omega, energy, vx, vy,
            cache_vec=cache_vec, psi_cache=psi_cache,
        )

        # Reward-gated place-cell write strictly upon real nutrient ingestion:
        # Multiplying by `uptake` guarantees exact 0.000000 write rate on empty ground!
        reward_write = uptake * sigmoid(18.0 * (uptake - 0.22))
        ex = [math.exp(-((hx - gx) ** 2) * INV_SIG2) for gx in GRID_X]
        ey = [math.exp(-((hy - gy) ** 2) * INV_SIG2) for gy in GRID_Y]

        dw_cache = []
        idx = 0
        for a in range(NX_G):
            exa = ex[a]
            for b in range(NY_G):
                phi_k = exa * ey[b]
                dw_cache.append(-w_cache[idx] / 120.0 + 5.00 * reward_write * phi_k)
                idx += 1

        extra_cost = base_cost + 0.0008 + 0.0010 * (w_tot / N_PLACE)
        return d44 + dw_cache, pores, drive, extra_cost


# ==============================================================================
# Arena Runners: 5A (G-Trap), 5B (Disappearing Cue & Homing), 5C (Two-Trip Cache),
# and 5D (Full Open-Field & Detour Regression Suite)
# ==============================================================================

def run_single_trip(agent, arena_source, key, seed, dt=0.035):
    if arena_source == "trap4b":
        (sx0, sy0), e0, t_max, foods, fields_t = make_trap(key)
        def fields_fn(x, y, t):
            occ, amb = fields_t(x, y, t)
            return occ, amb, [], (0.0, 0.0, 0.0)
    else:
        sx0, sy0 = 0.0, 0.0
        e0, t_max, foods, fields_fn = make_exp4_arena(key)

    key_id = sum((idx + 1) * ord(ch) for idx, ch in enumerate(key))
    rng = random.Random(210000 + key_id + seed * 41)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    state = [sx0, sy0, 0.0, 0.0, 0.0, 0.0, e0, 0.0] + agent.init_state()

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
            for hx_c, hy_c, h_amp, h_rad in haz_list:
                dx, dy = hx_c - px, hy_c - py
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                tc += h_amp * math.exp(-r2 / (h_rad ** 2))
                stx += h_amp * (1.1 / (1.0 + r2 / (1.55 ** 2))) * inc

            s_food[i] = occ_global * sf + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = stx + 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i] = nc
            t_cont[i] = tc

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
        if satiated and nest_return_time is None and math.hypot(bx - sx0, by - sy0) <= 1.10:
            nest_return_time = t

    return {
        "alive": alive,
        "food_reached": alive and (food_time is not None),
        "food_time": food_time,
        "returned_home": alive and (nest_return_time is not None),
        "return_time": nest_return_time,
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


def run_arena_5c_two_trip(agent, seed, t_max=40.0, dt=0.035):
    """
    Arena 5C: Two-Trip Silent Cache Return (The True Map Threshold)
      - Home Nest at (0.0, 0.0), boulder ridge at (2.30, +0.35..+1.75),
        Perennial Rich Cache at (4.8, +1.6, amp=1.60).
      - Trip 1: Cache broadcasts odor until agent satiates (q_visited latches -> +1),
        then odor shuts off permanently while physical nectar remains in the cache.
      - Home Delivery: Returning to (0.0, 0.0) offloads harvested energy to the
        nest brood (lowering E -> 0.36 to trigger Trip 2 foraging).
      - Trip 2 Distractor Puff: A 2.0s empty floral scent puff at (0.4, -2.5)
        fires around t in [15.5, 17.5s] (zero actual nutrients!), testing whether
        working-memory vector overwrite wipes single-vector agents (G & H) while
        reward-gated spatial place memory (I) returns to the silent perennial cache.
    """
    rng = random.Random(260000 + seed * 47)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    boulder = [(2.30, +0.35), (2.30, +1.05), (2.30, +1.75)]
    cx_food, cy_food, f_amp = 4.8, +1.6, 1.60
    dx_puff, dy_puff = 0.4, -2.5

    # World state: [bx, by, vx, vy, th, om, en, dmg, q_odor_shut, q_delivered, tau_trip2] + ctrl
    state = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.56, 0.0, -1.0, -1.0, 0.0] + agent.init_state()

    def boulder_tox(x, y):
        prod_clear = 1.0
        for wx, wy in boulder:
            d2 = (x - wx) ** 2 + (y - wy) ** 2
            prod_clear *= (1.0 - 0.95 * math.exp(-d2 / (0.62 ** 2)))
        return 2.85 * (1.0 - prod_clear)

    def world_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm, q_shut, q_deliv, tau_t2 = st[0:11]
        ctrl = st[11:]
        ct, st_sin = math.cos(th), math.sin(th)

        # Continuous bistable world latches for Trip-1 odor shutoff & nest delivery
        dq_shut = ((q_shut - q_shut ** 3) + 0.15 + 1.80 * sigmoid(18.0 * (en - 0.88))) / 0.15
        cache_odor_on = 1.0 - sigmoid(6.0 * q_shut)

        r_nest = math.hypot(bx, by)
        at_nest = sigmoid(8.0 * (0.95 - r_nest))
        trip1_done = sigmoid(6.0 * q_shut)
        # Latch delivery permanently (+0.15 > -F_crit) once agent returns home after Trip 1
        dq_deliv = ((q_deliv - q_deliv ** 3) + 0.15 + 1.60 * trip1_done * at_nest) / 0.12
        trip2_started = sigmoid(6.0 * q_deliv)
        dtau_t2 = trip2_started

        # Ephemeral empty floral puff at (0.4, -2.5) blooms for 2.6s upon Trip-2 departure
        puff_on = sigmoid(10.0 * (tau_t2 - 0.4)) * sigmoid(10.0 * (3.0 - tau_t2))

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny

            amb_tox = boulder_tox(px, py)
            amb_ahead = boulder_tox(px + 0.45 * nx, py + 0.45 * ny)

            # Real perennial cache (odor only while cache_odor_on; contact nectar always!)
            dx, dy = cx_food - px, cy_food - py
            r2 = dx * dx + dy * dy
            r = math.sqrt(r2 + 0.0025)
            inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
            sf_cache = cache_odor_on * (f_amp / (1.0 + r2 / 25.0)) * inc
            nc_cache = (f_amp / 1.15) * math.exp(-r2 / (1.15 ** 2))

            # Empty distractor puff (odor only, ZERO contact nectar!)
            ddx, ddy = dx_puff - px, dy_puff - py
            dr2 = ddx * ddx + ddy * ddy
            dr_d = math.sqrt(dr2 + 0.0025)
            inc_d = 0.5 * (1.0 + (nx * ddx + ny * ddy) / dr_d)
            sf_puff = puff_on * (1.45 / (1.0 + dr2 / 25.0)) * inc_d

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
    trip1_fed = False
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

        if not trip1_fed and en >= 0.88:
            trip1_fed = True
        if trip1_fed and not delivered_home and math.hypot(bx, by) <= 1.05 and en <= 0.45:
            delivered_home = True
        if delivered_home and trip2_cache_time is None:
            if math.hypot(bx - cx_food, by - cy_food) <= 1.05:
                trip2_cache_time = t

    return {
        "alive": alive,
        "trip1_delivered": alive and delivered_home,
        "trip2_returned": alive and (trip2_cache_time is not None),
        "trip2_time": trip2_cache_time,
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


def main():
    agents = [LockedVectorHomeAdapter(), PledgeSearchCX(), StackedPlaceCX()]
    n_seeds = 20

    print("EXPERIMENT 5: THE MAP-FREE CEILING & TRUE ALLOCENTRIC MAP THRESHOLD")
    print(f"  Importing locked VectorHomeCX zero-edit from {E4B.__name__}.py | Pure RK4\n")

    # 1. Arena 5A (Recurved G-Trap Replay) & 5B-1 (Disappearing Cue Replay)
    for key, title in [
        ("4B1_recurved_g_trap",         "Arena 5A: Recurved G-Trap Spiral (Trap 4B-1 Exact Replay)"),
        ("4B3_disappearing_cue_detour", "Arena 5B-1: Disappearing Cue + Ridge Detour (Trap 4B-3 Exact Replay)"),
    ]:
        print(f"=== {title} ===")
        print(f"  {'Agent':<26} | {'Survive':>8} | {'Food%':>7} | {'Mean Dmg':>8} | {'End E':>7} | {'Time-to-Goal':>12}")
        print("  " + "-" * 84)
        for ag in agents:
            res = [run_single_trip(ag, "trap4b", key, s) for s in range(n_seeds)]
            surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
            food = 100.0 * sum(1 for r in res if r["food_reached"]) / n_seeds
            dmg = sum(r["damage"] for r in res) / n_seeds
            end_e = sum(r["energy"] for r in res) / n_seeds
            ts = [r["food_time"] for r in res if r["food_reached"]]
            t_str = f"{sum(ts) / len(ts):6.2f} s" if ts else "    --  "
            print(f"  {ag.name:<26} | {surv:6.1f}%  | {food:5.1f}%  | {dmg:8.3f} | {end_e:7.3f} | {t_str:>12}")
        print()

    # 2. Arena 5B-2 (Silent-Nest Homing Check)
    print("=== Arena 5B-2: Silent-Nest Homing Check (Trap 4B-2 Exact Replay) ===")
    print(f"  {'Agent':<26} | {'Survive':>8} | {'HomeRet%':>8} | {'Mean Dmg':>8} | {'End E':>7} | {'RoundTrip':>12}")
    print("  " + "-" * 85)
    for ag in agents:
        res = [run_single_trip(ag, "trap4b", "4B2_silent_nest_homing", s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        ret = 100.0 * sum(1 for r in res if r["returned_home"]) / n_seeds
        dmg = sum(r["damage"] for r in res) / n_seeds
        end_e = sum(r["energy"] for r in res) / n_seeds
        ts = [r["return_time"] for r in res if r["returned_home"]]
        t_str = f"{sum(ts) / len(ts):6.2f} s" if ts else "    --  "
        print(f"  {ag.name:<26} | {surv:6.1f}%  | {ret:6.1f}%  | {dmg:8.3f} | {end_e:7.3f} | {t_str:>12}")
    print()

    # 3. Arena 5C: Two-Trip Silent Cache Return (The True Map Threshold)
    print("=== Arena 5C: Two-Trip Silent Cache Return + Distractor Puff (The True Map Threshold) ===")
    print(f"  {'Agent':<26} | {'Survive':>8} | {'Trip1Deliv':>10} | {'Trip2Cache%':>11} | {'Mean Dmg':>8} | {'End E':>7} | {'Trip2Time':>10}")
    print("  " + "-" * 98)
    for ag in agents:
        res = [run_arena_5c_two_trip(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        t1 = 100.0 * sum(1 for r in res if r["trip1_delivered"]) / n_seeds
        t2 = 100.0 * sum(1 for r in res if r["trip2_returned"]) / n_seeds
        dmg = sum(r["damage"] for r in res) / n_seeds
        end_e = sum(r["energy"] for r in res) / n_seeds
        ts = [r["trip2_time"] for r in res if r["trip2_returned"]]
        t_str = f"{sum(ts) / len(ts):6.2f} s" if ts else "    --  "
        print(f"  {ag.name:<26} | {surv:6.1f}%  | {t1:8.1f}%  | {t2:9.1f}%  | {dmg:8.3f} | {end_e:7.3f} | {t_str:>10}")
    print()

    # 4. Arena 5D: Full Regression Control Suite (4A, 4B, 4C, 4D-1, 4D-2, 4D-3)
    print("=== Arena 5D: Full Regression Control Suite (Arenas 4A, 4B, 4C, 4D-1, 4D-2, 4D-3) ===")
    for r_key, r_label in [
        ("4A_h1_replay",           "5D-1 (4A Holdout H1)"),
        ("4B_deep_u_canyon",       "5D-2 (4B Deep U-Canyon)"),
        ("4C_double_baffle_smaze", "5D-3 (4C S-Maze)"),
        ("4D1_ctrl_fork",          "5D-4 (4D-1 Sym Fork)"),
        ("4D2_ctrl_fed",           "5D-5 (4D-2 Well-Fed)"),
        ("4D3_ctrl_starving",      "5D-6 (4D-3 Starving)"),
    ]:
        row_cells = []
        for ag in agents:
            res = [run_single_trip(ag, "exp4", r_key, s) for s in range(n_seeds)]
            surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
            food = 100.0 * sum(1 for r in res if r["food_reached"]) / n_seeds
            dmg = sum(r["damage"] for r in res) / n_seeds
            row_cells.append(f"{ag.name[:10]}: S={surv:4.0f}% F={food:4.0f}% D={dmg:.2f}")
        print(f"  {r_label:<24} | " + " | ".join(row_cells))


if __name__ == "__main__":
    main()
