"""
Experiment 2: Layer 1 vs. Layer 2 Continuous Biophysics Arena
=============================================================
Empirically tests Open Questions 4 & 5:
  - Q5 Hysteresis Ablation: LinearMembrane (Agent A) vs. HystereticMembrane (Agent B)
  - Q4 Local Tug-of-War Breakdown: HystereticMembrane (Layer 1) vs. CentralComplex (Layer 2)

STRICT ANTI-CHEAT / CONTINUOUS PHYSICS INVARIANT:
  1. Inside all four agent controllers (`LinearMembrane`, `HystereticMembrane`,
     `CentralComplex`, `StackedCentralComplex`), there are ZERO `if/else`
     branches, `min/max` clamps, discrete flags, or target-picking heuristics—
     only smooth continuous ODEs integrated via 4th-order Runge-Kutta (RK4).
  2. Each agent uses ONE single fixed parameter set across all 4 arenas (5 conditions).
"""

import math
import random

N_SEC = 16
D_PHI = 2.0 * math.pi / N_SEC
PHI = [i * D_PHI for i in range(N_SEC)]
COS_PHI = [math.cos(p) for p in PHI]
SIN_PHI = [math.sin(p) for p in PHI]

# Shared physical body constants (identical across Agents A, B, and C)
R_BODY = 0.45
MASS = 1.0
DRAG_V = 2.2
INERTIA = 0.5
DRAG_W = 2.5
F_MAX = 2.6

# Shared metabolic & damage rates (identical across Agents A, B, and C)
K_EAT = 1.35
C_BASAL = 0.019
C_MOVE = 0.0025
K_TOX_E = 0.22
K_DMG = 0.62


def sigmoid(z):
    # Overflow-safe smooth logistic function without branching via tanh identity:
    # 1 / (1 + exp(-z)) == 0.5 * (1 + tanh(0.5 * z))
    return 0.5 * (1.0 + math.tanh(0.5 * z))


# Shared pore-shield parameters (matched midpoint threshold across A, B, C)
TAU_P = 0.12
BETA_P = 6.0
B_SHIELD = -0.16
ALPHA_TOX_P = 1.15
ALPHA_CLR_P = 0.75
K_LIN_P = 0.65  # Matched linear stiffness so midpoint m=0 occurs at S_tox ~= 0.54


class LinearMembrane:
    """Agent A (Ablation Control): Linear viscoelastic receptors + linear pores."""
    name = "A: LinearMembrane"

    def init_state(self):
        # 16 pore states m_i (rest -1) + 16 food receptor states u_f + 16 tox receptor states u_t
        return [-1.0] * N_SEC + [0.0] * N_SEC + [0.0] * N_SEC

    def deriv_and_act(self, ctrl, s_food, s_tox, _omega, _energy):
        m = ctrl[0:N_SEC]
        uf = ctrl[N_SEC:2 * N_SEC]
        ut = ctrl[2 * N_SEC:3 * N_SEC]

        dm = [(-K_LIN_P * (m[i] + 1.0) + ALPHA_TOX_P * s_tox[i] - ALPHA_CLR_P * s_food[i]) / TAU_P
              for i in range(N_SEC)]
        duf = [(-uf[i] + 1.6 * s_food[i]) / 0.15 for i in range(N_SEC)]
        dut = [(-ut[i] + 2.3 * s_tox[i]) / 0.15 for i in range(N_SEC)]

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        drive = [1.8 * uf[i] - 2.4 * ut[i] for i in range(N_SEC)]
        return dm + duf + dut, pores, drive


class HystereticMembrane:
    """Agent B (Layer 1): Quartic double-well bistable pores + local hysteretic traction."""
    name = "B: HystereticMembrane"

    def init_state(self):
        # 16 bistable pore shields m_i (rest -1) + 16 bistable traction domains c_i (rest -1)
        return [-1.0] * N_SEC + [-1.0] * N_SEC

    def deriv_and_act(self, ctrl, s_food, s_tox, _omega, _energy):
        m = ctrl[0:N_SEC]
        c = ctrl[N_SEC:2 * N_SEC]

        dm = [((m[i] - m[i] ** 3) + B_SHIELD + ALPHA_TOX_P * s_tox[i] - ALPHA_CLR_P * s_food[i]) / TAU_P
              for i in range(N_SEC)]
        dc = [((c[i] - c[i] ** 3) - 0.22 + 1.55 * s_food[i] - 1.95 * s_tox[i]) / 0.12
              for i in range(N_SEC)]

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        drive = [2.2 * sigmoid(5.0 * c[i]) - 3.6 * s_tox[i] for i in range(N_SEC)]
        return dm + dc, pores, drive


# Precompute narrow Mexican-hat ring-attractor connectivity W_ij for Agent C
SIGMA_W = 0.45
J_EXC = 20.0
J_INH = 10.0
W_RING = [
    [
        (J_EXC * math.exp((math.cos(PHI[i] - PHI[j]) - 1.0) / (SIGMA_W ** 2)) - J_INH) / N_SEC
        for j in range(N_SEC)
    ]
    for i in range(N_SEC)
]


class CentralComplex:
    """Agent C (Layer 2): Bistable pores + 16-node heading ring attractor + scalar valence."""
    name = "C: CentralComplex"

    def init_state(self):
        # 16 Layer-1 bistable pore shields m_i + 16 Central-Complex ring neurons r_i
        return [-1.0] * N_SEC + [0.02] * N_SEC

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy):
        m = ctrl[0:N_SEC]
        r = ctrl[N_SEC:2 * N_SEC]

        # Layer 1 bistable pore-shield ODEs (identical to Agent B)
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + ALPHA_TOX_P * s_tox[i] - ALPHA_CLR_P * s_food[i]) / TAU_P
              for i in range(N_SEC)]

        # Pillar 2: Smooth starvation-modulated common-currency valence weights
        w_food = 0.75 + 3.40 * sigmoid(9.0 * (0.42 - energy))
        w_tox = 2.35

        # Pillar 1 + Action Bottleneck: Mexican-hat ring attractor with -omega angular advection
        dr = []
        tau_r = 0.32
        for i in range(N_SEC):
            rec = sum(W_RING[i][j] * r[j] for j in range(N_SEC))
            val_in = w_food * s_food[i] - w_tox * s_tox[i]
            advect = (omega / (2.0 * D_PHI)) * (r[(i + 1) % N_SEC] - r[(i - 1) % N_SEC])
            dr.append((-r[i] + sigmoid(5.0 * (rec - 0.45 + val_in))) / tau_r + advect)

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        drive = [2.6 * r[i] for i in range(N_SEC)]
        return dm + dr, pores, drive


class StackedCentralComplex:
    """
    Agent D (Experiment 2B — Complete Stacked L0+L1+L2 Architecture):
      - Layer 0/1: Bistable hysteretic pore shields + parallel peripheral toxin recoil
      - Layer 2 (EB Compass): 16-node Mexican-hat heading ring with -omega advection
      - Layer 2 (FB/PFL Vigor Gate): Smooth heading-projected valence gate decoupling
        target direction ('where') from approach vigor ('whether / how hard').
    """
    name = "D: StackedCX (Vigor+L1)"

    def init_state(self):
        return [-1.0] * N_SEC + [0.02] * N_SEC

    def deriv_and_act(self, ctrl, s_food, s_tox, omega, energy):
        m = ctrl[0:N_SEC]
        r = ctrl[N_SEC:2 * N_SEC]

        # Layer 1 bistable pore-shield SR-latch with homeostatic satiation:
        # Once full (E >= 0.90), descending satiation actively snaps feeding pores
        # closed (`sat_close` > F_crit) instead of leaving open latches soaking in ripples.
        pore_hunger = sigmoid(12.0 * (0.82 - energy))
        sat_close = 0.75 * sigmoid(15.0 * (energy - 0.90))
        dm = [((m[i] - m[i] ** 3) + B_SHIELD + sat_close + ALPHA_TOX_P * s_tox[i] - ALPHA_CLR_P * pore_hunger * s_food[i]) / TAU_P
              for i in range(N_SEC)]

        # Smooth starvation-modulated common-currency weights (dNPF-like hunger modulation:
        # starvation boosts food valence while gating down peripheral aversion)
        starve_mod = sigmoid(10.0 * (0.38 - energy))
        w_food = 0.75 + 3.60 * starve_mod
        w_tox_ring = 2.35
        w_recoil = 3.80 * (1.0 - 0.75 * starve_mod)

        # Ellipsoid Body (EB) 16-node heading ring attractor with -omega advection
        dr = []
        tau_r = 0.32
        for i in range(N_SEC):
            rec = sum(W_RING[i][j] * r[j] for j in range(N_SEC))
            val_in = w_food * s_food[i] - w_tox_ring * s_tox[i]
            advect = (omega / (2.0 * D_PHI)) * (r[(i + 1) % N_SEC] - r[(i - 1) % N_SEC])
            dr.append((-r[i] + sigmoid(5.0 * (rec - 0.45 + val_in))) / tau_r + advect)

        # Fan-Shaped Body (FB / PFL) scalar vigor gate along attended heading bump
        r_sum = 0.25 + sum(r)
        att_food = sum(r[i] * s_food[i] for i in range(N_SEC)) / r_sum
        att_tox = sum(r[i] * s_tox[i] for i in range(N_SEC)) / r_sum
        g_vigor = sigmoid(6.0 * (0.28 + w_food * att_food - 2.45 * att_tox))

        pores = [sigmoid(-BETA_P * m[i]) for i in range(N_SEC)]
        # Top-down vigor-gated compass drive stacked over dNPF-modulated Layer-1 recoil
        drive = [2.6 * g_vigor * r[i] - w_recoil * s_tox[i] for i in range(N_SEC)]
        return dm + dr, pores, drive


# ==============================================================================
# Arena Physics World & Multi-Seed Benchmark Harness
# ==============================================================================

def make_arena(arena_key):
    """Returns (e0, foods, arena_fn) defining continuous spatial/temporal fields."""
    if arena_key == "0_noisy_baseline":
        foods = [(6.0, 0.0)]
        e0 = 0.55

        def fields(x, y, t):
            # Continuous flickering sub-critical ripples + sharp wave front + lingering wake
            rip = 0.35 * 0.25 * (1.0 + math.sin(1.7 * x + 4.5 * t)) * (1.0 + math.cos(1.5 * y - 3.8 * t))
            front = 0.95 * math.exp(-((t - 2.4) / 0.42) ** 2)
            wake = 0.43 * sigmoid(6.0 * (t - 2.4)) * sigmoid(6.0 * (6.0 - t))
            lat = math.exp(-((y - 0.35) / 2.2) ** 2)
            tox_c = rip + (front + wake) * lat
            return 1.0, tox_c, [], (0.0, 0.0, 0.0)

        return e0, foods, fields

    if arena_key == "1_symmetric_fork":
        d = 6.0 / math.sqrt(2.0)
        foods = [(d, +d), (d, -d)]
        e0 = 0.55
        haz = [(2.85, 0.0, 2.5, 1.15)]  # (hx, hy, amplitude, radius)

        def fields(_x, _y, _t):
            return 1.0, 0.0, haz, (0.0, 0.0, 0.0)

        return e0, foods, fields

    if arena_key == "2_occlusion_swirl":
        foods = [(5.8, 0.7)]
        e0 = 0.40

        def fields(_x, _y, t):
            # Blackout curtain across t in [1.8, 9.8], smooth rotational swirl in [2.2, 6.2]
            occ = 1.0 - 0.985 * sigmoid(8.0 * (t - 1.8)) * sigmoid(8.0 * (9.8 - t))
            swirl_win = sigmoid(6.0 * (t - 2.2)) * sigmoid(6.0 * (6.2 - t))
            torque = 1.45 * swirl_win
            fx = -0.16 * sigmoid(6.0 * (t - 1.8)) * sigmoid(6.0 * (9.8 - t))
            fy = -0.20 * sigmoid(6.0 * (t - 1.8)) * sigmoid(6.0 * (9.8 - t))
            return occ, 0.0, [], (fx, fy, torque)

        return e0, foods, fields

    if arena_key in ("3A_barrier_fed", "3B_barrier_starving"):
        foods = [(5.5, 0.0)]
        e0 = 0.85 if arena_key == "3A_barrier_fed" else 0.20

        def fields(x, _y, _t):
            # Mild vertical toxin band centered at x = 2.5
            band = 0.76 * math.exp(-((x - 2.5) / 0.65) ** 2)
            return 1.0, band, [], (0.0, 0.0, 0.0)

        return e0, foods, fields

    raise ValueError(arena_key)


def run_trial(agent, arena_key, seed, t_max=16.0, dt=0.03):
    e0, foods, fields_fn = make_arena(arena_key)
    key_id = sum((idx + 1) * ord(ch) for idx, ch in enumerate(arena_key))
    rng = random.Random(10000 + key_id + seed * 37)

    # Pre-sample smooth band-limited sensor noise phases per sector so RK4 substeps see C^inf time functions
    ph_f = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(3)] for _ in range(N_SEC)]
    ph_t = [[rng.uniform(0.0, 2.0 * math.pi) for _ in range(3)] for _ in range(N_SEC)]

    # Body state: [X, Y, Vx, Vy, theta, omega, E, D] + controller state
    body0 = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, e0, 0.0]
    state = body0 + agent.init_state()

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
            # World unit normal n_i(theta) = R(theta) * [cos(phi_i), sin(phi_i)]
            nx = ct * COS_PHI[i] - st_sin * SIN_PHI[i]
            ny = st_sin * COS_PHI[i] + ct * SIN_PHI[i]
            px = bx + R_BODY * nx
            py = by + R_BODY * ny

            _, amb_tox, _, _ = fields_fn(px, py, t)

            # Food sensing (occludable distal directional flux) & contact nutrient pool
            sf = 0.0
            nc = 0.0
            for qx, qy in foods:
                dx, dy = qx - px, qy - py
                r2 = dx * dx + dy * dy
                r = math.sqrt(r2 + 0.0025)
                inc = 0.5 * (1.0 + (nx * dx + ny * dy) / r)
                sf += (1.15 / (1.0 + r2 / 25.0)) * inc
                nc += math.exp(-r2 / (1.15 ** 2))

            # Point/core hazards + ambient wave/band toxin
            tc = amb_tox
            stx = amb_tox
            # Directional gradient preview for spatial barrier/cores across membrane thickness
            _, amb_ahead, _, _ = fields_fn(px + 0.45 * nx, py + 0.45 * ny, t)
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

        # Convert 16-sector drive profile to 2D world thrust via identical smooth saturation
        dx_thrust = 0.0
        dy_thrust = 0.0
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

        # Pore-gated nutrient absorption and toxin entry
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
        # RK4 step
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


def main():
    agents = [LinearMembrane(), HystereticMembrane(), CentralComplex(), StackedCentralComplex()]
    arenas = [
        ("0_noisy_baseline",    "Arena 0: Noisy Foraging + Transient Wave (Q5 Hysteresis Ablation)"),
        ("1_symmetric_fork",    "Arena 1: Symmetric +/-45 deg Fork + 0 deg Hazard (Deadlock Trap)"),
        ("2_occlusion_swirl",   "Arena 2: 8s Sensory Blackout + 130 deg Swirl (Persistence Trap)"),
        ("3A_barrier_fed",      "Arena 3A: Mild Toxin Band — Well-Fed (E0=0.85, Conserve/Avoid)"),
        ("3B_barrier_starving", "Arena 3B: Mild Toxin Band — Starving (E0=0.20, Must Cross)"),
    ]
    n_seeds = 20

    print(f"Running {len(arenas)} arena conditions x {len(agents)} agents x {n_seeds} seeds (pure RK4)...\n")
    for a_key, a_title in arenas:
        print(f"=== {a_title} ===")
        print(f"  {'Agent':<24} | {'Survive':>8} | {'Food%':>7} | {'Mean Dmg':>8} | {'End E':>7} | {'Time-to-Goal':>12}")
        print("  " + "-" * 80)
        for ag in agents:
            res = [run_trial(ag, a_key, s) for s in range(n_seeds)]
            surv = 100.0 * sum(1 for r in res if r["alive"]) / n_seeds
            food = 100.0 * sum(1 for r in res if r["reached"]) / n_seeds
            dmg = sum(r["damage"] for r in res) / n_seeds
            end_e = sum(r["energy"] for r in res) / n_seeds
            times = [r["goal_time"] for r in res if r["reached"]]
            t_str = f"{sum(times) / len(times):6.2f} s" if times else "    --  "
            print(f"  {ag.name:<24} | {surv:6.1f}%  | {food:5.1f}%  | {dmg:8.3f} | {end_e:7.3f} | {t_str:>12}")
        print()


if __name__ == "__main__":
    main()
