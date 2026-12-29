#!/usr/bin/env python3
"""Inlet values for a wedge case and the ignition length to expect.

Prints the inlet velocity vector and mass fractions to enter in 0/, the state
behind the inert oblique shock, and a zero-dimensional ignition length.

The shock is chemically frozen with temperature-dependent heat capacities.
Ignition is a constant-volume adiabatic reactor started from the post-shock
state; the delay is the time of the maximum temperature rise rate.
"""
import argparse
import math
from pathlib import Path

import cantera as ct
import numpy as np
from scipy.optimize import brentq

MECH = Path(__file__).resolve().parent.parent / "mechanism" / "oconaire2004_blastfoam.yaml"


def composition(n2):
    return f"H2:2, O2:1, N2:{n2}"


def sound_speed(gas):
    return math.sqrt(gas.cp_mass / gas.cv_mass * ct.gas_constant / gas.mean_molecular_weight * gas.T)


def oblique_shock(gas, X, T1, p1, speed, wedge_deg):
    """Weak oblique shock. Returns beta [deg], T2, p2, V2, or None if detached."""
    gas.TPX = T1, p1, X
    rho1, h1, a1 = gas.density, gas.enthalpy_mass, sound_speed(gas)
    R = ct.gas_constant / gas.mean_molecular_weight
    theta = math.radians(wedge_deg)

    def normal_shock(un):
        def state(eps):  # eps = rho1 / rho2
            p2 = p1 + rho1 * un**2 * (1.0 - eps)
            return p2 * eps / (rho1 * R), p2

        def energy(eps):
            T2, p2 = state(eps)
            gas.TPX = T2, p2, X
            return gas.enthalpy_mass + 0.5 * (un * eps)**2 - h1 - 0.5 * un**2

        eps = brentq(energy, 0.09, 0.75)
        return (eps, *state(eps))

    def turning(beta):
        return math.tan(beta - theta) / math.tan(beta) - normal_shock(speed * math.sin(beta))[0]

    if 1.6 * a1 >= speed:
        return None
    betas = np.linspace(max(theta + 0.02, math.asin(1.6 * a1 / speed)), 1.2, 300)
    vals = [turning(b) for b in betas]
    for k in range(len(betas) - 1):
        if vals[k] * vals[k + 1] < 0.0:
            beta = brentq(turning, betas[k], betas[k + 1])
            eps, T2, p2 = normal_shock(speed * math.sin(beta))
            return math.degrees(beta), T2, p2, speed * math.hypot(math.cos(beta), eps * math.sin(beta))
    return None


def ignition_delay(mech, X, T, p, t_end=1e-3):
    """Ignition delay [s], or None if the gas has not ignited by t_end."""
    gas = ct.Solution(mech)
    gas.TPX = T, p, X
    new_api = tuple(int(v) for v in ct.__version__.split(".")[:2]) >= (3, 2)
    reactor = ct.IdealGasReactor(gas, clone=False) if new_api else ct.IdealGasReactor(gas)
    net = ct.ReactorNet([reactor])
    net.rtol, net.atol = 1e-9, 1e-15
    t, temp = [0.0], [T]
    while net.time < t_end:
        net.step()
        t.append(net.time)
        temp.append(reactor.T)
    return t[int(np.argmax(np.gradient(temp, t)))] if temp[-1] > T + 400.0 else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--wedge", type=float, default=23.0, help="wedge angle [deg] (default: 23)")
    ap.add_argument("--n2", type=float, default=3.76, help="moles of N2 per mole of O2; 0 for pure H2-O2 (default: 3.76)")
    ap.add_argument("--T", type=float, default=300.0, help="inlet temperature [K] (default: 300)")
    ap.add_argument("--p", type=float, default=1e5, help="inlet pressure [Pa] (default: 1e5)")
    flow = ap.add_mutually_exclusive_group()
    flow.add_argument("--mach", type=float, default=8.0, help="inlet Mach number (default: 8)")
    flow.add_argument("--speed", type=float, help="inlet speed [m/s], instead of --mach")
    ap.add_argument("--mech", default=str(MECH), help="Cantera mechanism file")
    args = ap.parse_args()

    X = composition(args.n2)
    gas = ct.Solution(args.mech)
    gas.TPX = args.T, args.p, X
    a1, rho1 = sound_speed(gas), gas.density
    Y = {s: gas[s].Y[0] for s in ("H2", "O2", "N2")}
    speed = args.speed or args.mach * a1
    th = math.radians(args.wedge)

    print(f"Inlet: H2:O2:N2 = 2:1:{args.n2:g}, {args.T:g} K, {args.p:g} Pa, wedge {args.wedge:g} deg")
    print(f"  0/U            ({speed * math.cos(th):.2f} {-speed * math.sin(th):.2f} 0)   {speed:.1f} m/s, Mach {speed / a1:.2f}")
    print("  mass fractions " + ", ".join(f"{s} {v:.4f}" for s, v in Y.items()))
    print(f"  density        {rho1:.3f} kg/m3")
    shock = oblique_shock(gas, X, args.T, args.p, speed, args.wedge)
    if shock is None:
        print("No attached oblique shock.")
        return
    beta, T2, p2, V2 = shock
    print(f"Behind the inert shock: angle {beta:.1f} deg, {T2:.0f} K, {p2 / 1e5:.1f} bar, {V2:.0f} m/s")
    tau = ignition_delay(args.mech, X, T2, p2)
    if tau is None:
        print("Ignition: none within 1 ms")
    else:
        print(f"Ignition: delay {tau * 1e6:.3g} us, length {tau * V2 * 1e3:.3g} mm")


if __name__ == "__main__":
    main()
