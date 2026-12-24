"""
Experiment 3B: Symmetric Multi-Agent Territoriality & Prior-Residence Emergence
===============================================================================
Places TWO IDENTICAL agents (same locked weights imported directly from
`layer3_resource_bubble.py`, ZERO "owner" vs. "intruder" flags, exact 1:1
Newton's 3rd Law pair forces F_1on2 + F_2on1 == 0) into a shared 2-patch arena:

  - Patch A (Primary Upwelling Spring) at (2.8, 0.0)
  - Patch B (Secondary Upwelling Spring) at (5.8, 0.0)   [both on y=0 symmetry axis]

Varies Agent 1's arrival head-start Delta_d in {0.0, 0.5, 1.5, 3.0} units
closer to Patch A (N = 20 deterministic seeds per Delta_d), comparing:
  - Pair L3 vs. L3: Two identical `TerritorialBubbleAgent` organisms
  - Pair L2 vs. L2: Two identical lean `SkinOnlyStackedCX` organisms

Measures:
  (a) Territory Partition Rate % (one settles on Patch A, the other on Patch B)
  (b) Dogpile / Shared-Patch Rate % (both crowd onto the same patch)
  (c) Escalation / Contest Rate % (sustained mutual perimeter combat / standoff)
  (d) Agent 1, Agent 2, and Combined Net Final Energy (E1, E2, E1+E2)
"""

import math
import random
from layer3_resource_bubble import (
    N_SEC, COS_PHI, SIN_PHI, R_BODY, R_BUBBLE, MASS, DRAG_V, DRAG_SKIRT,
    INERTIA, DRAG_W, F_MAX, K_EAT, C_BASAL, C_MOVE,
    sigmoid, SkinOnlyStackedCX, TerritorialBubbleAgent,
)


def run_two_agent_contest(agent_cls, delta_d, seed, t_max=18.0, dt=0.04):
    ag1 = agent_cls()
    ag2 = agent_cls()
    c_len = len(ag1.init_state())

    rng = random.Random(120000 + int(delta_d * 100) * 97 + seed * 43)
    ph1 = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph2 = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    # Exact Z2 reflection symmetry across y = 0 when delta_d == 0.0
    ang = math.radians(34.0)
    d1 = 1.65
    d2 = 1.65 + delta_d
    p_ax, p_ay = 2.8, 0.0
    p_bx, p_by = 5.8, 0.0

    x1_0 = p_ax - d1 * math.cos(ang)
    y1_0 = +d1 * math.sin(ang)
    x2_0 = p_ax - d2 * math.cos(ang)
    y2_0 = -d2 * math.sin(ang)

    e0 = 0.38
    amp0 = 1.85
    repl = 0.52

    # State layout:
    #   [0..9)   : Agent 1 [x, y, vx, vy, th, om, en, harv, def_work_int]
    #   [9..18)  : Agent 2 [x, y, vx, vy, th, om, en, harv, def_work_int]
    #   [18..20) : Patch amplitudes [amp_A, amp_B]
    #   [20..20+c_len)       : Agent 1 controller
    #   [20+c_len..20+2*c_len): Agent 2 controller
    st0 = (
        [x1_0, y1_0, 0.0, 0.0, 0.0, 0.0, e0, 0.0, 0.0]
        + [x2_0, y2_0, 0.0, 0.0, 0.0, 0.0, e0, 0.0, 0.0]
        + [amp0, amp0]
        + ag1.init_state()
        + ag2.init_state()
    )

    patches_xy = [(p_ax, p_ay), (p_bx, p_by)]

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

            # Conspecific presence felt on outer perimeter shell h_bub (no owner/intruder flag!)
            dbx, dby = other_x - ubx, other_y - uby
            hb = 1.45 * math.exp(-(dbx * dbx + dby * dby) / (1.20 ** 2))

            s_food[i] = sf + 0.015 * math.sin(3.3 * t + ph[i])
            s_tox[i] = 0.012 * math.sin(2.9 * t + 1.7 * ph[i])
            n_cont[i] = nc
            n_bub[i] = nb
            h_bub[i] = hb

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
        b1 = st[0:9]
        b2 = st[9:18]
        amp_a, amp_b = max(0.0, st[18]), max(0.0, st[19])
        amps = [amp_a, amp_b]
        c1 = st[20: 20 + c_len]
        c2 = st[20 + c_len: 20 + 2 * c_len]

        sf1, st1, nc1, nb1, hb1 = sense_for_agent(b1[0], b1[1], b1[4], b2[0], b2[1], amps, ph1, t)
        sf2, st2, nc2, nb2, hb2 = sense_for_agent(b2[0], b2[1], b2[4], b1[0], b1[1], amps, ph2, t)

        dc1, pores1, drv1, acup1, adef1, ecost1 = ag1.deriv_and_act(c1, sf1, st1, b1[5], b1[6], nb1, hb1)
        dc2, pores2, drv2, acup2, adef2, ecost2 = ag2.deriv_and_act(c2, sf2, st2, b2[5], b2[6], nb2, hb2)

        fx1, fy1 = thrust_vec(b1[4], drv1)
        fx2, fy2 = thrust_vec(b2[4], drv2)

        # Exact 1:1 Newton's 3rd Law pair interaction between Agent 1 and Agent 2:
        #   1) Physical soft-core body exclusion at 2 * R_BODY = 0.90
        #   2) Agent 1 bubble wall pushing Agent 2 (+u12 on 2, -u12 on 1)
        #   3) Agent 2 bubble wall pushing Agent 1 (-u12 on 1, +u12 on 2)
        dx12 = b2[0] - b1[0]
        dy12 = b2[1] - b1[1]
        dist12 = math.sqrt(dx12 * dx12 + dy12 * dy12 + 0.0025)
        u12x, u12y = dx12 / dist12, dy12 / dist12

        f_core = 3.5 * sigmoid(10.0 * (2.0 * R_BODY - dist12))
        wall12 = sigmoid(5.0 * (R_BUBBLE + 0.25 - dist12))
        f_bub_1on2 = 2.35 * dir_def_gain(b1[4], adef1, +u12x, +u12y) * wall12
        f_bub_2on1 = 2.35 * dir_def_gain(b2[4], adef2, -u12x, -u12y) * wall12
        f_pair_mag = f_core + f_bub_1on2 + f_bub_2on1

        # Equal and opposite forces on Agent 1 and Agent 2 (strict momentum conservation!)
        fx_int1, fy_int1 = -f_pair_mag * u12x, -f_pair_mag * u12y
        fx_int2, fy_int2 = +f_pair_mag * u12x, +f_pair_mag * u12y

        # Anchored patch tethering reaction from each agent's own cupping field
        mc1, mc2 = sum(acup1) / N_SEC, sum(acup2) / N_SEC
        ov1 = []
        ov2 = []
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

        eff_drag = DRAG_V + (DRAG_SKIRT if ag1.has_bubble else 0.0)
        dvx1 = (-eff_drag * b1[2] + fx1 + fx_int1) / MASS
        dvy1 = (-eff_drag * b1[3] + fy1 + fy_int1) / MASS
        dom1 = (-DRAG_W * b1[5]) / INERTIA

        dvx2 = (-eff_drag * b2[2] + fx2 + fx_int2) / MASS
        dvy2 = (-eff_drag * b2[3] + fy2 + fy_int2) / MASS
        dom2 = (-DRAG_W * b2[5]) / INERTIA

        up1 = sum(pores1[i] * nc1[i] for i in range(N_SEC)) / N_SEC
        up2 = sum(pores2[i] * nc2[i] for i in range(N_SEC)) / N_SEC
        fm1 = (fx1 * fx1 + fy1 * fy1) / (F_MAX * F_MAX)
        fm2 = (fx2 * fx2 + fy2 * fy2) / (F_MAX * F_MAX)

        gin1 = K_EAT * up1 * (1.0 - b1[6])
        gin2 = K_EAT * up2 * (1.0 - b2[6])
        den1 = gin1 - C_BASAL - C_MOVE * fm1 - ecost1
        den2 = gin2 - C_BASAL - C_MOVE * fm2 - ecost2

        # Late-window perimeter combat intensity (t >= 8s)
        late = sigmoid(4.0 * (t - 8.0))
        d_comb1 = late * (f_bub_1on2 + f_bub_2on1)
        d_comb2 = d_comb1

        # Shared resource depletion on Patch A and Patch B (crowding halves steady-state yield!)
        damp_a = repl * (amp0 - st[18]) - 0.55 * amp_a * (ov1[0] + ov2[0])
        damp_b = repl * (amp0 - st[19]) - 0.55 * amp_b * (ov1[1] + ov2[1])

        return (
            [b1[2], b1[3], dvx1, dvy1, b1[5], dom1, den1, gin1, d_comb1]
            + [b2[2], b2[3], dvx2, dvy2, b2[5], dom2, den2, gin2, d_comb2]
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

    # Settlement classification over final 6s steady window [12s, 18s]:
    r_claim = 1.45
    a1_on_a, a1_on_b = (d1a <= r_claim), (d1b <= r_claim)
    a2_on_a, a2_on_b = (d2a <= r_claim), (d2b <= r_claim)

    partitioned = (a1_on_a and a2_on_b) or (a1_on_b and a2_on_a)
    prior_res_win = (a1_on_a and a2_on_b)
    dogpiled = (a1_on_a and a2_on_a) or (a1_on_b and a2_on_b)
    # Sustained late perimeter push impulse (> 3.0 N*s over [8s, 18s]) or mutual exclusion deadlock
    escalated = (state[8] > 3.0) and (not partitioned)

    e1 = max(0.0, state[6])
    e2 = max(0.0, state[15])
    return {
        "partitioned": partitioned,
        "prior_res_win": prior_res_win,
        "dogpiled": dogpiled,
        "escalated": escalated,
        "combat_imp": state[8],
        "e1": e1,
        "e2": e2,
        "e_sum": e1 + e2,
        "h_sum": state[7] + state[16],
    }


def main():
    n_seeds = 20
    deltas = [0.0, 0.5, 1.5, 3.0]
    print("EXPERIMENT 3B: SYMMETRIC TWO-AGENT TERRITORIALITY & PRIOR-RESIDENCE EMERGENCE")
    print("  Exact 1:1 Newton's 3rd Law pair forces | Zero owner/intruder flags | N=20 seeds\n")

    for label, cls in [("PAIR L3 vs. L3: Two Identical TerritorialBubble Agents", TerritorialBubbleAgent),
                       ("PAIR L2 vs. L2: Two Identical Lean StackedCX Agents (Control)", SkinOnlyStackedCX)]:
        print(f"=== {label} ===")
        print(f"  {'HeadStart d':<12} | {'Partition%':>10} | {'A1->A,A2->B':>11} | {'Dogpile%':>8} | {'Deadlock%':>9} | {'E1':>6} | {'E2':>6} | {'E1+E2':>7} | {'HarvSum':>7}")
        print("  " + "-" * 96)
        for dd in deltas:
            res = [run_two_agent_contest(cls, dd, s) for s in range(n_seeds)]
            part = 100.0 * sum(1 for r in res if r["partitioned"]) / n_seeds
            prw = 100.0 * sum(1 for r in res if r["prior_res_win"]) / n_seeds
            dog = 100.0 * sum(1 for r in res if r["dogpiled"]) / n_seeds
            esc = 100.0 * sum(1 for r in res if r["escalated"]) / n_seeds
            e1 = sum(r["e1"] for r in res) / n_seeds
            e2 = sum(r["e2"] for r in res) / n_seeds
            es = sum(r["e_sum"] for r in res) / n_seeds
            hs = sum(r["h_sum"] for r in res) / n_seeds
            print(f"  Delta_d={dd:<4.1f} | {part:8.1f}%  | {prw:9.1f}%  | {dog:6.1f}%  | {esc:7.1f}%  | {e1:6.3f} | {e2:6.3f} | {es:7.3f} | {hs:7.3f}")
        print()


if __name__ == "__main__":
    main()
