"""
Experiment 6B: Odometric Drift, Dark-Box Displacement & Continuous Landmark
Loop Closure (`experiment6b_odometric_drift_and_loop_closure.py`)
===========================================================================
Tests the transition from an odometer-indexed place lattice (locked
`J: RingPlaceCX`) to a world-anchored cognitive map (`K: LandmarkMapCX`) under
realistic continuous gyro/translational odometric drift, Menzel-style dark-box
teleportation + rotation, and O'Keefe/Muller cue-constellation rotation:

  - `J: RingPlaceCX` (Locked Baseline): Imported unmodified from
    `experiment6a_place_to_ring_readout.py`, receiving body-frame drifted
    odometry `omega_odom = omega + b_w + eta_w`, `v_odom = R(th_h) * (v_body + eta_v)`.
  - `K: LandmarkMapCX` (Online Associative Landmark Loop Closure, +12 ODEs):
    Senses 4 passive, non-nutritive peripheral landmarks strictly through 4
    16-sector perimeter sensory channels (inverse-square + cosine incidence +
    sensor noise; ZERO GPS `(x, y)` or oracle heading `theta`!). Learns internal
    landmark coordinates `(Lx_m, Ly_m, a_m)` online during initial exploration
    and applies position-independent pairwise inter-landmark `SO(2)` phase
    resetting on `th_h` plus `R^2` vector anchoring on `h = (hx, hy)`.

STRICT ANTI-CHEAT INVARIANT:
  - Zero edits to `RingPlaceCX` or any prior experiment file.
  - Pure continuous RK4 ODEs; ZERO `if/else`, `min/max`, or oracle coordinates
    inside `LandmarkMapCX` (or any controller).
  - ONE single locked parameter set per agent across all arenas (6B-1 .. 6B-4).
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
    GRID_X, GRID_Y, NX_G, NY_G, N_PLACE, INV_SIG2,
)
from experiment5b_vector_vs_place_map import (
    boulder_field,
    run_5ba_single_cache_distractor,
)
from experiment6a_place_to_ring_readout import (
    RingPlaceCX,
    run_6a_symmetric_silent_fork,
)

N_LM = 4
A_LM = 2.20
R0_LM = 7.0
# Asymmetric 4-landmark constellation outside the foraging arena (uniquely oriented under rotation)
DEFAULT_LANDMARKS = [
    (-3.6, +5.4),
    (+7.4, +4.6),
    (+6.8, -4.9),
    (-4.2, -4.7),
]


ZERO_LMS = tuple(tuple(0.0 for _ in range(N_SEC)) for _ in range(N_LM))


class LockedRingPlaceAdapter:
    """Zero-edit adapter passing drifted odometry to locked `J: RingPlaceCX`."""
    name = "J: RingPlaceCX (OdomOnly)"

    def __init__(self):
        self.core = RingPlaceCX()

    def init_state(self):
        return self.core.init_state()

    def deriv_and_act(self, ctrl, s_food, s_tox, omega_odom, energy, vx_odom, vy_odom, uptake, _s_lms=None):
        return self.core.deriv_and_act(ctrl, s_food, s_tox, omega_odom, energy, vx_odom, vy_odom, uptake)


class LandmarkMapCX:
    """
    Agent K (`LandmarkMapCX` — Continuous Online Landmark Loop Closure, 119 ODEs):
      Extends `RingPlaceCX` (107 ODEs) with 12 continuous associative landmark states
      `[L0_x, L0_y, a0, ..., L3_x, L3_y, a3]`, all initialized to `0.0`:
        1) Egocentric 16-sector decoding: extracts body-frame bearing & inverse-square
           range `d_body_m` from each 16-sector landmark channel `s_lms[m]`, rotated
           strictly by the agent's INTERNAL heading `th_h` -> `d_obs_m = R(th_h) d_body_m`.
        2) Online novelty-annealed imprinting: `da_m = 2.0 * psi_m * (1 - a_m)`,
           `dL_m = 12.0 * psi_m * (1 - a_m) * ((h + d_obs_m) - L_m)` learns the
           surrounding landmark constellation online in the agent's own reference frame.
        3) Position-independent `SO(2)` compass loop closure: pairwise inter-landmark
           vectors `(d_obs_p - d_obs_q) x (L_p - L_q)` cancel `h` identically to yield
           `-||dL_pq||^2 sin(th_h - th_constellation)`, re-locking `th_h` from arbitrary
           drift or dark-box rotations while `R^2` anchoring pulls `h -> L_m - d_obs_m`.
        4) Exact zero-at-zero landmark gate: when `s_lms` is zero/absent (Arena 6B-4),
           `psi_m == 0.000000`, degrading gracefully to `J: RingPlaceCX`.
    """
    name = "K: LandmarkMapCX (+LoopClose)"

    def init_state(self):
        return ([-1.0] * N_SEC + [0.02] * N_SEC
                + [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0]
                + [0.0, 0.0, 0.0, 0.0]
                + [0.0] * N_PLACE
                + [0.0] * (3 * N_LM))

    def deriv_and_act(self, ctrl, s_food, s_tox, omega_odom, energy, vx_odom, vy_odom, uptake, s_channels=ZERO_LMS):
        m = ctrl[0:N_SEC]
        r = ctrl[N_SEC:2 * N_SEC]
        f_env = ctrl[2 * N_SEC]
        c_chir = ctrl[2 * N_SEC + 1]
        hx, hy, th_h, gx, gy, q_home = ctrl[2 * N_SEC + 2: 2 * N_SEC + 8]
        uvx, uvy, phi_wind, tau_srch = ctrl[2 * N_SEC + 8: 2 * N_SEC + 12]
        w_cache = ctrl[44:44 + N_PLACE]
        lm_state = ctrl[44 + N_PLACE:]

        ct_h, st_h = math.cos(th_h), math.sin(th_h)

        # --- A. Egocentric 16-sector landmark decoding & continuous loop closure ---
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
            # Exact zero-at-zero when ms_k == 0, immune to 0.012 zero-mean sensor ripple
            ms_gate = sigmoid(75.0 * (ms_k - 0.085))
            psi_lm[k] = ((ms_k * ms_k) / (0.004 + ms_k * ms_k)) * ms_gate

            uf_fwd = sum(ch[i] * COS_PHI[i] for i in range(N_SEC))
            uf_lat = sum(ch[i] * SIN_PHI[i] for i in range(N_SEC))
            unorm = math.sqrt(uf_fwd * uf_fwd + uf_lat * uf_lat + 1e-6)

            # Inverse-square range estimate (+0.22 compensates first-order R_BODY=0.45 front-pore offset)
            r_lm = R0_LM * smooth_pos_sqrt((0.5 * A_LM) / (1e-4 + ms_k) - 1.0) + 0.22
            dfwd = r_lm * (uf_fwd / unorm)
            dlat = r_lm * (uf_lat / unorm)

            # Transform body-frame observation into INTERNAL map frame using `th_h` ONLY!
            dx_obs[k] = dfwd * ct_h - dlat * st_h
            dy_obs[k] = dfwd * st_h + dlat * ct_h

        # Pairwise inter-landmark SO(2) cross-product (100% independent of `hx, hy`!)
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

        # R^2 position loop-closure correction toward learned landmark triangulation
        w_anc = [psi_lm[k] * a_mem[k] for k in range(N_LM)]
        w_anc_sum = 0.20 + sum(w_anc)
        hx_corr = 6.00 * sum(w_anc[k] * ((lx_mem[k] - dx_obs[k]) - hx) for k in range(N_LM)) / w_anc_sum
        hy_corr = 6.00 * sum(w_anc[k] * ((ly_mem[k] - dy_obs[k]) - hy) for k in range(N_LM)) / w_anc_sum

        # Online novelty-gated associative landmark imprinting
        dlm_state = []
        for k in range(N_LM):
            nov_k = 1.0 - a_mem[k]
            dlx = 12.0 * psi_lm[k] * nov_k * ((hx + dx_obs[k]) - lx_mem[k])
            dly = 12.0 * psi_lm[k] * nov_k * ((hy + dy_obs[k]) - ly_mem[k])
            da = 2.00 * psi_lm[k] * nov_k
            dlm_state.extend([dlx, dly, da])

        # --- B. Identical RingPlaceCX core stack driven by loop-closed internal frame ---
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
                    kap = u8 * u8
                    ang_raw[i] += pk * kap
                    ang_rad[i] += pr_k * kap
                idx += 1

        z4 = 1e-16 + sum((a_i * a_i) ** 2 for a_i in ang_raw)
        inv_z = 1.0 / math.sqrt(math.sqrt(z4))
        s_place = [0.92 * ang_rad[i] * inv_z for i in range(N_SEC)]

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
        omega_ring = dth_h
        for i in range(N_SEC):
            rec = sum(W_RING[i][j] * r[j] for j in range(N_SEC))
            tan_ring = 0.95 * f_gate * chi * (s_tox[(i - 4) % N_SEC] - s_tox[(i + 4) % N_SEC])
            val_in = w_goal * s_goal[i] - w_tox_ring * (1.0 - 0.45 * f_gate) * s_tox[i] + tan_ring
            advect = (omega_ring / (2.0 * D_PHI)) * (r[(i + 1) % N_SEC] - r[(i - 1) % N_SEC])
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

        lm_active_frac = sum(a_mem) / N_LM
        base_cost = 0.0006 * f_gate * (chi * chi) + 0.0005
        extra_cost = base_cost + 0.0004 * (w_tot / (1.0 + w_tot)) + 0.0002 * lm_active_frac
        d44 = dm + dr + [df_env, dc_chir, dhx, dhy, dth_h, dgx, dgy, dq_home,
                         duvx, duvy, dphi_wind, dtau_srch]
        return d44 + dw_cache + dlm_state, pores, drive, extra_cost


# ==============================================================================
# Shared 16-Sector Landmark Sensing & Body-Frame Drifted Odometry Helpers
# ==============================================================================

def sense_landmarks_16sec(bx, by, ct, st_sin, landmarks, t, ph_lm, vis_scale=1.0):
    """
    Computes 4 passive 16-sector perimeter sensory arrays strictly from local
    sector positions `(px, py)` and outward normals `(nx, ny)` (inverse-square
    falloff + cosine incidence + band-limited sensor noise; ZERO GPS leak!).
    """
    s_lms = []
    inv_r02 = 1.0 / (R0_LM * R0_LM)
    for k, (lmx, lmy) in enumerate(landmarks):
        ch = [0.0] * N_SEC
        ph_k = ph_lm[k]
        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny
            dx, dy = lmx - px, lmy - py
            r2 = dx * dx + dy * dy
            r = math.sqrt(r2 + 0.0025)
            inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
            sig = vis_scale * (A_LM / (1.0 + r2 * inv_r02)) * inc
            ch[i] = sig + 0.012 * math.sin(2.7 * t + ph_k[i])
        s_lms.append(ch)
    return s_lms


def make_odometry_drift_profile(rng):
    """
    Samples realistic continuous proprioceptive/vestibular drift parameters for an episode:
      - Constant gyro bias `b_w` (~ +-0.038 rad/s -> ~78 deg over 36s!)
      - Smooth low-frequency gyro wander + body-frame forward/lateral wheel-slip biases
    """
    sign_w = 1.0 if rng.random() < 0.5 else -1.0
    b_w = sign_w * rng.uniform(0.034, 0.046)
    ph_w1 = rng.uniform(0.0, 2.0 * math.pi)
    ph_w2 = rng.uniform(0.0, 2.0 * math.pi)
    slip_fwd = rng.uniform(-0.08, +0.08)
    slip_lat = (1.0 if rng.random() < 0.5 else -1.0) * rng.uniform(0.04, 0.07)
    ph_vf = rng.uniform(0.0, 2.0 * math.pi)
    ph_vl = rng.uniform(0.0, 2.0 * math.pi)
    return (b_w, ph_w1, ph_w2, slip_fwd, slip_lat, ph_vf, ph_vl)


def drifted_body_odometry(vx, vy, om, th_true, th_h_internal, t, drift_prof, drift_scale=1.0):
    """
    Transforms true physical velocity `(vx, vy)` into body-frame proprioception
    `(v_fwd, v_lat)`, adds realistic continuous slip & gyro drift (ramped smoothly
    after t ~ 1.5s as cumulative fatigue/walk-error builds), and rotates back using
    ONLY the agent's INTERNAL heading `th_h_internal` (never `th_true`!).
    """
    ct, st = math.cos(th_true), math.sin(th_true)
    v_fwd_true = vx * ct + vy * st
    v_lat_true = -vx * st + vy * ct
    speed = math.sqrt(vx * vx + vy * vy + 1e-6)

    b_w, ph_w1, ph_w2, slip_fwd, slip_lat, ph_vf, ph_vl = drift_prof
    # Drift accumulates continuously during active locomotion
    d_act = drift_scale * sigmoid(4.0 * (t - 1.5))
    om_odom = om + d_act * (b_w + 0.018 * math.sin(0.55 * t + ph_w1) + 0.012 * math.cos(1.15 * t + ph_w2))
    v_fwd_odom = v_fwd_true * (1.0 + d_act * slip_fwd) + d_act * 0.035 * speed * math.sin(0.75 * t + ph_vf)
    v_lat_odom = v_lat_true + d_act * (slip_lat * speed + 0.030 * math.cos(0.90 * t + ph_vl))

    ct_h, st_h = math.cos(th_h_internal), math.sin(th_h_internal)
    vx_odom = v_fwd_odom * ct_h - v_lat_odom * st_h
    vy_odom = v_fwd_odom * st_h + v_lat_odom * ct_h
    return vx_odom, vy_odom, om_odom


# ==============================================================================
# Arena 6B-1: Multi-Bout Depletion Switch Under Continuous Odometric Drift (5B-B + Drift)
# ==============================================================================

def run_6b1_drifted_depletion_switch(agent, seed, t_max=54.0, dt=0.035):
    rng = random.Random(621000 + seed * 43)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_lm = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)] for _ in range(N_LM)]
    drift_prof = make_odometry_drift_profile(rng)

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

        s_lms = sense_landmarks_16sec(bx, by, ct, st_sin, DEFAULT_LANDMARKS, t, ph_lm)
        pores_now = [sigmoid(-BETA_P * ctrl[i]) for i in range(N_SEC)]
        uptake_now = sum(pores_now[i] * n_cont[i] for i in range(N_SEC)) / N_SEC

        th_h_int = ctrl[2 * N_SEC + 4]
        vx_odom, vy_odom, om_odom = drifted_body_odometry(
            vx, vy, om, th, th_h_int, t, drift_prof, drift_scale=1.0
        )

        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om_odom, en, vx_odom, vy_odom, uptake_now, s_lms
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
        elif t2_cache_a_time is None:
            if math.hypot(bx - ax, by - ay) <= 1.05:
                t2_cache_a_time = t

    final_err = math.hypot(state[0] - state[12 + 2 * N_SEC + 2], state[1] - state[12 + 2 * N_SEC + 3])
    return {
        "alive": alive,
        "t1_ok": delivered,
        "t2_cache_a": alive and (t2_cache_a_time is not None),
        "t2_time": t2_cache_a_time,
        "end_odom_err": final_err,
        "max_odom_err": max_pos_err,
        "energy": max(0.0, state[6]),
    }


# ==============================================================================
# Arena 6B-2: Menzel Dark-Box Kidnapping / Displacement + Rotation (5B-C + Teleport)
# ==============================================================================

def run_6b2_dark_box_kidnapping(agent, seed, t_max=60.0, dt=0.035):
    """
    Agent learns Spoke 1 (Nest <-> Cache A at (5.0, +2.2)) and Spoke 2 (Nest <->
    Cache B at (2.6, -1.6)) normally. Right as Bout-2 offload completes at the
    Nest, the agent is captured in a dark box and silently displaced in physical
    world space to `(-0.2, -2.7)` (~2.7 units south) AND rotated by `+-80 deg`
    without touching its internal controller state `(hx, hy, th_h, r, w_cache)`!
    """
    rng = random.Random(622000 + seed * 47)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_lm = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)] for _ in range(N_LM)]
    kidnap_dth = (1.0 if (seed % 2 == 0) else -1.0) * math.radians(80.0)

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
        dqb2f = ((qb2f - qb2f ** 3) + 0.15 + 1.80 * b2_armed * sigmoid(18.0 * (en - 0.88))) / 0.15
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

        s_lms = sense_landmarks_16sec(bx, by, ct, st_sin, DEFAULT_LANDMARKS, t, ph_lm)
        pores_now = [sigmoid(-BETA_P * ctrl[i]) for i in range(N_SEC)]
        uptake_now = sum(pores_now[i] * n_cont[i] for i in range(N_SEC)) / N_SEC

        th_h_int = ctrl[2 * N_SEC + 4]
        vx_odom, vy_odom, om_odom = drifted_body_odometry(
            vx, vy, om, th, th_h_int, t, (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0), drift_scale=0.0
        )

        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om_odom, en, vx_odom, vy_odom, uptake_now, s_lms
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

        # Dark-box displacement right as Bout-2 nest delivery completes!
        if not kidnapped and state[12] > 0.5 and math.hypot(bx, by) <= 1.15 and en <= 0.48:
            kidnapped = True
            # Displace physical body ~3.05 units SSE to (+1.10, -2.85) & rotate physical heading +-80 deg;
            # leave `state[14:]` (all internal controller states!) 100% untouched!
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
        "min_nest_d": min_nest_dist_after_kidnap if kidnapped else 0.0,
        "end_odom_err": end_err,
        "energy": max(0.0, state[6]),
    }


# ==============================================================================
# Arena 6B-3: Cue-Card / Landmark Constellation Rotation (+55 deg) Proof
# ==============================================================================

def run_6b3_landmark_rotation_conflict(agent, seed, rot_deg=55.0, t_max=34.0, dt=0.035):
    """
    O'Keefe & Speakman (1987) / Fisher et al. (2019) Cue-Rotation Test:
      - Trip 1: Cache sits due East at `C_orig = (3.30, 0.00)` (`0 deg`) surrounded
        by the 4 passive landmarks. Agent satiates (`E >= 0.88`) and returns to
        Nest `(0, 0)` to offload.
      - Trip 2 (Silent Probe Trial): Odor AND physical nectar turn off so neither
        agent receives reward feedback during the probe; the 4 passive landmarks
        rotate by `+55 deg` CCW around `(0, 0)`, moving the landmark-predicted
        virtual site to `C_rot = (3.30 cos 55, 3.30 sin 55) = (+1.893, +2.703)`!
      - Measures whether the agent visits `C_orig` (`0 deg`) vs. `C_rot` (`+55 deg`)
        and its Trip-2 outbound bearing at `r = 2.6`!
    """
    rng = random.Random(623000 + seed * 53)
    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_lm = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)] for _ in range(N_LM)]

    rot_rad = math.radians(rot_deg)
    cr, sr = math.cos(rot_rad), math.sin(rot_rad)
    rotated_landmarks = [(cr * lx - sr * ly, sr * lx + cr * ly) for lx, ly in DEFAULT_LANDMARKS]

    cx_orig, cy_orig = 3.30, 0.00
    cx_rot = cr * cx_orig - sr * cy_orig
    cy_rot = sr * cx_orig + cr * cy_orig

    state = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.56, 0.0, -1.0, -1.0, 0.0] + agent.init_state()

    def world_ode(st, t):
        bx, by, vx, vy, th, om, en, _dm, q_t1, q_del, tau_t2 = st[0:11]
        ctrl = st[11:]
        ct, st_sin = math.cos(th), math.sin(th)

        dq_t1 = ((q_t1 - q_t1 ** 3) + 0.15 + 1.80 * sigmoid(18.0 * (en - 0.88))) / 0.15
        t1_done = sigmoid(6.0 * q_t1)

        r_nest = math.hypot(bx, by)
        at_nest = sigmoid(8.0 * (0.95 - r_nest))
        dq_del = ((q_del - q_del ** 3) + 0.15 + 1.60 * t1_done * at_nest) / 0.12
        t2_active = sigmoid(6.0 * q_del)
        t2_shut = sigmoid(30.0 * q_del)
        dtau_t2 = t2_active

        # Smoothly switch to rotated landmark constellation once agent returns home for Trip 2
        cur_lms = [
            ((1.0 - t2_shut) * DEFAULT_LANDMARKS[k][0] + t2_shut * rotated_landmarks[k][0],
             (1.0 - t2_shut) * DEFAULT_LANDMARKS[k][1] + t2_shut * rotated_landmarks[k][1])
            for k in range(N_LM)
        ]

        odor_on = 1.0 - t1_done
        nectar_on = 1.0 - t2_shut  # Extinction-free / feedback-free Trip-2 probe!

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px, py = bx + R_BODY * nx, by + R_BODY * ny

            dx, dy = cx_orig - px, cy_orig - py
            r2 = dx * dx + dy * dy
            r = math.sqrt(r2 + 0.0025)
            s_food[i] = odor_on * (1.60 / (1.0 + r2 / 25.0)) * 0.5 * (1.0 + (nx * dx + ny * dy) / r) + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i] = nectar_on * (1.60 / 1.15) * math.exp(-r2 / (1.15 ** 2))

        s_lms = sense_landmarks_16sec(bx, by, ct, st_sin, cur_lms, t, ph_lm)
        pores_now = [sigmoid(-BETA_P * ctrl[i]) for i in range(N_SEC)]
        uptake_now = sum(pores_now[i] * n_cont[i] for i in range(N_SEC)) / N_SEC

        th_h_int = ctrl[2 * N_SEC + 4]
        vx_odom, vy_odom, om_odom = drifted_body_odometry(
            vx, vy, om, th, th_h_int, t, (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0), drift_scale=0.0
        )

        d_ctrl, pores, drive, extra_cost = agent.deriv_and_act(
            ctrl, s_food, s_tox, om_odom, en, vx_odom, vy_odom, uptake_now, s_lms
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

        offloading = t2_active * at_nest * sigmoid(10.0 * (2.0 - tau_t2))
        brood_offload = 3.2 * offloading * (en - 0.35)
        d_en = K_EAT * uptake * (1.0 - en) - brood_offload - C_BASAL - C_MOVE * f_mag2 - extra_cost
        return [vx, vy, dvx, dvy, om, dom, d_en, 0.0, dq_t1, dq_del, dtau_t2] + d_ctrl

    t = 0.0
    steps = int(t_max / dt)
    delivered = False
    hit_orig = False
    hit_rot = False
    probe_angle_deg = None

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
            break

        if not delivered:
            if state[8] > 0.5 and state[9] > 0.5 and math.hypot(bx, by) <= 1.15 and en <= 0.50:
                delivered = True
        else:
            if probe_angle_deg is None and math.hypot(bx, by) >= 2.60:
                probe_angle_deg = math.degrees(math.atan2(by, bx))
            if math.hypot(bx - cx_orig, by - cy_orig) <= 0.90:
                hit_orig = True
            if math.hypot(bx - cx_rot, by - cy_rot) <= 0.90:
                hit_rot = True

    return {
        "delivered": delivered,
        "hit_orig": hit_orig,
        "hit_rot": hit_rot,
        "probe_deg": probe_angle_deg if probe_angle_deg is not None else 0.0,
    }


def main():
    agents = [LockedRingPlaceAdapter(), LandmarkMapCX()]
    n_seeds = 20

    print("EXPERIMENT 6B: ODOMETRIC DRIFT, KIDNAPPING & CONTINUOUS LANDMARK LOOP CLOSURE\n")

    # 1. Arena 6B-1: Multi-Bout Depletion Switch Under Continuous Odometric Drift
    print("=== Arena 6B-1: 2-Cache Depletion Switch Under Continuous Gyro + Slip Drift ===")
    print(f"  {'Agent':<30} | {'Survive':>8} | {'Trip1Both%':>10} | {'Trip2CacheA%':>12} | {'MaxOdomErr':>10} | {'End E':>6}")
    print("  " + "-" * 90)
    for ag in agents:
        res = [run_6b1_drifted_depletion_switch(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        t1 = 100.0 * sum(1 for r in res if r["t1_ok"]) / n_seeds
        t2a = 100.0 * sum(1 for r in res if r["t2_cache_a"]) / n_seeds
        merr = sum(r["max_odom_err"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | {surv:6.1f}%  | {t1:8.1f}%  | {t2a:10.1f}%  | {merr:8.2f} u | {ee:6.3f}")
    print()

    # 2. Arena 6B-2: Menzel Dark-Box Displacement (3.05u Shift + +-80 deg Rotation)
    print("=== Arena 6B-2: Menzel Dark-Box Kidnapping (3.05u Shift + +-80 deg Rotation) -> Shortcut A ===")
    print(f"  {'Agent':<30} | {'Survive':>8} | {'Kidnapped%':>10} | {'Bout3CacheA%':>12} | {'TrueShortcut%':>13} | {'EndOdomErr':>10} | {'End E':>6}")
    print("  " + "-" * 105)
    for ag in agents:
        res = [run_6b2_dark_box_kidnapping(ag, s) for s in range(n_seeds)]
        surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
        kd = 100.0 * sum(1 for r in res if r["kidnapped"]) / n_seeds
        b3a = 100.0 * sum(1 for r in res if r["b3_reached_a"]) / n_seeds
        sc = 100.0 * sum(1 for r in res if r["true_shortcut"]) / n_seeds
        eerr = sum(r["end_odom_err"] for r in res) / n_seeds
        ee = sum(r["energy"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | {surv:6.1f}%  | {kd:8.1f}%  | {b3a:10.1f}%  | {sc:11.1f}%  | {eerr:8.2f} u | {ee:6.3f}")
    print()

    # 3. Arena 6B-3: Cue-Card / Landmark Constellation Rotation (+55 deg CCW)
    print("=== Arena 6B-3: Silent Landmark Constellation Rotation (+55.0 deg CCW) — Zero-Oracle Proof ===")
    print(f"  {'Agent':<30} | {'Trip1OK%':>8} | {'HitOrig(0d)%':>12} | {'HitRot(+55d)%':>13} | {'MeanProbeBearing':>16}")
    print("  " + "-" * 90)
    for ag in agents:
        res = [run_6b3_landmark_rotation_conflict(ag, s, rot_deg=55.0) for s in range(n_seeds)]
        t1 = 100.0 * sum(1 for r in res if r["delivered"]) / n_seeds
        ho = 100.0 * sum(1 for r in res if r["hit_orig"]) / n_seeds
        hr = 100.0 * sum(1 for r in res if r["hit_rot"]) / n_seeds
        ang = sum(r["probe_deg"] for r in res) / n_seeds
        print(f"  {ag.name:<30} | {t1:6.1f}%  | {ho:10.1f}%  | {hr:11.1f}%  | {ang:+13.1f} deg")
    print()

    # 4. Arena 6B-4: Zero-Drift & Zero-Landmark Graceful Degradation Controls (6A-2 & 5B-A)
    print("=== Arena 6B-4: Zero-Drift & Zero-Landmark Graceful Degradation Control ===")
    print(f"  {'Control Benchmark (0 Drift, 0 Landmarks)':<42} | {'J: RingPlaceCX':>22} | {'K: LandmarkMapCX':>22}")
    print("  " + "-" * 92)

    r_j_6a2 = [run_6a_symmetric_silent_fork(agents[0].core, "6A2_narrow_phantom", s) for s in range(n_seeds)]
    r_k_6a2 = [run_6a_symmetric_silent_fork(agents[1], "6A2_narrow_phantom", s) for s in range(n_seeds)]
    s_j_6a2 = f"{100*sum(r['reached'] for r in r_j_6a2)/n_seeds:5.1f}% hit ({sum(r['energy'] for r in r_j_6a2)/n_seeds:4.3f} E)"
    s_k_6a2 = f"{100*sum(r['reached'] for r in r_k_6a2)/n_seeds:5.1f}% hit ({sum(r['energy'] for r in r_k_6a2)/n_seeds:4.3f} E)"
    print(f"  {'6B-4a: Narrow Symmetric Fork (6A-2 Replay)':<42} | {s_j_6a2:>22} | {s_k_6a2:>22}")

    r_j_5ba = [run_5ba_single_cache_distractor(agents[0].core, s) for s in range(n_seeds)]
    r_k_5ba = [run_5ba_single_cache_distractor(agents[1], s) for s in range(n_seeds)]
    s_j_5ba = f"{100*sum(r['trip2_returned'] for r in r_j_5ba)/n_seeds:5.1f}% T2  ({sum(r['energy'] for r in r_j_5ba)/n_seeds:4.3f} E)"
    s_k_5ba = f"{100*sum(r['trip2_returned'] for r in r_k_5ba)/n_seeds:5.1f}% T2  ({sum(r['energy'] for r in r_k_5ba)/n_seeds:4.3f} E)"
    print(f"  {'6B-4b: 1-Cache Distractor (5B-A Replay)':<42} | {s_j_5ba:>22} | {s_k_5ba:>22}")


if __name__ == "__main__":
    main()
