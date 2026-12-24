"""
Experiment 6A: Exposing the Centroid Phantom-Midpoint Trap & Locking Direct
Place-to-Ring Projection (`experiment6a_place_to_ring_readout.py`)
===========================================================================
Tests whether collapsing a multi-modal 2D place map into a Cartesian centroid
`(cx_hat, cy_hat)` prior to entering the Layer-2 compass ring recreates the
Symmetric-Fork / Phantom-Midpoint bug one level up—and verifies that projecting
each place cell's allocentric bearing `u_k = (x_k - h) / d_k` directly into the
16-sector compass ring (`J: RingPlaceCX`) lets Layer 2's existing Mexican-hat
lateral inhibition break symmetry cleanly with ZERO new memory states and ZERO
regressions on 5B-1, 5B-A, 5B-B, and 5B-C.

STRICT ANTI-CHEAT INVARIANT:
  - Zero edits to locked `I: StackedPlaceCX` (`MultiCachePlaceCX` imported
    unmodified from `experiment5b_vector_vs_place_map.py`).
  - Pure continuous RK4 ODEs; ZERO `if/else`, `min/max`, or discrete flags
    inside `RingPlaceCX` (or any controller).
  - ONE single locked parameter set per agent across all 6 arenas (6A-1, 6A-2,
    5B-1, 5B-A, 5B-B, 5B-C).
"""

import math
import random
from layer1_vs_layer2_arena import (
    N_SEC, D_PHI, COS_PHI, SIN_PHI, R_BODY, MASS, DRAG_V, INERTIA, DRAG_W, F_MAX,
    K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG, TAU_P, BETA_P, B_SHIELD,
    ALPHA_TOX_P, ALPHA_CLR_P, W_RING, sigmoid,
)
from experiment4b_chirality_limits import smooth_pos_sqrt
from experiment5_pledge_and_map_boundary import (
    GRID_X, GRID_Y, NX_G, NY_G, N_PLACE, INV_SIG2, run_single_trip,
)
from experiment5b_vector_vs_place_map import (
    PledgeSearchCX,
    DualVectorCX,
    MultiCachePlaceCX,
    boulder_field,
    run_5ba_single_cache_distractor,
    run_5bb_depletion_switch,
    run_5bc_novel_shortcut,
)


class RingPlaceCX:
    """
    Agent J (`RingPlaceCX` — Direct Allocentric Place-to-Ring Projection, 107 ODEs):
      - Zero new ODE states compared to `I: StackedPlaceCX` (44 PledgeSearchCX + 63 place cells).
      - Eliminates Cartesian centroid averaging `(cx_hat, cy_hat)`: each place cell `k`
        projects its allocentric unit bearing `u_k = (x_k - h) / d_k` directly onto
        the 16-sector compass ring via narrow raised-cosine tuning `((1 + n_i . u_k)/2)^16`,
        normalized across sectors by smooth L4 angular norm (preserving bimodal peaks!).
      - Eliminates centroid leaks in:
          1) Arrival/extinction gating: driven purely by local place-field overlap
             `v_loc(h) = sum_k w_k * phi_k(h)`.
          2) Pledge `los_tox` / `tox_l` / `tox_r` frustration alignment: aligned to the
             ring-selected goal focus `s_focus[i]` rather than an averaged vector.
    """
    name = "J: RingPlaceCX (DirectRing)"

    def init_state(self):
        return ([-1.0] * N_SEC + [0.02] * N_SEC
                + [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0]
                + [0.0, 0.0, 0.0, 0.0]
                + [0.0] * N_PLACE)

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, vx, vy, uptake):
        m = ctrl[0:N_SEC]
        r = ctrl[N_SEC:2 * N_SEC]
        f_env = ctrl[2 * N_SEC]
        c_chir = ctrl[2 * N_SEC + 1]
        hx, hy, th_h, gx, gy, q_home = ctrl[2 * N_SEC + 2: 2 * N_SEC + 8]
        uvx, uvy, phi_wind, tau_srch = ctrl[2 * N_SEC + 8: 2 * N_SEC + 12]
        w_cache = ctrl[44:]

        ct_h, st_h = math.cos(th_h), math.sin(th_h)

        # 1. Layer-1 bistable pore shields
        pore_hunger = sigmoid(12.0 * (0.82 - energy))
        sat_close = 0.75 * sigmoid(15.0 * (energy - 0.90))
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + sat_close + ALPHA_TOX_P * s_tox[i]
               - ALPHA_CLR_P * pore_hunger * s_food[i]) / TAU_P for i in range(N_SEC)]

        # 2. Bistable Forage (-1) vs. Inbound Homing (+1) motivational latch
        dq_home = ((q_home - q_home ** 3) - 0.08
                   + 1.85 * sigmoid(15.0 * (energy - 0.88))
                   - 1.85 * sigmoid(15.0 * (0.45 - energy))) / 0.20
        home_mode = sigmoid(5.5 * q_home)

        # 3. Working-memory target vector & noise-floor rejection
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

        dgx = 3.8 * psi_vis * (g_est_x - gx) - vx
        dgy = 3.8 * psi_vis * (g_est_y - gy) - vy

        # 4. Smooth velocity filter -> branch-free 2D trajectory turning rate
        duvx = (vx - uvx) / 0.08
        duvy = (vy - uvy) / 0.08
        omega_traj = (uvx * duvy - uvy * duvx) / (uvx * uvx + uvy * uvy + 0.025)

        g_norm_raw = math.sqrt(gx * gx + gy * gy + 0.01)
        h_norm = math.sqrt(hx * hx + hy * hy + 0.01)

        # 5. Direct Allocentric Place-to-Ring Projection (ZERO Cartesian centroid!)
        w_tot = sum(w_cache)
        exact_gate = (w_tot / (0.02 + w_tot)) * sigmoid(10.0 * (w_tot - 0.95))
        psi_cache = exact_gate * (1.0 - home_mode) * (1.0 - psi_vis)

        ex = [math.exp(-((hx - gx_i) ** 2) * INV_SIG2) for gx_i in GRID_X]
        ey = [math.exp(-((hy - gy_i) ** 2) * INV_SIG2) for gy_i in GRID_Y]

        ang_raw = [0.0] * N_SEC
        ang_rad = [0.0] * N_SEC
        v_loc = 0.0
        idx = 0
        for a in range(NX_G):
            gxa = GRID_X[a]
            exa = ex[a]
            dx_k = gxa - hx
            for b in range(NY_G):
                gyb = GRID_Y[b]
                wk = w_cache[idx]
                phi_k = exa * ey[b]
                v_loc += wk * phi_k

                wk2 = wk * wk
                d_k = math.sqrt(dx_k * dx_k + (gyb - hy) * (gyb - hy) + 0.04)
                pk = (wk2 * wk2) * math.exp(-0.75 * d_k)
                rad_k = math.tanh(0.90 * d_k)
                pr_k = pk * rad_k
                dy_k = gyb - hy
                inv_d = 1.0 / d_k

                for i in range(N_SEC):
                    u = 0.5 * (1.0 + (nx_w[i] * dx_k + ny_w[i] * dy_k) * inv_d)
                    u2 = u * u
                    u4 = u2 * u2
                    u8 = u4 * u4
                    kap = u8 * u8  # ((1 + cos)/2)^16: ~20 deg half-width (Nyquist-matched to 22.5 deg ring & 0.9 grid)
                    ang_raw[i] += pk * kap
                    ang_rad[i] += pr_k * kap
                idx += 1

        # Smooth L4 angular normalization (preserves equal height on bimodal forks without max()!)
        z4 = 1e-16 + sum((a_i * a_i) ** 2 for a_i in ang_raw)
        inv_z = 1.0 / math.sqrt(math.sqrt(z4))
        s_place = [0.92 * ang_rad[i] * inv_z for i in range(N_SEC)]

        # 6. Cataglyphis expanding terminal search spiral when g -> 0 and no place memory guides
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
            s_mem_i = (1.0 - psi_cache) * (g_amp_wm * inc_g_wm) + psi_cache * s_place[i]
            s_forage_i = s_food[i] + (1.0 - psi_vis) * s_mem_i
            s_goal[i] = (1.0 - home_mode) * s_forage_i + home_mode * (h_amp * inc_h)

        # 7. Ring-selected goal focus for Pledge frustration & chirality (zero bimodal averaging leak!)
        starve_mod = sigmoid(10.0 * (0.38 - energy))
        w_food_forage = 0.75 + 3.60 * starve_mod
        w_goal = (1.0 - home_mode) * w_food_forage + home_mode * 2.15
        w_tox_ring = 2.35
        w_recoil = 3.80 * (1.0 - 0.75 * starve_mod * (1.0 - home_mode))

        r_sum = 0.25 + sum(r)
        att_goal = sum(r[i] * s_goal[i] for i in range(N_SEC)) / r_sum
        att_tox = sum(r[i] * s_tox[i] for i in range(N_SEC)) / r_sum
        g_vigor = sigmoid(6.0 * (0.28 + w_goal * att_goal - 2.45 * att_tox))

        # Gate open-flight obstacle detection strictly by the ring-selected bump `r[i]`;
        # once contouring (`f_gate -> 1`), track the selected allocentric goal peak cleanly
        s_focus = [
            s_goal[i] * ((1.0 - f_gate) * (0.04 + r[i] + 0.35 * (r[(i + 1) % N_SEC] + r[(i - 1) % N_SEC])) + f_gate)
            for i in range(N_SEC)
        ]
        sfoc_sum = 0.08 + sum(s_focus)
        los_tox = sum(s_focus[i] * s_tox[i] for i in range(N_SEC)) / sfoc_sum

        # Bandwidth-invariant L4 goal strength so narrow q=16 peaks and broad q=1 cues share one threshold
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
            advect = (omega / (2.0 * D_PHI)) * (r[(i + 1) % N_SEC] - r[(i - 1) % N_SEC])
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

        # 8. Place-map plasticity: local overlap `v_loc(h)` gates empty-site extinction (zero centroid!)
        reward_write = (1.0 - home_mode) * uptake * sigmoid(18.0 * (uptake - 0.28))
        at_remembered_field = v_loc / (0.10 + v_loc)
        empty_visit = ((1.0 - home_mode) * (1.0 - psi_vis)
                       * at_remembered_field * sigmoid(18.0 * (0.04 - uptake)))

        dw_cache = []
        idx = 0
        for a in range(NX_G):
            exa = ex[a]
            for b in range(NY_G):
                phi_k = exa * ey[b]
                dw_cache.append(-w_cache[idx] / 220.0
                                + 5.20 * reward_write * phi_k * (1.25 - w_cache[idx])
                                - 2.60 * empty_visit * w_cache[idx] * phi_k)
                idx += 1

        base_cost = 0.0006 * f_gate * (chi * chi) + 0.0005
        extra_cost = base_cost + 0.0004 * (w_tot / (1.0 + w_tot))
        d44 = dm + dr + [df_env, dc_chir, vx, vy, omega, dgx, dgy, dq_home,
                         duvx, duvy, dphi_wind, dtau_srch]
        return d44 + dw_cache, pores, drive, extra_cost


# ==============================================================================
# Symmetric Equidistant Two-Cache Arenas: 6A-1 (Wide Fork + Hazard) & 6A-2 (Narrow Phantom Midpoint)
# ==============================================================================

def consolidate_symmetric_caches(agent, cache_a, cache_b, dt=0.035, bout_dur=2.0):
    """
    Consolidates two equally rewarded caches strictly by integrating `agent.deriv_and_act`
    during matched feeding bouts at `cache_a` and `cache_b` (averaged across A->B and B->A
    orders so neither cache has a recency bias!), then resets physical/odometric departure
    state cleanly to the Nest (0, 0) for the silent Trip-2 symmetric test.
    """
    s_z = [0.0] * N_SEC
    steps = int(bout_dur / dt)

    def run_order(first_pt, second_pt):
        ctrl = agent.init_state()
        for cx_p, cy_p in (first_pt, second_pt):
            ctrl[2 * N_SEC + 2] = cx_p
            ctrl[2 * N_SEC + 3] = cy_p
            ctrl[2 * N_SEC + 7] = -1.0  # active foraging state during meal
            for _ in range(steps):
                d_ctrl, _, _, _ = agent.deriv_and_act(ctrl, s_z, s_z, 0.0, 0.55, 0.0, 0.0, 0.78)
                ctrl = [c + dt * dc for c, dc in zip(ctrl, d_ctrl)]
        return ctrl

    c_ab = run_order(cache_a, cache_b)
    c_ba = run_order(cache_b, cache_a)

    # Fresh Trip-2 departure state at Nest (0,0) with exact symmetric consolidated memory!
    ctrl0 = agent.init_state()
    for k in range(44, len(ctrl0)):
        ctrl0[k] = 0.5 * (c_ab[k] + c_ba[k])
    return ctrl0


def run_6a_symmetric_silent_fork(agent, arena_mode, seed, t_max=22.0, dt=0.035):
    """
    Runs Trip 2 departing from Nest (0, 0) with two equally rewarded silent caches:
      - `6A1_wide_hazard`: Caches at (3.8, +2.4) and (3.8, -2.4) + lethal central
        toxin core at (2.05, 0.0) on the y = 0 symmetry axis (memory-domain mirror
        of Experiment 2's Arena 1!).
      - `6A2_narrow_phantom`: Caches at (4.0, +1.25) and (4.0, -1.25) with ZERO
        hazard anywhere! Compact localized feeders (`sigma_nc = 0.48`, capture
        radius `r <= 0.72`) leave the `(4.0, 0.0)` midpoint completely barren.
    """
    rng = random.Random(610000 + (1000 if arena_mode == "6A2_narrow_phantom" else 0) + seed * 53)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    th0 = rng.uniform(-0.04, +0.04)

    if arena_mode == "6A1_wide_hazard":
        cache_a = (3.8, +2.4)
        cache_b = (3.8, -2.4)
        sigma_nc = 0.68
        cap_rad = 0.85
        e0 = 0.44
    elif arena_mode == "6A2_narrow_phantom":
        cache_a = (4.0, +1.25)
        cache_b = (4.0, -1.25)
        sigma_nc = 0.38
        cap_rad = 0.68
        e0 = 0.25  # Hungry Trip-2 departure (~13s survival horizon vs ~5.7s direct travel time)
    elif arena_mode == "6A3_subcritical_hazard":
        # Sub-critical fork (0.75 * Y^2 = 2.57 -> y=0 stays attracting for centroid all the way to x = 3.43,
        # driving centroid readout head-first into the centerline hazard cup at x = 2.45!)
        cache_a = (5.2, +1.85)
        cache_b = (5.2, -1.85)
        sigma_nc = 0.65
        cap_rad = 0.85
        e0 = 0.44
    else:
        raise ValueError(arena_mode)

    ctrl0 = consolidate_symmetric_caches(agent, cache_a, cache_b, dt=dt)
    ctrl0[2 * N_SEC + 4] = th0  # sync internal heading to initial body heading
    state = [0.0, 0.0, 0.0, 0.0, th0, 0.0, e0, 0.0] + ctrl0

    ax, ay = cache_a
    bx_c, by_c = cache_b

    haz_x = 2.25 if arena_mode == "6A1_wide_hazard" else 2.45

    def center_hazard(x, y):
        if arena_mode not in ("6A1_wide_hazard", "6A3_subcritical_hazard"):
            return 0.0
        # Compact lethal toxin cup centered on y = 0 (strictly inside |y| < 0.70, clear of diagonal rays!)
        pts = [(haz_x - 0.30, -0.34), (haz_x, 0.0), (haz_x - 0.30, +0.34)]
        prod_clear = 1.0
        for hx_p, hy_p in pts:
            d2 = (x - hx_p) ** 2 + (y - hy_p) ** 2
            prod_clear *= (1.0 - 0.96 * math.exp(-d2 / (0.40 ** 2)))
        return 4.60 * (1.0 - prod_clear)

    def world_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm = st[0:8]
        ctrl = st[8:]
        ct, st_sin = math.cos(th), math.sin(th)

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny

            amb_tox = center_hazard(px, py)

            ra2 = (ax - px) ** 2 + (ay - py) ** 2
            rb2 = (bx_c - px) ** 2 + (by_c - py) ** 2
            nca = 1.45 * math.exp(-ra2 / (sigma_nc ** 2))
            ncb = 1.45 * math.exp(-rb2 / (sigma_nc ** 2))

            # Both caches are 100% silent on Trip 2 (only background zero-mean sensor ripple!)
            s_food[i] = 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = amb_tox + 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i] = nca + ncb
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

        d_en = K_EAT * uptake * (1.0 - en) - C_BASAL - C_MOVE * f_mag2 - extra_cost - K_TOX_E * poison
        d_dmg = K_DMG * poison
        return [vx, vy, dvx, dvy, om, dom, d_en, d_dmg] + d_ctrl

    t = 0.0
    steps = int(t_max / dt)
    alive = True
    reached_time = None
    chosen_branch = None
    min_haz_dist = 99.0
    midpoint_dwell_steps = 0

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

        min_haz_dist = min(min_haz_dist, math.hypot(bx - haz_x, by))
        if abs(bx - ax) <= 0.85 and abs(by) <= 0.48:
            midpoint_dwell_steps += 1

        if reached_time is None:
            if math.hypot(bx - ax, by - ay) <= cap_rad:
                reached_time = t
                chosen_branch = "A(+Y)"
            elif math.hypot(bx - bx_c, by - by_c) <= cap_rad:
                reached_time = t
                chosen_branch = "B(-Y)"

    return {
        "alive": alive,
        "reached": alive and (reached_time is not None),
        "branch": chosen_branch,
        "time": reached_time,
        "damage": state[7],
        "energy": max(0.0, state[6]),
        "min_haz_d": min_haz_dist,
        "mid_dwell_s": midpoint_dwell_steps * dt,
    }


def main():
    agents_6a = [MultiCachePlaceCX(), RingPlaceCX()]
    n_seeds = 20

    print("EXPERIMENT 6A: CENTROID PHANTOM-MIDPOINT TRAP (I) vs. DIRECT PLACE-TO-RING PROJECTION (J)\n")

    # 1. Arena 6A-1: Wide Symmetric Fork (3.8, +-2.4) + Centerline Lethal Hazard at (2.05, 0)
    print("=== Arena 6A-1: Wide Symmetric Silent Fork (3.8, +-2.4) + Center Hazard (2.05, 0) ===")
    print(f"  {'Agent':<28} | {'Survive':>8} | {'CacheHit%':>9} | {'Split(+/-)':>10} | {'Mean Dmg':>8} | {'MinHazD':>7} | {'End E':>6} | {'HitTime':>8}")
    print("  " + "-" * 102)
    for ag in agents_6a:
        res = [run_6a_symmetric_silent_fork(ag, "6A1_wide_hazard", s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        hit = 100.0 * sum(1 for r in res if r["reached"]) / n_seeds
        na = sum(1 for r in res if r["reached"] and r["branch"] == "A(+Y)")
        nb = sum(1 for r in res if r["reached"] and r["branch"] == "B(-Y)")
        dmg = sum(r["damage"] for r in res) / n_seeds
        mhd = sum(r["min_haz_d"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        ts = [r["time"] for r in res if r["reached"]]
        t_str = f"{sum(ts)/len(ts):6.2f}s" if ts else "   --  "
        print(f"  {ag.name:<28} | {surv:6.1f}%  | {hit:7.1f}%  | {f'{na}/{nb}':>10} | {dmg:8.3f} | {mhd:7.2f} | {ee:6.3f} | {t_str:>8}")
    print()

    # 2. Arena 6A-2: Narrow Symmetric Silent Fork (4.0, +-1.25), ZERO Hazard (Phantom Midpoint Fixed Point!)
    print("=== Arena 6A-2: Narrow Phantom Midpoint Trap (4.0, +-1.25), Zero Hazard ===")
    print(f"  {'Agent':<28} | {'Survive':>8} | {'CacheHit%':>9} | {'Split(+/-)':>10} | {'MidDwell':>8} | {'End E':>6} | {'HitTime':>8}")
    print("  " + "-" * 92)
    for ag in agents_6a:
        res = [run_6a_symmetric_silent_fork(ag, "6A2_narrow_phantom", s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        hit = 100.0 * sum(1 for r in res if r["reached"]) / n_seeds
        na = sum(1 for r in res if r["reached"] and r["branch"] == "A(+Y)")
        nb = sum(1 for r in res if r["reached"] and r["branch"] == "B(-Y)")
        mdw = sum(r["mid_dwell_s"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        ts = [r["time"] for r in res if r["reached"]]
        t_str = f"{sum(ts)/len(ts):6.2f}s" if ts else "   --  "
        print(f"  {ag.name:<28} | {surv:6.1f}%  | {hit:7.1f}%  | {f'{na}/{nb}':>10} | {mdw:6.2f} s | {ee:6.3f} | {t_str:>8}")
    print()

    # 2b. Arena 6A-3: Sub-Critical Symmetric Fork (5.2, +-1.85) + Center Hazard Cup at (2.45, 0)
    print("=== Arena 6A-3: Sub-Critical Fork (5.2, +-1.85; d_crit=2.57 -> x_pitch=3.43) + Hazard (2.45, 0) ===")
    print(f"  {'Agent':<28} | {'Survive':>8} | {'CacheHit%':>9} | {'Split(+/-)':>10} | {'Mean Dmg':>8} | {'MinHazD':>7} | {'End E':>6} | {'HitTime':>8}")
    print("  " + "-" * 102)
    for ag in agents_6a:
        res = [run_6a_symmetric_silent_fork(ag, "6A3_subcritical_hazard", s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        hit = 100.0 * sum(1 for r in res if r["reached"]) / n_seeds
        na = sum(1 for r in res if r["reached"] and r["branch"] == "A(+Y)")
        nb = sum(1 for r in res if r["reached"] and r["branch"] == "B(-Y)")
        dmg = sum(r["damage"] for r in res) / n_seeds
        mhd = sum(r["min_haz_d"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        ts = [r["time"] for r in res if r["reached"]]
        t_str = f"{sum(ts)/len(ts):6.2f}s" if ts else "   --  "
        print(f"  {ag.name:<28} | {surv:6.1f}%  | {hit:7.1f}%  | {f'{na}/{nb}':>10} | {dmg:8.3f} | {mhd:7.2f} | {ee:6.3f} | {t_str:>8}")
    print()

    # 3. Full Zero-Edit Regression Suite on Same Locked Parameters (5B-1, 5B-A, 5B-B, 5B-C)
    print("=== Regression Suite (Same Locked Parameters Across 5B-1, 5B-A, 5B-B, 5B-C) ===")
    print(f"  {'Benchmark Arena':<36} | {'I: StackedPlaceCX (Centroid)':>28} | {'J: RingPlaceCX (DirectRing)':>28}")
    print("  " + "-" * 98)

    # 5B-1
    r_i_1 = [run_single_trip(agents_6a[0], "trap4b", "4B3_disappearing_cue_detour", s) for s in range(n_seeds)]
    r_j_1 = [run_single_trip(agents_6a[1], "trap4b", "4B3_disappearing_cue_detour", s) for s in range(n_seeds)]
    s_i_1 = f"{100*sum(r['alive'] for r in r_i_1)/n_seeds:5.1f}% surv / {100*sum(r['food_reached'] for r in r_i_1)/n_seeds:5.1f}% goal"
    s_j_1 = f"{100*sum(r['alive'] for r in r_j_1)/n_seeds:5.1f}% surv / {100*sum(r['food_reached'] for r in r_j_1)/n_seeds:5.1f}% goal"
    print(f"  {'5B-1: Disappearing Cue + Ridge':<36} | {s_i_1:>28} | {s_j_1:>28}")

    # 5B-A
    r_i_a = [run_5ba_single_cache_distractor(agents_6a[0], s) for s in range(n_seeds)]
    r_j_a = [run_5ba_single_cache_distractor(agents_6a[1], s) for s in range(n_seeds)]
    s_i_a = f"{100*sum(r['alive'] for r in r_i_a)/n_seeds:5.1f}% surv / {100*sum(r['trip2_returned'] for r in r_i_a)/n_seeds:5.1f}% T2"
    s_j_a = f"{100*sum(r['alive'] for r in r_j_a)/n_seeds:5.1f}% surv / {100*sum(r['trip2_returned'] for r in r_j_a)/n_seeds:5.1f}% T2"
    print(f"  {'5B-A: 1-Cache Distractor (5C Replay)':<36} | {s_i_a:>28} | {s_j_a:>28}")

    # 5B-B
    r_i_b = [run_5bb_depletion_switch(agents_6a[0], s) for s in range(n_seeds)]
    r_j_b = [run_5bb_depletion_switch(agents_6a[1], s) for s in range(n_seeds)]
    s_i_b = f"{100*sum(r['alive'] for r in r_i_b)/n_seeds:5.1f}% surv / {100*sum(r['t2_cache_a'] for r in r_i_b)/n_seeds:5.1f}% SwA"
    s_j_b = f"{100*sum(r['alive'] for r in r_j_b)/n_seeds:5.1f}% surv / {100*sum(r['t2_cache_a'] for r in r_j_b)/n_seeds:5.1f}% SwA"
    print(f"  {'5B-B: 2-Cache Depletion Switch':<36} | {s_i_b:>28} | {s_j_b:>28}")

    # 5B-C
    r_i_c = [run_5bc_novel_shortcut(agents_6a[0], s) for s in range(n_seeds)]
    r_j_c = [run_5bc_novel_shortcut(agents_6a[1], s) for s in range(n_seeds)]
    s_i_c = f"{100*sum(r['true_shortcut'] for r in r_i_c)/n_seeds:5.1f}% SC ({sum(r['min_nest_d'] for r in r_i_c)/n_seeds:4.2f} d_n)"
    s_j_c = f"{100*sum(r['true_shortcut'] for r in r_j_c)/n_seeds:5.1f}% SC ({sum(r['min_nest_d'] for r in r_j_c)/n_seeds:4.2f} d_n)"
    print(f"  {'5B-C: Menzel Cross-Arena Shortcut':<36} | {s_i_c:>28} | {s_j_c:>28}")


if __name__ == "__main__":
    main()
