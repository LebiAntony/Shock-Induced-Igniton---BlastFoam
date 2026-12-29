#!/usr/bin/env python3
"""Oblique shock over a wedge: theta-beta-M relation, weak branch.

Prints the post-shock state for the wedge angles of the study and, with
--plot, saves the property curves against wedge angle.

The gas is calorically perfect: gamma is evaluated upstream (Cantera, GRI30)
and held constant across the shock.
"""
import argparse
import math
from dataclasses import dataclass
from pathlib import Path

import cantera as ct
import numpy as np
from scipy.optimize import brentq

M1 = 8.0
T1 = 300.0
P1 = ct.one_atm
WEDGES = (26.0, 29.0, 35.0)


@dataclass
class PostShock:
    theta: float     # wedge angle [deg]
    beta: float      # shock angle [deg]
    p_ratio: float
    T_ratio: float
    rho_ratio: float
    M2: float
    T2: float        # [K]
    p2: float        # [Pa]
    V2: float        # [m/s]


def mixture(n2):
    """Cantera composition string for H2:O2:N2 = 2:1:n2."""
    return f"H2:2, O2:1, N2:{n2}"


def upstream(X):
    """Return gamma and specific gas constant [J/kg/K] of the fresh mixture."""
    gas = ct.Solution("gri30.yaml")
    gas.TPX = T1, P1, X
    return gas.cp_mass / gas.cv_mass, ct.gas_constant / gas.mean_molecular_weight


def _residual(beta, theta, M, g):
    num = M**2 * math.sin(beta)**2 - 1.0
    den = M**2 * (g + math.cos(2.0 * beta)) + 2.0
    return math.tan(theta) - 2.0 / math.tan(beta) * num / den


def shock_angle(theta_deg, M, g):
    """Weak-shock angle [deg], or None if the shock is detached."""
    theta = math.radians(theta_deg)
    mach_angle = math.asin(1.0 / M)
    if theta == 0.0:
        return math.degrees(mach_angle)
    betas = np.linspace(mach_angle + 1e-8, 0.5 * math.pi - 1e-8, 2000)
    res = [_residual(b, theta, M, g) for b in betas]
    for k in range(len(betas) - 1):
        if res[k] * res[k + 1] < 0.0:
            return math.degrees(brentq(_residual, betas[k], betas[k + 1], args=(theta, M, g)))
    return None


def post_shock(theta_deg, X, M=M1):
    """Post-shock state for a wedge angle, or None if the shock is detached."""
    g, R = upstream(X)
    beta = shock_angle(theta_deg, M, g)
    if beta is None:
        return None
    Mn = M * math.sin(math.radians(beta))
    p = 1.0 + 2.0 * g / (g + 1.0) * (Mn**2 - 1.0)
    rho = (g + 1.0) * Mn**2 / ((g - 1.0) * Mn**2 + 2.0)
    T = p / rho
    Mn2 = math.sqrt((1.0 + 0.5 * (g - 1.0) * Mn**2) / (g * Mn**2 - 0.5 * (g - 1.0)))
    M2 = Mn2 / math.sin(math.radians(beta - theta_deg))
    T2 = T * T1
    return PostShock(theta_deg, beta, p, T, rho, M2, T2, p * P1, M2 * math.sqrt(g * R * T2))


def plot(X, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    states = [s for s in (post_shock(t, X) for t in np.linspace(0, 45, 181)) if s]
    theta = [s.theta for s in states]
    panels = (("beta", "Shock angle β (°)"), ("p_ratio", "Pressure ratio p₂/p₁"),
              ("T_ratio", "Temperature ratio T₂/T₁"), ("M2", "Downstream Mach number M₂"))
    fig, axes = plt.subplots(2, 2, figsize=(7.5, 5.6), sharex=True, layout="constrained")
    for ax, (name, label) in zip(axes.flat, panels):
        ax.plot(theta, [getattr(s, name) for s in states], color="#1F5A99", lw=1.8)
        for w in WEDGES:
            ax.plot(w, getattr(post_shock(w, X), name), "o", color="#C8501E", ms=5)
        ax.set_ylabel(label)
        ax.grid(alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
    for ax in axes[1]:
        ax.set_xlabel("Wedge angle θ (°)")
    fig.suptitle("Oblique shock at Mach 8 in H₂-air (dots: simulated wedge angles)", fontsize=11)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200)
    print(f"saved {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n2", type=float, default=3.76, help="moles of N2 per mole of O2 (default: 3.76, air)")
    ap.add_argument("--plot", metavar="PNG", help="save the property curves to this file")
    args = ap.parse_args()
    X = mixture(args.n2)
    print(f"Mach {M1:g}, {T1:g} K, 1 atm, H2:O2:N2 = 2:1:{args.n2:g}, gamma = {upstream(X)[0]:.4f}\n")
    print("theta   beta   p2/p1  T2/T1     M2   T2 [K]  p2 [bar]  V2 [m/s]")
    for w in WEDGES:
        s = post_shock(w, X)
        print(f"{w:5.1f}  {s.beta:5.2f}  {s.p_ratio:6.2f}  {s.T_ratio:5.2f}  {s.M2:5.2f}  "
              f"{s.T2:7.0f}  {s.p2 / 1e5:8.1f}  {s.V2:8.0f}")
    if args.plot:
        plot(X, args.plot)


if __name__ == "__main__":
    main()
