"""
Experiment 3C: Bistable Substrate Anchoring & True Prior-Residence Emergence
============================================================================
Extends `TerritorialBubbleAgent` (imported unmodified from `layer3_resource_bubble.py`)
with a single symmetric continuous double-well substrate-grip variable `g_sub`:

    tau_g * dg_sub/dt = (g_sub - g_sub^3) - 0.46 + 1.55 * mean_n_bub + 1.80 * mean_n_bub * mean_h_bub

which smoothly increases benthic ground drag:
    gamma_eff = DRAG_V + DRAG_SKIRT + GAMMA_ANCHOR * sigmoid(5.5 * g_sub)

Pure Layer-0 `Resisting` against solid ground:
  - ZERO "owner" vs. "intruder" flags (Agent 1 and Agent 2 run identical code & weights)
  - ZERO `if/else` or `min/max` inside any agent controller
  - Exact 1:1 Newton's 3rd Law pair interaction (F_1on2 + F_2on1 == 0)
  - ONE single locked parameter set evaluated across BOTH:
      1) Two-Patch Contest (Delta_d in {0.0, 0.5, 1.5, 3.0}, N = 20 seeds)
      2) Single-Agent Ecological Regimes 3A (Shear Plume), 3B (Contested Patch),
         and 3C (Ephemeral Scattered Droplets) (N = 20 seeds) to check whether
         benthic anchoring helps or hurts shear/nomadic foraging.
"""

import math
import random
from layer3_resource_bubble import (
    N_SEC, COS_PHI, SIN_PHI, R_BODY, R_BUBBLE, MASS, DRAG_V, DRAG_SKIRT,
    INERTIA, DRAG_W, F_MAX, K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG,
    sigmoid, SkinOnlyStackedCX, TerritorialBubbleAgent, setup_regime,
)

TAU_GRIP = 0.14
GAMMA_ANCHOR = 16.0
C_GRIP_WORK = 0.0025


class AnchoredTerritorialBubbleAgent:
    """
    Layer-3 Territorial Bubble + Layer-0 Bistable Substrate Holdfast (`g_sub`).
    Identical equations and weights across all agents and all regimes.
    """
    name = "L3+: AnchoredBubble"
    has_bubble = True

    def __init__(self):
        self.bub = TerritorialBubbleAgent()

    def init_state(self):
        # 64 TerritorialBubble states + 1 bistable substrate-grip coordinate g_sub
        return self.bub.init_state() + [-1.0]

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, n_bub, h_bub):
        bub_st = ctrl[:-1]
        g_sub = ctrl[-1]

        d_bub, pores, drive_l3, a_cup, a_def, e_cost_bub = self.bub.deriv_and_act(
            bub_st, s_food, s_tox, omega, energy, n_bub, h_bub
        )

        mean_nb = sum(n_bub) / N_SEC
        mean_hb = sum(h_bub) / N_SEC

        # Continuous double-well holdfast latch: engages when holding an interior
        # resource pocket (reinforced under perimeter collision load), self-releases
        # (-0.46 < -F_crit) when resource depletes or drifts outside R_bubble.
        dg_sub = ((g_sub - g_sub ** 3) - 0.46 + 1.55 * mean_nb + 1.80 * mean_nb * mean_hb) / TAU_GRIP
        a_grip = sigmoid(5.5 * g_sub)

        extra_drag = DRAG_SKIRT + GAMMA_ANCHOR * a_grip
        total_cost = e_cost_bub + C_GRIP_WORK * (a_grip * a_grip)
        return d_bub + [dg_sub], pores, drive_l3, a_cup, a_def, total_cost, extra_drag


def wrap_unanchored_step(agent, ctrl, s_food, s_tox, omega, energy, n_bub, h_bub):
    if isinstance(agent, AnchoredTerritorialBubbleAgent):
        return agent.deriv_and_act(ctrl, s_food, s_tox, omega, energy, n_bub, h_bub)
    d_c, pores, drv, ac, ad, ec = agent.deriv_and_act(ctrl, s_food, s_tox, omega, energy, n_bub, h_bub)
    ex_drag = DRAG_SKIRT if agent.has_bubble else 0.0
    return d_c, pores, drv, ac, ad, ec, ex_drag


# ==============================================================================
# Part 1: Symmetric Two-Agent Contest (Delta_d in {0.0, 0.5, 1.5, 3.0})
# ==============================================================================

def run_two_agent_contest(agent_cls, delta_d, seed, t_max=18.0, dt=0.04):
    ag1 = agent_cls()
    ag2 = agent_cls()
    c_len = len(ag1.init_state())

    rng = random.Random(120000 + int(delta_d * 100) * 97 + seed * 43)
    ph1 = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph2 = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    ang = math.radians(34.0)
    d1 = 1.65
    d2 = 1.65 + delta_d
    p_ax, p_ay = 2.8, 0.0
    p_bx, p_by = 5.8, 0.0

    x1_0, y1_0 = p_ax - d1 * math.cos(ang), +d1 * math.sin(ang)
    x2_0, y2_0 = p_ax - d2 * math.cos(ang), -d2 * math.sin(ang)

    e0 = 0.38
    amp0 = 1.85
    repl = 0.52
    patches_xy = [(p_ax, p_ay), (p_bx, p_by)]

    st0 = (
        [x1_0, y1_0, 0.0, 0.0, 0.0, 0.0, e0, 0.0, 0.0]
        + [x2_0, y2_0, 0.0, 0.0, 0.0, 0.0, e0, 0.0, 0.0]
        + [amp0, amp0]
        + ag1.init_state()
        + ag2.init_state()
    )

    def sense_for_agent(bx, by, th, other_x, other_y, amps, ph, t):
        ct, st_sin = math.cos(th), math.sin(th)
        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        n_bub = [0.0] * N_SEC
        h_bub = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            sx, sy = bx + R_BODY * nx, by + R_BODY * ny
            ubx, uby = bx + R_BUBBLE * nx, by + R_BUBBLE * ny

            sf = nc = nb = 0.0
            for (px_k, py_k), eff_amp in zip(patches_xy, amps):
                dx, dy = px_k - sx, py_k - sy
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                sf += (eff_amp / (1.0 + r2 / 22.0)) * inc
                nc += (eff_amp / 1.15) * math.exp(-r2 / (0.95 ** 2))

                cdx, cdy = px_k - bx, py_k - by
                cr = math.sqrt(cdx * cdx + cdy * cdy + 0.0025)
                in_disk = sigmoid(4.0 * (R_BUBBLE - cr))
                align = 0.5 * (1.0 + (nx * cdx + ny * cdy) / cr)
                nb += eff_amp * in_disk * align

            dbx, dby = other_x - ubx, other_y - uby
            hb = 1.45 * math.exp(-(dbx * dbx + dby * dby) / (1.20 ** 2))

            s_food[i] = sf + 0.015 * math.sin(3.3 * t + ph[i])
            s_tox[i] = 0.012 * math.sin(2.9 * t + 1.7 * ph[i])
            n_cont[i], n_bub[i], h_bub[i] = nc, nb, hb

        return s_food, s_tox, n_cont, n_bub, h_bub

    def dir_def_gain(th, a_def, ux, uy):
        ct, st_sin = math.cos(th), math.sin(th)
        acc = 0.0
        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            acc += a_def[i] * math.exp(((nx * ux + ny * uy) - 1.0) / 0.25)
        return acc / 2.2

    def thrust_vec(th, drive):
        ct, st_sin = math.cos(th), math.sin(th)
        dx_t = dy_t = 0.0
        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            dx_t += drive[i] * nx
            dy_t += drive[i] * ny
        sc = F_MAX / math.sqrt(1.0 + dx_t * dx_t + dy_t * dy_t)
        return dx_t * sc, dy_t * sc

    def pair_ode(st, t):
        b1, b2 = st[0:9], st[9:18]
        amp_a, amp_b = max(0.0, st[18]), max(0.0, st[19])
        amps = [amp_a, amp_b]
        c1 = st[20: 20 + c_len]
        c2 = st[20 + c_len: 20 + 2 * c_len]

        sf1, st1, nc1, nb1, hb1 = sense_for_agent(b1[0], b1[1], b1[4], b2[0], b2[1], amps, ph1, t)
        sf2, st2, nc2, nb2, hb2 = sense_for_agent(b2[0], b2[1], b2[4], b1[0], b1[1], amps, ph2, t)

        dc1, pores1, drv1, acup1, adef1, ecost1, ex_drag1 = wrap_unanchored_step(
            ag1, c1, sf1, st1, b1[5], b1[6], nb1, hb1
        )
        dc2, pores2, drv2, acup2, adef2, ecost2, ex_drag2 = wrap_unanchored_step(
            ag2, c2, sf2, st2, b2[5], b2[6], nb2, hb2
        )

        fx1, fy1 = thrust_vec(b1[4], drv1)
        fx2, fy2 = thrust_vec(b2[4], drv2)

        dx12, dy12 = b2[0] - b1[0], b2[1] - b1[1]
        dist12 = math.sqrt(dx12 * dx12 + dy12 * dy12 + 0.0025)
        u12x, u12y = dx12 / dist12, dy12 / dist12

        f_core = 3.5 * sigmoid(10.0 * (2.0 * R_BODY - dist12))
        wall12 = sigmoid(5.0 * (R_BUBBLE + 0.25 - dist12))
        f_bub_1on2 = 2.35 * dir_def_gain(b1[4], adef1, +u12x, +u12y) * wall12
        f_bub_2on1 = 2.35 * dir_def_gain(b2[4], adef2, -u12x, -u12y) * wall12
        f_pair_mag = f_core + f_bub_1on2 + f_bub_2on1

        # Strict 1:1 equal and opposite forces between Agent 1 and Agent 2
        fx_int1, fy_int1 = -f_pair_mag * u12x, -f_pair_mag * u12y
        fx_int2, fy_int2 = +f_pair_mag * u12x, +f_pair_mag * u12y

        mc1, mc2 = sum(acup1) / N_SEC, sum(acup2) / N_SEC
        ov1, ov2 = [], []
        for (px_k, py_k) in patches_xy:
            d1x, d1y = px_k - b1[0], py_k - b1[1]
            r1 = math.sqrt(d1x * d1x + d1y * d1y + 0.01)
            in1 = sigmoid(4.0 * (R_BUBBLE - r1))
            fx_int1 += 0.85 * 2.8 * mc1 * in1 * (d1x / r1) * math.tanh(r1)
            fy_int1 += 0.85 * 2.8 * mc1 * in1 * (d1y / r1) * math.tanh(r1)
            ov1.append(math.exp(-(d1x * d1x + d1y * d1y) / (0.95 ** 2)) * (sum(pores1) / N_SEC))

            d2x, d2y = px_k - b2[0], py_k - b2[1]
            r2 = math.sqrt(d2x * d2x + d2y * d2y + 0.01)
            in2 = sigmoid(4.0 * (R_BUBBLE - r2))
            fx_int2 += 0.85 * 2.8 * mc2 * in2 * (d2x / r2) * math.tanh(r2)
            fy_int2 += 0.85 * 2.8 * mc2 * in2 * (d2y / r2) * math.tanh(r2)
            ov2.append(math.exp(-(d2x * d2x + d2y * d2y) / (0.95 ** 2)) * (sum(pores2) / N_SEC))

        dvx1 = (-(DRAG_V + ex_drag1) * b1[2] + fx1 + fx_int1) / MASS
        dvy1 = (-(DRAG_V + ex_drag1) * b1[3] + fy1 + fy_int1) / MASS
        dom1 = (-DRAG_W * b1[5]) / INERTIA

        dvx2 = (-(DRAG_V + ex_drag2) * b2[2] + fx2 + fx_int2) / MASS
        dvy2 = (-(DRAG_V + ex_drag2) * b2[3] + fy2 + fy_int2) / MASS
        dom2 = (-DRAG_W * b2[5]) / INERTIA

        up1 = sum(pores1[i] * nc1[i] for i in range(N_SEC)) / N_SEC
        up2 = sum(pores2[i] * nc2[i] for i in range(N_SEC)) / N_SEC
        fm1 = (fx1 * fx1 + fy1 * fy1) / (F_MAX * F_MAX)
        fm2 = (fx2 * fx2 + fy2 * fy2) / (F_MAX * F_MAX)

        gin1 = K_EAT * up1 * (1.0 - b1[6])
        gin2 = K_EAT * up2 * (1.0 - b2[6])
        den1 = gin1 - C_BASAL - C_MOVE * fm1 - ecost1
        den2 = gin2 - C_BASAL - C_MOVE * fm2 - ecost2

        late = sigmoid(4.0 * (t - 8.0))
        d_comb = late * (f_bub_1on2 + f_bub_2on1)

        damp_a = repl * (amp0 - st[18]) - 0.55 * amp_a * (ov1[0] + ov2[0])
        damp_b = repl * (amp0 - st[19]) - 0.55 * amp_b * (ov1[1] + ov2[1])

        return (
            [b1[2], b1[3], dvx1, dvy1, b1[5], dom1, den1, gin1, d_comb]
            + [b2[2], b2[3], dvx2, dvy2, b2[5], dom2, den2, gin2, d_comb]
            + [damp_a, damp_b]
            + dc1
            + dc2
        )

    state = st0
    t = 0.0
    steps = int(t_max / dt)
    late_d1a = late_d1b = late_d2a = late_d2b = 0.0
    late_n = 0

    for _ in range(steps):
        k1 = pair_ode(state, t)
        s2 = [s + 0.5 * dt * k for s, k in zip(state, k1)]
        k2 = pair_ode(s2, t + 0.5 * dt)
        s3 = [s + 0.5 * dt * k for s, k in zip(state, k2)]
        k3 = pair_ode(s3, t + 0.5 * dt)
        s4 = [s + dt * k for s, k in zip(state, k3)]
        k4 = pair_ode(s4, t + dt)
        state = [s + (dt / 6.0) * (a + 2.0 * b + 2.0 * c + d)
                 for s, a, b, c, d in zip(state, k1, k2, k3, k4)]
        t += dt

        if t >= 12.0:
            late_d1a += math.hypot(state[0] - p_ax, state[1] - p_ay)
            late_d1b += math.hypot(state[0] - p_bx, state[1] - p_by)
            late_d2a += math.hypot(state[9] - p_ax, state[10] - p_ay)
            late_d2b += math.hypot(state[9] - p_bx, state[10] - p_by)
            late_n += 1

    d1a, d1b = late_d1a / late_n, late_d1b / late_n
    d2a, d2b = late_d2a / late_n, late_d2b / late_n

    r_claim = 1.45
    a1_on_a, a1_on_b = (d1a <= r_claim), (d1b <= r_claim)
    a2_on_a, a2_on_b = (d2a <= r_claim), (d2b <= r_claim)

    partitioned = (a1_on_a and a2_on_b) or (a1_on_b and a2_on_a)
    prior_res_win = (a1_on_a and a2_on_b)
    leapfrog_win = (a1_on_b and a2_on_a)
    dogpiled = (a1_on_a and a2_on_a) or (a1_on_b and a2_on_b)
    escalated = (state[8] > 3.0) and (not partitioned)

    e1, e2 = max(0.0, state[6]), max(0.0, state[15])
    return {
        "partitioned": partitioned,
        "prior_res_win": prior_res_win,
        "leapfrog_win": leapfrog_win,
        "dogpiled": dogpiled,
        "escalated": escalated,
        "e1": e1,
        "e2": e2,
        "e_sum": e1 + e2,
        "h_sum": state[7] + state[16],
    }


# ==============================================================================
# Part 2: Cross-Check AnchoredBubble on Single-Agent Regimes 3A, 3B, and 3C
# ==============================================================================

def run_single_regime(agent, regime_key, seed, t_max=16.0, dt=0.035):
    key_id = sum((idx + 1) * ord(ch) for idx, ch in enumerate(regime_key))
    rng = random.Random(40000 + key_id + seed * 53)
    e0, p_defs, r_defs, b_defs = setup_regime(regime_key, rng)

    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    n_p, n_r, n_b = len(p_defs), len(r_defs), len(b_defs)
    st0 = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, e0, 0.0, 0.0]
    for p in p_defs:
        st0 += [p["x"], p["y"], p["amp"]]
    for rx, ry in r_defs:
        st0 += [rx, ry, 0.0, 0.0]
    for zx, zy, vzx, vzy, _ba in b_defs:
        st0 += [zx, zy, vzx, vzy]
    idx_ctrl = len(st0)
    st0 += agent.init_state()

    idx_p0 = 9
    idx_r0 = idx_p0 + 3 * n_p
    idx_b0 = idx_r0 + 4 * n_r

    def world_ode(st, t):
        bx, by, vx, vy, th, om, en, _dmg, _harv = st[0:9]
        ct, st_sin = math.cos(th), math.sin(th)

        pockets_now = []
        for k in range(n_p):
            px_k, py_k, amp_k = st[idx_p0 + 3 * k: idx_p0 + 3 * k + 3]
            tw = p_defs[k]["tw"]
            env = math.exp(-((t - p_defs[k]["tp"]) / tw) ** 2) if tw > 0.0 else 1.0
            pockets_now.append((px_k, py_k, max(0.0, amp_k) * env, amp_k))

        rivals_now = [st[idx_r0 + 4 * m: idx_r0 + 4 * m + 4] for m in range(n_r)]
        bolus_now = [st[idx_b0 + 4 * m: idx_b0 + 4 * m + 4] for m in range(n_b)]
        ctrl = st[idx_ctrl:]

        s_food = [0.0] * N_SEC
        s_tox = [0.0] * N_SEC
        n_cont = [0.0] * N_SEC
        t_cont = [0.0] * N_SEC
        n_bub = [0.0] * N_SEC
        h_bub = [0.0] * N_SEC

        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            sx, sy = bx + R_BODY * nx, by + R_BODY * ny
            ubx, uby = bx + R_BUBBLE * nx, by + R_BUBBLE * ny

            sf = nc = nb = 0.0
            for px_k, py_k, eff_amp, _ra in pockets_now:
                dx, dy = px_k - sx, py_k - sy
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                sf += (eff_amp / (1.0 + r2 / 22.0)) * inc
                nc += (eff_amp / 1.15) * math.exp(-r2 / (1.05 ** 2))

                cdx, cdy = px_k - bx, py_k - by
                cr = math.sqrt(cdx * cdx + cdy * cdy + 0.0025)
                in_disk = sigmoid(4.0 * (R_BUBBLE - cr))
                align = 0.5 * (1.0 + (nx * cdx + ny * cdy) / cr)
                nb += eff_amp * in_disk * align

            tc = stx = hb = 0.0
            for m, (zx, zy, _vzx, _vzy) in enumerate(bolus_now):
                b_amp = b_defs[m][4]
                dx, dy = zx - sx, zy - sy
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                tc += b_amp * math.exp(-r2 / (0.85 ** 2))
                stx += b_amp * (0.95 / (1.0 + r2 / (1.35 ** 2))) * inc
                dbx, dby = zx - ubx, zy - uby
                hb += b_amp * math.exp(-(dbx * dbx + dby * dby) / (1.15 ** 2))

            for rx, ry, _rvx, _rvy in rivals_now:
                dbx, dby = rx - ubx, ry - uby
                hb += 1.40 * math.exp(-(dbx * dbx + dby * dby) / (1.20 ** 2))

            s_food[i] = sf + 0.015 * math.sin(3.3 * t + ph_f[i])
            s_tox[i] = stx + 0.015 * math.sin(2.9 * t + ph_t[i])
            n_cont[i], t_cont[i], n_bub[i], h_bub[i] = nc, tc, nb, hb

        d_ctrl, pores, drive, a_cup, a_def, e_cost_bub, ex_drag = wrap_unanchored_step(
            agent, ctrl, s_food, s_tox, om, en, n_bub, h_bub
        )

        dx_thr = dy_thr = 0.0
        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            dx_thr += drive[i] * nx
            dy_thr += drive[i] * ny

        n_scale = F_MAX / math.sqrt(1.0 + dx_thr * dx_thr + dy_thr * dy_thr)
        fx_agent, fy_agent = dx_thr * n_scale, dy_thr * n_scale

        fx_react = fy_react = 0.0
        mean_cup = sum(a_cup) / N_SEC

        d_pockets = []
        for k in range(n_p):
            px_k, py_k, eff_amp, raw_amp = pockets_now[k]
            pd = p_defs[k]
            mob = pd["mobile"]
            ddx, ddy = px_k - bx, py_k - by
            dist = math.sqrt(ddx * ddx + ddy * ddy + 0.01)
            in_bub = sigmoid(4.0 * (R_BUBBLE - dist))
            pvx, pvy = mob * pd["vx0"], mob * pd["vy0"]

            f_drag_x = 4.2 * mean_cup * in_bub * (vx - pvx)
            f_drag_y = 4.2 * mean_cup * in_bub * (vy - pvy)
            f_cup_x = -2.8 * mean_cup * in_bub * (ddx / dist) * math.tanh(dist)
            f_cup_y = -2.8 * mean_cup * in_bub * (ddy / dist) * math.tanh(dist)

            dpx = mob * (pvx + (f_drag_x + f_cup_x) / 1.1)
            dpy = mob * (pvy + (f_drag_y + f_cup_y) / 1.1)
            fx_react -= (0.28 * mob * f_drag_x + 0.85 * f_cup_x)
            fy_react -= (0.28 * mob * f_drag_y + 0.85 * f_cup_y)

            ag_ov = math.exp(-(ddx * ddx + ddy * ddy) / (1.05 ** 2)) * (sum(pores) / N_SEC)
            riv_ov = 0.0
            for rx, ry, _rvx, _rvy in rivals_now:
                rdx, rdy = px_k - rx, py_k - ry
                riv_ov += math.exp(-(rdx * rdx + rdy * rdy) / (0.55 ** 2))

            damp = pd["repl"] * (pd["amp"] - raw_amp) - 0.14 * eff_amp * ag_ov - 1.75 * eff_amp * riv_ov
            d_pockets += [dpx, dpy, damp]

        def directional_def_gain(ux, uy):
            acc = 0.0
            for i in range(N_SEC):
                nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
                ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
                acc += a_def[i] * math.exp(((nx * ux + ny * uy) - 1.0) / 0.25)
            return acc / 2.2

        d_rivals = []
        for rx, ry, rvx, rvy in rivals_now:
            gx = gy = 0.0
            for px_k, py_k, eff_amp, _ra in pockets_now:
                gdx, gdy = px_k - rx, py_k - ry
                gr = math.sqrt(gdx * gdx + gdy * gdy + 0.04)
                gx += 1.8 * eff_amp * (gdx / gr)
                gy += 1.8 * eff_amp * (gdy / gr)
            r_norm = 1.45 / math.sqrt(1.0 + gx * gx + gy * gy)
            rfx, rfy = gx * r_norm, gy * r_norm

            ddx, ddy = rx - bx, ry - by
            dist = math.sqrt(ddx * ddx + ddy * ddy + 0.01)
            ux, uy = ddx / dist, ddy / dist
            wall = sigmoid(5.0 * (R_BUBBLE + 0.25 - dist))
            f_push = 2.25 * directional_def_gain(ux, uy) * wall
            rfx += f_push * ux
            rfy += f_push * uy
            fx_react -= 0.45 * f_push * ux
            fy_react -= 0.45 * f_push * uy
            d_rivals += [rvx, rvy, (-2.2 * rvx + rfx) / 0.85, (-2.2 * rvy + rfy) / 0.85]

        d_bolus = []
        for m, (zx, zy, vzx, vzy) in enumerate(bolus_now):
            vzx0, vzy0 = b_defs[m][2], b_defs[m][3]
            ddx, ddy = zx - bx, zy - by
            dist = math.sqrt(ddx * ddx + ddy * ddy + 0.01)
            ux, uy = ddx / dist, ddy / dist
            wall = sigmoid(5.0 * (R_BUBBLE + 0.25 - dist))
            f_push = 2.35 * directional_def_gain(ux, uy) * wall
            fx_react -= 0.35 * f_push * ux
            fy_react -= 0.35 * f_push * uy
            dvzx = (-2.0 * (vzx - vzx0) + f_push * ux) / 0.50
            dvzy = (-2.0 * (vzy - vzy0) + f_push * uy) / 0.50
            d_bolus += [vzx, vzy, dvzx, dvzy]

        dvx = (-(DRAG_V + ex_drag) * vx + fx_agent + fx_react) / MASS
        dvy = (-(DRAG_V + ex_drag) * vy + fy_agent + fy_react) / MASS
        dom = (-DRAG_W * om) / INERTIA

        uptake = sum(pores[i] * n_cont[i] for i in range(N_SEC)) / N_SEC
        poison = sum(pores[i] * t_cont[i] for i in range(N_SEC)) / N_SEC
        f_mag2 = (fx_agent * fx_agent + fy_agent * fy_agent) / (F_MAX * F_MAX)

        gross_in = K_EAT * uptake * (1.0 - en)
        d_en = gross_in - C_BASAL - C_MOVE * f_mag2 - e_cost_bub - K_TOX_E * poison
        d_dmg = K_DMG * poison
        return ([vx, vy, dvx, dvy, om, dom, d_en, d_dmg, gross_in]
                + d_pockets + d_rivals + d_bolus + d_ctrl)

    state = st0
    t = 0.0
    steps = int(t_max / dt)
    alive = True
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
        if state[6] <= 0.0 or state[7] >= 1.0:
            alive = False
            break

    return {"alive": alive, "end_energy": max(0.0, state[6]), "harvested": state[8]}


def main():
    n_seeds = 20
    deltas = [0.0, 0.5, 1.5, 3.0]
    print("EXPERIMENT 3C: BISTABLE SUBSTRATE ANCHORING & TRUE PRIOR-RESIDENCE TEST")
    print("  1:1 Newton's 3rd Law | Zero owner/intruder flags | N=20 seeds\n")

    for label, cls in [
        ("PAIR L3+ vs. L3+: Two Identical AnchoredBubble Agents (Substrate Holdfast)", AnchoredTerritorialBubbleAgent),
        ("PAIR L3  vs. L3 : Two Identical Free-Floating Bubble Agents (Baseline)", TerritorialBubbleAgent),
    ]:
        print(f"=== {label} ===")
        print(f"  {'HeadStart d':<12} | {'Partition%':>10} | {'A1->A,A2->B':>11} | {'Leapfrog%':>9} | {'Dogpile%':>8} | {'Deadlock%':>9} | {'E1':>6} | {'E2':>6} | {'E1+E2':>7} | {'HarvSum':>7}")
        print("  " + "-" * 108)
        for dd in deltas:
            res = [run_two_agent_contest(cls, dd, s) for s in range(n_seeds)]
            part = 100.0 * sum(1 for r in res if r["partitioned"]) / n_seeds
            prw = 100.0 * sum(1 for r in res if r["prior_res_win"]) / n_seeds
            lpf = 100.0 * sum(1 for r in res if r["leapfrog_win"]) / n_seeds
            dog = 100.0 * sum(1 for r in res if r["dogpiled"]) / n_seeds
            esc = 100.0 * sum(1 for r in res if r["escalated"]) / n_seeds
            e1 = sum(r["e1"] for r in res) / n_seeds
            e2 = sum(r["e2"] for r in res) / n_seeds
            es = sum(r["e_sum"] for r in res) / n_seeds
            hs = sum(r["h_sum"] for r in res) / n_seeds
            print(f"  Delta_d={dd:<4.1f} | {part:8.1f}%  | {prw:9.1f}%  | {lpf:7.1f}%  | {dog:6.1f}%  | {esc:7.1f}%  | {e1:6.3f} | {e2:6.3f} | {es:7.3f} | {hs:7.3f}")
        print()

    print("=== CROSS-CHECK: SINGLE-AGENT ECOLOGICAL REGIMES 3A, 3B, AND 3C (N=20 SEEDS) ===")
    agents = [SkinOnlyStackedCX(), TerritorialBubbleAgent(), AnchoredTerritorialBubbleAgent()]
    for r_key, r_title in [
        ("3A_shear_plume",         "Regime 3A: Fast Shear Plume (vy = -1.38)"),
        ("3B_contested_patch",     "Regime 3B: Contested Rich Patch (2 Rivals + 3 Boluses)"),
        ("3C_ephemeral_scattered", "Regime 3C: Abundant & Ephemeral Scattered Droplets"),
    ]:
        print(f"  [{r_title}]")
        for ag in agents:
            res = [run_single_regime(ag, r_key, s) for s in range(n_seeds)]
            harv = sum(r["harvested"] for r in res) / n_seeds
            end_e = sum(r["end_energy"] for r in res) / n_seeds
            print(f"    {ag.name:<26} | Harvested={harv:6.3f} | Net End E={end_e:6.3f}")
        print()


if __name__ == "__main__":
    main()
