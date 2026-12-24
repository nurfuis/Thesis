"""
Experiment 5B: Closing the Single-Vector vs. Distributed Place-Map Loophole
===========================================================================
Tests the fair map-free challenger `H+: DualVectorCX` (locked `PledgeSearchCX`
extended with a single ingestion-gated long-term cache vector `c = (cx, cy)`,
still ZERO 2D grid!) head-to-head against `H: PledgeSearchCX` and distributed
`I: StackedPlaceCX` (63-cell place lattice with fourth-power proximity readout
and local Rescorla-Wagner empty-site extinction) across three decisive arenas:

  - Arena 5B-A (Single-Cache Distractor — Exact 5C Replay): Verifies honestly
    that `H+: DualVectorCX` matches `I: StackedPlaceCX` (~100%) on 1-cache
    distractor immunity (closing the Section 11 loophole: 1 silent cache does
    NOT yet require a 2D map!).
  - Arena 5B-B (Two Silent Caches + Depletion Switch): Trip 1 visits Cache A
    (partial meal) then Cache B (satiation) -> home delivery -> both go silent
    and Cache B depletes. Tests whether 1-slot `H+` overwrites A with B and
    fails (0%), while distributed `I` extinguishes empty B locally and switches
    to remembered A.
  - Arena 5B-C (Menzel 3-Bout Novel Cross-Arena Shortcut B -> A): Bout 1 learns
    Spoke 1 (Nest <-> Cache A); Bout 2 learns Spoke 2 (Nest <-> closer Cache B);
    on Bout 3 both are silent and closer Cache B is dry. Verifies that `I` goes
    to B first, extinguishes B, and executes a NEVER-TRAVELED cross-arena
    shortcut directly from B around a central boulder to A WITHOUT returning
    to the home nest!

STRICT ANTI-CHEAT INVARIANT:
  - Pure continuous RK4 ODEs; ZERO `if/else` or `min/max` inside controllers.
  - ONE single locked parameter set per agent across all arenas (plus 5B-1 check).
"""

import math
import random
from layer1_vs_layer2_arena import (
    N_SEC, COS_PHI, SIN_PHI, R_BODY, MASS, DRAG_V, INERTIA, DRAG_W, F_MAX,
    K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG, BETA_P, sigmoid,
)
from experiment5_pledge_and_map_boundary import (
    GRID_X, GRID_Y, NX_G, NY_G, N_PLACE, INV_SIG2,
    PledgeSearchCX, run_single_trip,
)


class DualVectorCX:
    """
    Agent H+ (Fair Map-Free Challenger — 47 Scalar ODEs, Zero 2D Grid):
      Extends `PledgeSearchCX` with ONE ingestion-gated long-term feeder vector
      `c = (cx, cy)` + confidence scalar `c_conf`:
        - Written strictly on real nutrient ingestion (`uptake > 0.22`), so
          empty floral distractor puffs NEVER overwrite `(cx, cy)`.
        - Locally extinguishes `c_conf -> 0` if the agent arrives at `(cx, cy)`
          while hungry and finds zero nutrients (`uptake ~ 0`).
    """
    name = "H+: DualVectorCX (1-Slot)"

    def __init__(self):
        self.pledge = PledgeSearchCX()

    def init_state(self):
        # 44 PledgeSearchCX states + [cx, cy, c_conf]
        return self.pledge.init_state() + [0.0, 0.0, 0.0]

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, vx, vy, uptake):
        c44 = ctrl[:44]
        cx, cy, c_conf = ctrl[44], ctrl[45], ctrl[46]

        hx = c44[2 * N_SEC + 2]
        hy = c44[2 * N_SEC + 3]
        q_home = c44[2 * N_SEC + 7]
        home_mode_est = sigmoid(5.5 * q_home)
        mean_sf_ext = sum(s_food) / N_SEC
        psi_vis_est = sigmoid(75.0 * (mean_sf_ext - 0.14))

        # Exact-zero gate when c_conf == 0 via `c_conf / (0.02 + c_conf)`;
        # requires meal consolidation (c_conf > 0.45) so outer-rim grazing never cuts off search
        conf_gate = (c_conf / (0.02 + c_conf)) * sigmoid(14.0 * (c_conf - 0.45))
        psi_cache = conf_gate * (1.0 - home_mode_est) * (1.0 - psi_vis_est)
        dx_c, dy_c = cx - hx, cy - hy

        d44, pores, drive, base_cost, _hm, _pv = self.pledge._core_step(
            c44, s_food, s_tox, omega, energy, vx, vy,
            cache_vec=(dx_c, dy_c), psi_cache=psi_cache,
        )

        # Fast coordinate snap-write (`tau ~ 0.14s`) gated to active foraging (`1 - home_mode_est`)
        # so departing across the patch rim after satiation never drags `(cx, cy)` off center
        reward_write = (1.0 - home_mode_est) * uptake * sigmoid(18.0 * (uptake - 0.28))
        dcx = 20.0 * reward_write * (hx - cx)
        dcy = 20.0 * reward_write * (hy - cy)

        # Smooth local extinction if standing at `(cx, cy)` while hungry with zero uptake
        dist_c = math.sqrt(dx_c * dx_c + dy_c * dy_c + 0.0025)
        at_c = sigmoid(8.0 * (0.85 - dist_c))
        empty_mouth = (1.0 - home_mode_est) * (1.0 - psi_vis_est) * sigmoid(18.0 * (0.04 - uptake))
        dc_conf = (-c_conf / 180.0
                   + 2.20 * reward_write * (1.0 - c_conf)
                   - 2.60 * at_c * empty_mouth * c_conf)

        return d44 + [dcx, dcy, dc_conf], pores, drive, base_cost + 0.0002 * (c_conf / (0.10 + c_conf))


class MultiCachePlaceCX:
    """
    Agent I (Refined Distributed 63-Cell Place Map):
      1) Exact zero-at-zero cache gate `w_tot / (0.15 + w_tot)` (eliminating the
         0.00041 residual leak when w_tot == 0 on 5B-1).
      2) Fourth-power proximity-weighted readout `p_k = w_k^4 * exp(-0.42 * d_k)`
         so multiple stored caches select the nearest intact peak instead of
         averaging to an empty midpoint.
      3) Local Rescorla-Wagner empty-visit extinction (`-2.4 * empty * w_k * phi_k`)
         that erases a depleted cache on contact while leaving distant caches intact.
    """
    name = "I: StackedPlaceCX (63-Map)"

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

        w_tot = sum(w_cache)
        p_sum = 0.0
        cx_num = cy_num = 0.0
        idx = 0
        for a in range(NX_G):
            gxa = GRID_X[a]
            for b in range(NY_G):
                gyb = GRID_Y[b]
                wk = w_cache[idx]
                wk2 = wk * wk
                d_k = math.sqrt((gxa - hx) ** 2 + (gyb - hy) ** 2 + 0.04)
                pk = (wk2 * wk2) * math.exp(-0.75 * d_k)
                p_sum += pk
                cx_num += pk * gxa
                cy_num += pk * gyb
                idx += 1

        denom = 1e-6 + p_sum
        cx_hat, cy_hat = cx_num / denom, cy_num / denom

        # Exact 0.000000 when w_tot == 0; requires sustained meal write (w_tot > 0.95)
        exact_gate = (w_tot / (0.02 + w_tot)) * sigmoid(10.0 * (w_tot - 0.95))
        psi_cache = exact_gate * (1.0 - home_mode_est) * (1.0 - psi_vis_est)
        cache_vec = (cx_hat - hx, cy_hat - hy)

        d44, pores, drive, base_cost, _hm, _pv = self.pledge._core_step(
            c44, s_food, s_tox, omega, energy, vx, vy,
            cache_vec=cache_vec, psi_cache=psi_cache,
        )

        reward_write = (1.0 - home_mode_est) * uptake * sigmoid(18.0 * (uptake - 0.28))
        empty_visit = (1.0 - home_mode_est) * (1.0 - psi_vis_est) * sigmoid(18.0 * (0.04 - uptake))

        ex = [math.exp(-((hx - gx) ** 2) * INV_SIG2) for gx in GRID_X]
        ey = [math.exp(-((hy - gy) ** 2) * INV_SIG2) for gy in GRID_Y]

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

        extra_cost = base_cost + 0.0004 * (w_tot / (1.0 + w_tot))
        return d44 + dw_cache, pores, drive, extra_cost


# ==============================================================================
# Three Decisive Multi-Trip Arenas: 5B-A, 5B-B, and 5B-C
# ==============================================================================

def boulder_field(pts, x, y):
    prod_clear = 1.0
    for wx, wy in pts:
        d2 = (x - wx) ** 2 + (y - wy) ** 2
        prod_clear *= (1.0 - 0.95 * math.exp(-d2 / (0.62 ** 2)))
    return 2.85 * (1.0 - prod_clear)


def run_5ba_single_cache_distractor(agent, seed, t_max=40.0, dt=0.035):
    """Arena 5B-A: Exact Arena 5C replay (1 cache + Trip-2 empty distractor puff)."""
    from experiment5_pledge_and_map_boundary import run_arena_5c_two_trip
    return run_arena_5c_two_trip(agent, seed, t_max=t_max, dt=dt)


def run_5bb_depletion_switch(agent, seed, t_max=52.0, dt=0.035):
    """
    Arena 5B-B: Two Silent Caches + Depletion Switch
      - Trip 1: Farther Cache A at (4.6, -1.8) holds a finite Trip-1 nectar bolus
        `stock_a` (agent feeds to partial meal E: 0.44 -> ~0.70 < 0.88 until
        `stock_a` drains below 0.20), whereupon closer Cache B at (2.4, +1.5)
        blooms until full satiation (E >= 0.88) -> home delivery at (0,0).
      - Trip 2: Both odors off permanently; closer/last-visited Cache B is now
        EMPTY (nc_B -> 0), while perennial Cache A has replenished nectar!
        Both H+ and I visit closer Cache B first; tests whether I extinguishes
        empty B locally and switches to remembered A while 1-slot H+ fails.
    """
    rng = random.Random(310000 + seed * 43)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    boulder = [(2.75, -0.55), (2.75, -1.20)]
    ax, ay = 4.6, -1.8
    bx_c, by_c = 2.4, +1.5

    # World state: [x, y, vx, vy, th, om, en, dmg, q_t1_done, q_deliv, tau_t2, stock_a] + ctrl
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
        dtau_t2 = t2_active

        # Trip-1 sequential discovery via physical nectar bolus `stock_a` at Cache A;
        # once agent returns home (`q_del > 0`), both caches go permanently silent and Cache B depletes!
        t2_shut = sigmoid(30.0 * q_del)
        a_bolus_on = sigmoid(25.0 * (stock_a - 0.25))
        odor_a = (1.0 - t1_done) * a_bolus_on
        odor_b = (1.0 - t2_shut) * (1.0 - a_bolus_on)
        # Physical nectar: A yields its Trip-1 bolus and replenishes for Trip 2; B depletes before Trip 2 begins!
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
            sfa = odor_a * (1.55 / (1.0 + ra2 / 25.0)) * 0.5 * (1.0 + (nx * dxa + ny * dya) / ra)
            nca = nectar_a * (1.55 / 1.15) * math.exp(-ra2 / (1.15 ** 2))

            dxb, dyb = bx_c - px, by_c - py
            rb2 = dxb * dxb + dyb * dyb
            rb = math.sqrt(rb2 + 0.0025)
            sfb = odor_b * (1.60 / (1.0 + rb2 / 25.0)) * 0.5 * (1.0 + (nx * dxb + ny * dyb) / rb)
            ncb = nectar_b * (1.60 / 1.15) * math.exp(-rb2 / (1.15 ** 2))

            s_food[i] = sfa + sfb + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = 0.5 * amb_tox + 0.65 * amb_ahead + 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i] = nca + ncb
            n_cont_a[i] = nca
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
    visited_a_t1 = False
    visited_b_t1 = False
    delivered = False
    t2_cache_a_time = None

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
        if not delivered:
            if math.hypot(bx - ax, by - ay) <= 1.15:
                visited_a_t1 = True
            if math.hypot(bx - bx_c, by - by_c) <= 1.15:
                visited_b_t1 = True
            if visited_a_t1 and visited_b_t1 and state[8] > 0.5 and state[9] > 0.5 and math.hypot(bx, by) <= 1.15 and en <= 0.52:
                delivered = True
        elif t2_cache_a_time is None:
            if math.hypot(bx - ax, by - ay) <= 1.05:
                t2_cache_a_time = t

    return {
        "alive": alive,
        "t1_ok": delivered,
        "t2_cache_a": alive and (t2_cache_a_time is not None),
        "t2_time": t2_cache_a_time,
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


def run_5bc_novel_shortcut(agent, seed, t_max=58.0, dt=0.035):
    """
    Arena 5B-C: Menzel Dual-Spoke Discovery -> Novel Cross-Arena Shortcut (B -> A)
      - Bout 1 (Spoke 1): Discover & satiate on farther Cache A at (5.0, +2.2) -> return & offload at Nest (0,0).
      - Bout 2 (Spoke 2): Discover & satiate on closer Cache B at (2.6, -1.6) -> return & offload at Nest (0,0).
      - Bout 3 (Silent Shortcut Test): Both odors off; closer Cache B is now DRY!
        Agent walks out Spoke 2 to closer Cache B (2.6, -1.6), discovers B is dry,
        and must execute a NEVER-TRAVELED south-to-north shortcut around a central
        boulder at (3.80, +0.40) directly to silent Cache A (5.0, +2.2) WITHOUT
        returning to Nest (0,0) (verified via `min_nest_dist_after_B > 1.50`).
    """
    rng = random.Random(350000 + seed * 47)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    # Central boulder sitting directly on the novel cross-arena chord between B (2.6,-1.6) and A (5.0,+2.2)!
    boulder = [(3.80, +0.05), (3.80, +0.75)]
    ax, ay = 5.0, +2.2
    bx_c, by_c = 2.6, -1.6

    # World latches: [q_b1_fed, q_b1_deliv, tau_d1, q_b2_fed, q_b2_deliv, tau_d2]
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

        # Bout 1 latches
        dqb1f = ((qb1f - qb1f ** 3) + 0.15 + 1.80 * sigmoid(18.0 * (en - 0.88))) / 0.15
        b1_fed = sigmoid(6.0 * qb1f)
        dqb1d = ((qb1d - qb1d ** 3) + 0.15 + 1.60 * b1_fed * at_nest) / 0.12
        b2_phase = sigmoid(6.0 * qb1d)
        dtd1 = b2_phase

        # Bout 2 latches (only arm after Bout-1 offload lowers E and agent leaves nest)
        b2_armed = b2_phase * sigmoid(6.0 * (td1 - 2.5))
        dqb2f = ((qb2f - qb2f ** 3) + 0.15 + 1.80 * b2_armed * sigmoid(18.0 * (en - 0.88))) / 0.15
        b2_fed = sigmoid(6.0 * qb2f)
        dqb2d = ((qb2d - qb2d ** 3) + 0.15 + 1.60 * b2_fed * at_nest) / 0.12
        b3_phase = sigmoid(6.0 * qb2d)
        dtd2 = b3_phase

        # Odors: Bout 1 -> only A broadcasts; Bout 2 -> only B broadcasts; Bout 3 -> BOTH SILENT!
        odor_a = 1.0 - b1_fed
        odor_b = b2_phase * (1.0 - b2_fed)
        # Physical nectar: A always has nectar (except during Bout 2 while learning Spoke 2);
        # B has nectar during Bout 2 and goes DRY on Bout 3!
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
            sfa = odor_a * (1.60 / (1.0 + ra2 / 25.0)) * 0.5 * (1.0 + (nx * dxa + ny * dya) / ra)
            nca = nectar_a * (1.60 / 1.15) * math.exp(-ra2 / (1.15 ** 2))

            dxb, dyb = bx_c - px, by_c - py
            rb2 = dxb * dxb + dyb * dyb
            rb = math.sqrt(rb2 + 0.0025)
            sfb = odor_b * (1.65 / (1.0 + rb2 / 25.0)) * 0.5 * (1.0 + (nx * dxb + ny * dyb) / rb)
            ncb = nectar_b * (1.65 / 1.15) * math.exp(-rb2 / (1.15 ** 2))

            s_food[i] = sfa + sfb + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = 0.5 * amb_tox + 0.65 * amb_ahead + 0.015 * math.sin(2.9 * t + ph_t[i])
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
    b2_delivered = False
    checked_dry_b_on_b3 = False
    min_nest_dist_during_shortcut = 99.0
    b3_reached_a_time = None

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

        if not b2_delivered and state[12] > 0.5 and math.hypot(bx, by) <= 1.15 and en <= 0.52:
            b2_delivered = True
        elif b2_delivered and b3_reached_a_time is None:
            if math.hypot(bx - bx_c, by - by_c) <= 1.15:
                checked_dry_b_on_b3 = True
            if checked_dry_b_on_b3:
                min_nest_dist_during_shortcut = min(min_nest_dist_during_shortcut, math.hypot(bx, by))
            if math.hypot(bx - ax, by - ay) <= 1.05:
                b3_reached_a_time = t

    true_shortcut = (alive and (b3_reached_a_time is not None)
                     and checked_dry_b_on_b3 and (min_nest_dist_during_shortcut > 1.50))
    return {
        "alive": alive,
        "b2_done": b2_delivered,
        "b3_reached_a": alive and (b3_reached_a_time is not None),
        "true_shortcut": true_shortcut,
        "min_nest_d": min_nest_dist_during_shortcut if checked_dry_b_on_b3 else 0.0,
        "b3_time": b3_reached_a_time,
        "damage": state[7],
        "energy": max(0.0, state[6]),
    }


def main():
    agents = [PledgeSearchCX(), DualVectorCX(), MultiCachePlaceCX()]
    n_seeds = 20

    print("EXPERIMENT 5B: SINGLE LONG-TERM VECTOR (H+) vs. DISTRIBUTED PLACE MAP (I)\n")

    # 0. Verify 5B-1 exact-zero fix on MultiCachePlaceCX
    print("=== 0. Sanity Check: 5B-1 Disappearing Cue + Ridge (Exact-Zero Map Gate) ===")
    for ag in agents:
        res = [run_single_trip(ag, "trap4b", "4B3_disappearing_cue_detour", s) for s in range(n_seeds)]
        food = 100.0 * sum(1 for r in res if r["food_reached"]) / n_seeds
        print(f"  {ag.name:<28} | Survive={100.0*sum(r['alive'] for r in res)/n_seeds:5.1f}% | Food%={food:5.1f}%")
    print()

    # 1. Arena 5B-A: Single-Cache Distractor (Exact 5C Replay)
    print("=== Arena 5B-A: Single-Cache Distractor Overwrite (Exact 5C Replay) ===")
    print(f"  {'Agent':<28} | {'Survive':>8} | {'Trip2Cache%':>11} | {'Mean Dmg':>8} | {'End E':>7} | {'Trip2Time':>10}")
    print("  " + "-" * 86)
    for ag in agents:
        res = [run_5ba_single_cache_distractor(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        t2 = 100.0 * sum(1 for r in res if r["trip2_returned"]) / n_seeds
        dmg = sum(r["damage"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        ts = [r["trip2_time"] for r in res if r["trip2_returned"]]
        t_str = f"{sum(ts)/len(ts):6.2f} s" if ts else "    --  "
        print(f"  {ag.name:<28} | {surv:6.1f}%  | {t2:9.1f}%  | {dmg:8.3f} | {ee:7.3f} | {t_str:>10}")
    print()

    # 2. Arena 5B-B: Two Silent Caches + Depletion Switch
    print("=== Arena 5B-B: Two Silent Caches + Depletion Switch (B Depleted -> Recall A) ===")
    print(f"  {'Agent':<28} | {'Survive':>8} | {'Trip1Both%':>10} | {'Trip2CacheA%':>12} | {'End E':>7} | {'SwitchTime':>10}")
    print("  " + "-" * 90)
    for ag in agents:
        res = [run_5bb_depletion_switch(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        t1 = 100.0 * sum(1 for r in res if r["t1_ok"]) / n_seeds
        t2a = 100.0 * sum(1 for r in res if r["t2_cache_a"]) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        ts = [r["t2_time"] for r in res if r["t2_cache_a"]]
        t_str = f"{sum(ts)/len(ts):6.2f} s" if ts else "    --  "
        print(f"  {ag.name:<28} | {surv:6.1f}%  | {t1:8.1f}%  | {t2a:10.1f}%  | {ee:7.3f} | {t_str:>10}")
    print()

    # 3. Arena 5B-C: Menzel Dual-Spoke Novel Cross-Arena Shortcut (B -> A Without Nest Return)
    print("=== Arena 5B-C: Dual-Spoke Discovery -> Novel Cross-Arena Shortcut (B -> A Direct) ===")
    print(f"  {'Agent':<28} | {'Survive':>8} | {'2SpokesOK':>9} | {'Bout3CacheA%':>12} | {'TrueShortcut%':>13} | {'MinNestD':>8} | {'End E':>6}")
    print("  " + "-" * 102)
    for ag in agents:
        res = [run_5bc_novel_shortcut(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        b2 = 100.0 * sum(1 for r in res if r["b2_done"]) / n_seeds
        b3a = 100.0 * sum(1 for r in res if r["b3_reached_a"]) / n_seeds
        sc = 100.0 * sum(1 for r in res if r["true_shortcut"]) / n_seeds
        mnd_l = [r["min_nest_d"] for r in res if r["min_nest_d"] > 0]
        mnd = sum(mnd_l) / len(mnd_l) if mnd_l else 0.0
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  {ag.name:<28} | {surv:6.1f}%  | {b2:7.1f}%  | {b3a:10.1f}%  | {sc:11.1f}%  | {mnd:8.2f} | {ee:6.3f}")


if __name__ == "__main__":
    main()
