"""
Experiment 3A: Zero-Edit Economic Defendability Phase Sweep
===========================================================
Imports locked `SkinOnlyStackedCX` (L2) and `TerritorialBubbleAgent` (L3)
directly from `layer3_resource_bubble.py` WITHOUT editing a single parameter
or line of controller code, and maps two continuous RK4 phase diagrams
(N = 10 deterministic seeds per grid point):

  1. Grid 1 (Contested Patch 2D Phase Diagram):
       rival_count in {0, 1, 2, 3}  x  patch_richness (amp) in {0.8, 1.4, 2.1, 3.0}
     Maps Delta_E = E_net(L3) - E_net(L2) across the scarcity floor and the
     competitor-swamping ceiling (Jerram Brown 1964; Gill & Wolf 1975).

  2. Curve 2 (Shear Plume Entrainment Curve):
       plume drift speed |vy| in {0.20, 0.50, 0.80, 1.10, 1.40, 1.70, 2.00}
     Straddles bare max swim speed (F_MAX / DRAG_V = 1.18 u/s) to locate the
     exact hydrodynamic onset where viscous dragging/cupping overtakes bare
     skin contact.
"""

import math
import random
import layer3_resource_bubble as L3M
from layer3_resource_bubble import (
    N_SEC, COS_PHI, SIN_PHI, R_BODY, R_BUBBLE, MASS, DRAG_V, DRAG_SKIRT,
    INERTIA, DRAG_W, F_MAX, K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG,
    sigmoid, SkinOnlyStackedCX, TerritorialBubbleAgent,
)


def run_custom_trial(agent, e0, p_defs, r_defs, b_defs, rng_seed, t_max=16.0, dt=0.04):
    rng = random.Random(rng_seed)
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
            pockets_now.append((px_k, py_k, max(0.0, amp_k), amp_k))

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

        d_ctrl, pores, drive, a_cup, a_def, e_cost_bub = agent.deriv_and_act(
            ctrl, s_food, s_tox, om, en, n_bub, h_bub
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

        eff_drag = DRAG_V + (DRAG_SKIRT if agent.has_bubble else 0.0)
        dvx = (-eff_drag * vx + fx_agent + fx_react) / MASS
        dvy = (-eff_drag * vy + fy_agent + fy_react) / MASS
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

    return {
        "alive": alive,
        "end_energy": max(0.0, state[6]),
        "harvested": state[8],
    }


def main():
    ag_l2 = SkinOnlyStackedCX()
    ag_l3 = TerritorialBubbleAgent()
    n_seeds = 10

    print(f"ZERO-EDIT PHASE SWEEP (importing locked L2/L3 directly from {L3M.__name__}.py)\n")
    print("=== GRID 1: CONTESTED PATCH 2D ECONOMIC DEFENDABILITY PHASE DIAGRAM ===")
    print("    Delta_E = E_net(L3) - E_net(L2)  [+ => Layer 3 profitable | - => Layer 2 leaner]\n")

    amps = [0.8, 1.4, 2.1, 3.0]
    rival_counts = [0, 1, 2, 3]
    base_rivals = [(4.3, +1.5), (0.3, -2.4), (4.2, -1.6)]

    hdr = f"  {'Rivals \\ Richness':<19} | " + " | ".join(f"amp={a:<4.1f}         " for a in amps)
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))

    for rc in rival_counts:
        cells = []
        for amp in amps:
            e2_list, e3_list, h2_list, h3_list = [], [], [], []
            for s in range(n_seeds):
                jrng = random.Random(70000 + rc * 1000 + int(amp * 100) + s * 17)
                p_defs = [{"x": 2.0, "y": 0.0, "amp": amp, "mobile": 0.0,
                           "vx0": 0.0, "vy0": 0.0, "repl": 0.55}]
                r_defs = [(bx + jrng.uniform(-0.18, 0.18), by + jrng.uniform(-0.18, 0.18))
                          for bx, by in base_rivals[:rc]]
                b_defs = [
                    (2.05 + jrng.uniform(-0.10, 0.10), +2.6, 0.00, -0.28, 1.65),
                    (4.20, -0.75 + jrng.uniform(-0.10, 0.10), -0.30, +0.12, 1.65),
                    (1.85 + jrng.uniform(-0.10, 0.10), -2.8, +0.03, +0.30, 1.65),
                ]
                seed_id = 80000 + rc * 500 + int(amp * 100) + s * 29
                r2 = run_custom_trial(ag_l2, 0.36, p_defs, r_defs, b_defs, seed_id)
                r3 = run_custom_trial(ag_l3, 0.36, p_defs, r_defs, b_defs, seed_id)
                e2_list.append(r2["end_energy"])
                e3_list.append(r3["end_energy"])
                h2_list.append(r2["harvested"])
                h3_list.append(r3["harvested"])

            m2 = sum(e2_list) / n_seeds
            m3 = sum(e3_list) / n_seeds
            de = m3 - m2
            dh = (sum(h3_list) - sum(h2_list)) / n_seeds
            tag = "L3+" if de > 0.005 else ("TIE" if abs(de) <= 0.005 else "L2+")
            cells.append(f"{de:+6.3f} ({tag} dH{dh:+.2f})")
        print(f"  {rc} rivals            | " + " | ".join(cells))

    print("\n=== CURVE 2: SHEAR PLUME ENTRAINMENT CURVE (Bare Max Swim Speed = 1.18 u/s) ===")
    print(f"  {'Plume |vy|':<11} | {'L2 Harv':>8} | {'L3 Harv':>8} | {'L2 Net E':>8} | {'L3 Net E':>8} | {'Delta_E':>8} | {'Regime'}")
    print("  " + "-" * 76)
    speeds = [0.20, 0.50, 0.80, 1.10, 1.40, 1.70, 2.00]
    for spd in speeds:
        e2_l, e3_l, h2_l, h3_l = [], [], [], []
        for s in range(n_seeds):
            jrng = random.Random(90000 + int(spd * 100) + s * 23)
            p_defs = [
                {"x": 2.1, "y": +2.6 + jrng.uniform(-0.2, 0.2), "amp": 1.15, "mobile": 1.0,
                 "vx0": -0.05, "vy0": -spd, "repl": 0.0},
                {"x": 2.9, "y": +6.4 + jrng.uniform(-0.2, 0.2), "amp": 1.15, "mobile": 1.0,
                 "vx0": -0.05, "vy0": -spd, "repl": 0.0},
                {"x": 2.5, "y": +10.2 + jrng.uniform(-0.2, 0.2), "amp": 1.15, "mobile": 1.0,
                 "vx0": -0.05, "vy0": -spd, "repl": 0.0},
            ]
            seed_id = 95000 + int(spd * 100) + s * 31
            r2 = run_custom_trial(ag_l2, 0.36, p_defs, [], [], seed_id)
            r3 = run_custom_trial(ag_l3, 0.36, p_defs, [], [], seed_id)
            e2_l.append(r2["end_energy"])
            e3_l.append(r3["end_energy"])
            h2_l.append(r2["harvested"])
            h3_l.append(r3["harvested"])

        h2m, h3m = sum(h2_l) / n_seeds, sum(h3_l) / n_seeds
        e2m, e3m = sum(e2_l) / n_seeds, sum(e3_l) / n_seeds
        de = e3m - e2m
        reg = "L3 Entrainment Win" if de > 0.01 else ("Crossover" if abs(de) <= 0.01 else "L2 Nomadic Win")
        print(f"  {spd:6.2f} u/s  | {h2m:8.3f} | {h3m:8.3f} | {e2m:8.3f} | {e3m:8.3f} | {de:+8.3f} | {reg}")


if __name__ == "__main__":
    main()
