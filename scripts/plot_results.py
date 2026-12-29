#!/usr/bin/env python3
"""Redraw the summary figure from the CSV files in data/."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
CFD, REF, THEORY = "#C8501E", "#1F5A99", "#5A5A5A"


def load(name):
    with open(ROOT / "data" / name, newline="") as f:
        rows = list(csv.DictReader(f))
    return {k: [float(r[k]) if r[k] else float("nan") for r in rows] for k in rows[0]}


def main():
    plt.rcParams.update({"font.size": 10, "axes.titlesize": 11, "legend.fontsize": 9,
                         "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.frameon": False,
                         "axes.spines.top": False, "axes.spines.right": False})
    w, n = load("wedge_study.csv"), load("n2_study.csv")
    th = w["wedge_deg"]
    cfd = dict(color=CFD, marker="o", ms=6, lw=1.4)
    ref = dict(color=REF, marker="s", ms=6, lw=1.4, ls="--")
    theory = dict(color=THEORY, marker="^", ms=6, lw=1.4, ls=":")

    fig, ax = plt.subplots(2, 2, figsize=(9, 7), layout="constrained")
    a = ax[0, 0]
    a.plot(th, w["beta_inert_cfd_deg"], label="blastFoam", **cfd)
    a.plot(th, w["beta_inert_analytical_deg"], label="θ-β-M relation", **theory)
    a.set(title="Inert shock angle matches theory within 3 %", ylabel="Shock angle β (°)", ylim=(30, 50))

    a = ax[0, 1]
    a.plot(th, w["L_cfd_mm"], label="blastFoam", **cfd)
    a.plot(th, w["L_li1994_mm"], label="Li et al. (1994)", **ref)
    a.set(title="Induction length shrinks with wedge angle", ylabel="Induction length (mm)", ylim=(0, 2.4))

    a = ax[1, 0]
    a.plot(th, w["beta_reacting_cfd_deg"], label="blastFoam", **cfd)
    a.plot(th, w["beta_reacting_li1994_deg"], label="Li et al. (1994)", **ref)
    a.set(title="Reacting wave angle is below the reference", ylabel="Detonation angle (°)", ylim=(40, 60))

    for a in (ax[0, 0], ax[0, 1], ax[1, 0]):
        a.set_xlabel("Wedge angle θ (°)")
        a.set_xticks([26, 29, 32, 35])

    a = ax[1, 1]
    a.plot(n["n2_moles"], n["beta_cfd_wedge26_deg"], label="blastFoam, 26° wedge", **cfd)
    a.plot(n["n2_moles"], n["beta_li1994_wedge23_deg"], label="Li et al. (1994), 23° wedge", **ref)
    a.set(title="More N₂ lowers the detonation angle", ylabel="Detonation angle (°)",
          xlabel="N₂ moles n in H₂:O₂:N₂ = 2:1:n", ylim=(38, 52))
    a.set_xticks([2, 3, 4, 5, 6, 7])

    for a in ax.flat:
        a.grid(alpha=0.3)
        a.margins(x=0.06)
        a.legend()
    out = ROOT / "figures" / "summary.png"
    fig.savefig(out, dpi=180)
    print(f"saved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
