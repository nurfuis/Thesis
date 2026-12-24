"""
Experiment 3: Layer 3 Territory & The Resource Bubble (`layer3_resource_bubble.py`)
===================================================================================
Tests whether extending push/block/let/resist/drag and valence dynamics outward
from the physical skin (R_body = 0.45) to a defended/cupped resource perimeter
(R_bubble = 1.65) behaves as an economically conditional phase transition
(Brown 1964, Economic Defendability):

  - Agent L2 (`StackedCX` — Skin-Only Baseline): Imports the exact locked
    Layer-2 controller from `layer1_vs_layer2_arena.py`. Zero perimeter reach
    beyond R_body = 0.45, lean metabolic rate, low hydrodynamic drag.
  - Agent L3 (`TerritorialBubble` — Extended Perimeter): Same locked StackedCX
    core stacked beneath two 16-sector double-well perimeter rings at
    R_bubble = 1.65 (inward Dragging/Cupping of mobile nutrients + outward
    Pushing/Blocking of rival scavengers and drifting toxin boluses), obeying
    strict Newton's 3rd Law reaction forces on the agent body and paying
    continuous metabolic maintenance + hydrodynamic skirt drag.

STRICT ANTI-CHEAT INVARIANT:
  - Pure continuous RK4 ODEs; ZERO `if/else` or `min/max` inside controllers.
  - ONE single locked parameter set across all 3 ecological regimes (20 seeds each).
"""

import math
import random
from layer1_vs_layer2_arena import (
    N_SEC, COS_PHI, SIN_PHI, R_BODY, MASS, DRAG_V, INERTIA, DRAG_W, F_MAX,
    K_EAT, C_BASAL, C_MOVE, K_TOX_E, K_DMG, sigmoid, StackedCentralComplex,
)

R_BUBBLE = 1.65
TAU_BUB = 0.16
C_BUB_MAINT = 0.0115   # Continuous metabolic cost of maintaining R_bubble matrix/field
C_BUB_WORK = 0.0065    # Active mechanical work cost of perimeter pushing & cupping
DRAG_SKIRT = 0.58      # Extra hydrodynamic drag from extended capture skirt


class SkinOnlyStackedCX:
    """Locked Layer-2 StackedCX interacting strictly at R_body = 0.45."""
    name = "L2: StackedCX (SkinOnly)"
    has_bubble = False

    def __init__(self):
        self.core = StackedCentralComplex()

    def init_state(self):
        return self.core.init_state()

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, _nbub, _hbub):
        d_core, pores, drive = self.core.deriv_and_act(ctrl, s_food, s_tox, omega, energy)
        zeros = [0.0] * N_SEC
        return d_core, pores, drive, zeros, zeros, 0.0


class TerritorialBubbleAgent:
    """
    Layer-3 Territorial Bubble stacked over locked Layer-2 StackedCX:
      - 16 bistable cupping/dragging sectors q_cup at R_bubble = 1.65
      - 16 bistable defense/blocking sectors q_def at R_bubble = 1.65
    """
    name = "L3: TerritorialBubble"
    has_bubble = True

    def __init__(self):
        self.core = StackedCentralComplex()

    def init_state(self):
        # 32 core states + 16 bistable cup states + 16 bistable defense states
        return self.core.init_state() + [-1.0] * N_SEC + [-1.0] * N_SEC

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy, n_bub, h_bub):
        core_st = ctrl[0:2 * N_SEC]
        q_cup = ctrl[2 * N_SEC:3 * N_SEC]
        q_def = ctrl[3 * N_SEC:4 * N_SEC]

        d_core, pores, drive = self.core.deriv_and_act(core_st, s_food, s_tox, omega, energy)

        # Double-well perimeter latches at R_bubble: self-returning (-0.50 < -F_crit) on
        # sectors facing away from the resource so opposite sectors don't co-saturate!
        dq_cup = [((q_cup[i] - q_cup[i] ** 3) - 0.50 + 1.55 * n_bub[i]) / TAU_BUB
                  for i in range(N_SEC)]
        dq_def = [((q_def[i] - q_def[i] ** 3) - 0.48 + 1.65 * h_bub[i]) / TAU_BUB
                  for i in range(N_SEC)]

        # Smooth homeostatic valuation of perimeter exertion
        val_bub = 0.45 + 0.55 * sigmoid(8.0 * (0.90 - energy))
        a_cup = [val_bub * sigmoid(5.0 * q_cup[i]) for i in range(N_SEC)]
        a_def = [val_bub * sigmoid(5.0 * q_def[i]) for i in range(N_SEC)]

        # Territorial station-keeping: holding a resource inside the bubble dampens
        # ballistic L2 wander and centers the body onto the captured resource pocket.
        mean_cup = sum(a_cup) / N_SEC
        cruise_gate = 1.0 - 0.82 * mean_cup
        drive_l3 = [cruise_gate * drive[i] + 3.4 * a_cup[i] for i in range(N_SEC)]

        act_load = sum(a_cup[i] ** 2 + a_def[i] ** 2 for i in range(N_SEC)) / N_SEC
        e_cost_bub = C_BUB_MAINT + C_BUB_WORK * act_load
        return d_core + dq_cup + dq_def, pores, drive_l3, a_cup, a_def, e_cost_bub


def setup_regime(regime_key, rng):
    """
    Returns initial dynamic world entities:
      e0: initial agent energy
      pockets: list of dicts {x, y, amp, mobile, anchor_x, anchor_y, vx0, vy0, repl, t_peak, t_wid}
      rivals:  list of (rx, ry) initial positions
      boluses: list of (zx, zy, vzx, vzy, amp)
    """
    if regime_key == "3A_shear_plume":
        # Fast shear plume (vy0 = -1.38 > bare swim speed 1.18): pockets wash past bare skin unless cupped/dragged
        e0 = 0.36
        pockets = [
            {"x": 2.1, "y": +2.6 + rng.uniform(-0.2, 0.2), "amp": 1.15, "mobile": 1.0,
             "ax": 0.0, "ay": 0.0, "vx0": -0.05, "vy0": -1.38, "repl": 0.0, "tp": 0.0, "tw": 0.0},
            {"x": 2.9, "y": +6.4 + rng.uniform(-0.2, 0.2), "amp": 1.15, "mobile": 1.0,
             "ax": 0.0, "ay": 0.0, "vx0": -0.05, "vy0": -1.38, "repl": 0.0, "tp": 0.0, "tw": 0.0},
            {"x": 2.5, "y": +10.2 + rng.uniform(-0.2, 0.2), "amp": 1.15, "mobile": 1.0,
             "ax": 0.0, "ay": 0.0, "vx0": -0.05, "vy0": -1.38, "repl": 0.0, "tp": 0.0, "tw": 0.0},
        ]
        return e0, pockets, [], []

    if regime_key == "3B_contested_patch":
        # Sustained upwelling rich spring (amp=2.10 at x=2.0) invaded by 2 greedy scavengers + drifting toxin boluses
        e0 = 0.36
        pockets = [
            {"x": 2.0, "y": 0.0, "amp": 2.10, "mobile": 0.0,
             "ax": 2.0, "ay": 0.0, "vx0": 0.0, "vy0": 0.0, "repl": 0.55, "tp": 0.0, "tw": 0.0},
        ]
        rivals = [
            (4.3, +1.5 + rng.uniform(-0.20, 0.20)),
            (0.3 + rng.uniform(-0.20, 0.20), -2.4),
        ]
        boluses = [
            (2.05 + rng.uniform(-0.10, 0.10), +2.6, 0.00, -0.28, 1.65),
            (4.20, -0.75 + rng.uniform(-0.10, 0.10), -0.30, +0.12, 1.65),
            (1.85 + rng.uniform(-0.10, 0.10), -2.8, +0.03, +0.30, 1.65),
        ]
        return e0, pockets, rivals, boluses

    if regime_key == "3C_ephemeral_scattered":
        # Scattered, immobile, short-lived modest droplets with zero competition (Economic Defendability control)
        e0 = 0.48
        coords = [
            (2.3, +1.3, 2.0),
            (4.4, -1.4, 4.6),
            (1.7, -2.9, 7.2),
            (4.9, +2.1, 9.8),
            (-1.2, +1.8, 12.2),
            (2.8, +3.1, 14.3),
        ]
        pockets = [
            {"x": cx + rng.uniform(-0.15, 0.15), "y": cy + rng.uniform(-0.15, 0.15),
             "amp": 0.72, "mobile": 0.0, "ax": cx, "ay": cy, "vx0": 0.0, "vy0": 0.0,
             "repl": 0.0, "tp": tp, "tw": 2.15}
            for cx, cy, tp in coords
        ]
        return e0, pockets, [], []

    raise ValueError(regime_key)


def run_regime_trial(agent, regime_key, seed, t_max=16.0, dt=0.035):
    key_id = sum((idx + 1) * ord(ch) for idx, ch in enumerate(regime_key))
    rng = random.Random(40000 + key_id + seed * 53)
    e0, p_defs, r_defs, b_defs = setup_regime(regime_key, rng)

    ph_f = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]
    ph_t = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(N_SEC)]

    n_p = len(p_defs)
    n_r = len(r_defs)
    n_b = len(b_defs)

    # State layout:
    #   [0..9) : agent [bx, by, vx, vy, th, om, en, dmg, harvested_gross]
    #   pockets: n_p * 3 [px, py, p_amp]
    #   rivals : n_r * 4 [rx, ry, rvx, rvy]
    #   boluses: n_b * 4 [zx, zy, vzx, vzy]
    #   ctrl   : len(agent.init_state())
    st0 = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, e0, 0.0, 0.0]
    for p in p_defs:
        st0 += [p["x"], p["y"], p["amp"]]
    for rx, ry in r_defs:
        st0 += [rx, ry, 0.0, 0.0]
    for zx, zy, vzx, vzy, _bamp in b_defs:
        st0 += [zx, zy, vzx, vzy]
    idx_ctrl = len(st0)
    st0 += agent.init_state()

    idx_p0 = 9
    idx_r0 = idx_p0 + 3 * n_p
    idx_b0 = idx_r0 + 4 * n_r

    def world_ode(st, t):
        bx, by, vx, vy, th, om, en, _dmg, _harv = st[0:9]
        ct, st_sin = math.cos(th), math.sin(th)

        # Unpack pockets with optional ephemeral bloom envelope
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
            sx = bx + R_BODY * nx
            sy = by + R_BODY * ny
            ubx = bx + R_BUBBLE * nx
            uby = by + R_BUBBLE * ny

            sf = 0.0
            nc = 0.0
            nb = 0.0
            for px_k, py_k, eff_amp, _raw_a in pockets_now:
                dx, dy = px_k - sx, py_k - sy
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                sf += (eff_amp / (1.0 + r2 / 22.0)) * inc
                nc += (eff_amp / 1.15) * math.exp(-r2 / (1.05 ** 2))

                # Interior resource-bubble directional vector (1 toward pocket, 0 away)
                cdx, cdy = px_k - bx, py_k - by
                cr = math.sqrt(cdx * cdx + cdy * cdy + 0.0025)
                in_disk = sigmoid(4.0 * (R_BUBBLE - cr))
                align = 0.5 * (1.0 + (nx * cdx + ny * cdy) / cr)
                nb += eff_amp * in_disk * align

            tc = 0.0
            stx = 0.0
            hb = 0.0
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
            n_cont[i] = nc
            t_cont[i] = tc
            n_bub[i] = nb
            h_bub[i] = hb

        d_ctrl, pores, drive, a_cup, a_def, e_cost_bub = agent.deriv_and_act(
            ctrl, s_food, s_tox, om, en, n_bub, h_bub
        )

        # Agent body locomotion thrust
        dx_thr = 0.0
        dy_thr = 0.0
        for i in range(N_SEC):
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            dx_thr += drive[i] * nx
            dy_thr += drive[i] * ny

        n_scale = F_MAX / math.sqrt(1.0 + dx_thr * dx_thr + dy_thr * dy_thr)
        fx_agent = dx_thr * n_scale
        fy_agent = dy_thr * n_scale

        # Layer-3 Bubble Perimeter Forces + Strict Newton's 3rd Law Reaction on Agent
        fx_react = 0.0
        fy_react = 0.0
        mean_cup = sum(a_cup) / N_SEC

        d_pockets = []
        for k in range(n_p):
            px_k, py_k, eff_amp, raw_amp = pockets_now[k]
            pd = p_defs[k]
            mob = pd["mobile"]

            # Dragging & inward cupping of mobile nutrient pockets inside R_bubble
            ddx, ddy = px_k - bx, py_k - by
            dist = math.sqrt(ddx * ddx + ddy * ddy + 0.01)
            in_bub = sigmoid(4.0 * (R_BUBBLE - dist))
            # Pocket nominal drift velocity
            pvx = mob * pd["vx0"]
            pvy = mob * pd["vy0"]

            f_drag_x = 4.2 * mean_cup * in_bub * (vx - pvx)
            f_drag_y = 4.2 * mean_cup * in_bub * (vy - pvy)
            f_cup_x = -2.8 * mean_cup * in_bub * (ddx / dist) * math.tanh(dist)
            f_cup_y = -2.8 * mean_cup * in_bub * (ddy / dist) * math.tanh(dist)

            # Mobile pockets move with fluid + bubble drag/cup; anchored springs (mob=0) stay fixed
            # while Newton's 3rd law tether tension (-f_cup) anchors the resident onto the patch!
            dpx = mob * (pvx + (f_drag_x + f_cup_x) / 1.1)
            dpy = mob * (pvy + (f_drag_y + f_cup_y) / 1.1)
            fx_react -= (0.28 * mob * f_drag_x + 0.85 * f_cup_x)
            fy_react -= (0.28 * mob * f_drag_y + 0.85 * f_cup_y)

            # Depletion by focal agent open-pore uptake + rival body-contact theft (r <= 0.55) + replenishment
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

        # Rival scavenger ODEs (saturated chemotaxis <= 1.45 < F_MAX=2.6 + L3 perimeter block)
        d_rivals = []
        for rx, ry, rvx, rvy in rivals_now:
            gx, gy = 0.0, 0.0
            for px_k, py_k, eff_amp, _ra in pockets_now:
                gdx, gdy = px_k - rx, py_k - ry
                gr = math.sqrt(gdx * gdx + gdy * gdy + 0.04)
                gx += 1.8 * eff_amp * (gdx / gr)
                gy += 1.8 * eff_amp * (gdy / gr)
            r_norm = 1.45 / math.sqrt(1.0 + gx * gx + gy * gy)
            rfx, rfy = gx * r_norm, gy * r_norm

            # Outward Pushing/Blocking at R_bubble (< F_MAX so defender can brace/Resist!)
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

        # Drifting toxin boluses ODEs (ambient drift + deflection by L3 perimeter wall)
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
        "damage": state[7],
        "harvested": state[8],
    }


def main():
    agents = [SkinOnlyStackedCX(), TerritorialBubbleAgent()]
    regimes = [
        ("3A_shear_plume",         "Regime 3A: Shear Plume (Dragging & Cupping Drifting Nutrient Pockets)"),
        ("3B_contested_patch",     "Regime 3B: Contested Rich Patch (Blocking Rival Scavenger & Toxin Boluses)"),
        ("3C_ephemeral_scattered", "Regime 3C: Abundant & Ephemeral Droplets (Economic Defendability Control)"),
    ]
    n_seeds = 20
    print("EXPERIMENT 3: LAYER 2 (SKIN-ONLY) vs. LAYER 3 (TERRITORIAL RESOURCE BUBBLE)\n")
    for r_key, r_title in regimes:
        print(f"=== {r_title} ===")
        print(f"  {'Agent':<26} | {'Survive':>8} | {'Harvested':>10} | {'Mean Dmg':>8} | {'Net End E':>9}")
        print("  " + "-" * 72)
        for ag in agents:
            res = [run_regime_trial(ag, r_key, s) for s in range(n_seeds)]
            surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
            harv = sum(r["harvested"] for r in res) / n_seeds
            dmg = sum(r["damage"] for r in res) / n_seeds
            end_e = sum(r["end_energy"] for r in res) / n_seeds
            print(f"  {ag.name:<26} | {surv:6.1f}%  | {harv:10.3f} | {dmg:8.3f} | {end_e:9.3f}")
        print()


if __name__ == "__main__":
    main()
