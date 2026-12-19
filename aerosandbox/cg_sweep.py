"""Trimmed lift-to-drag ratio and static margin against the center of gravity (Figures 3 and 4).

For each center-of-gravity position, the trimmed angle of attack (pitching moment about the
center of gravity = 0) is found with the optimization function of AeroSandbox (asb.Opti), and
the lift, drag, lift-to-drag ratio and neutral point are calculated with the AeroBuildup method.
The total mass is kept constant. The optimal center of gravity (highest trimmed lift-to-drag
ratio with a statically stable trim) is also found directly with asb.Opti.

Usage:
    python cg_sweep.py --start 60 --stop 85 --step 0.5 --measured 75 --out results.csv
"""
import argparse
import csv

import aerosandbox as asb
import numpy as np

from suzanne_model import make_airplane, make_wing

SPEED = 7.0  # flight speed used for the section data (m/s)


def aero_at(x_cg, alpha, wing):
    op = asb.OperatingPoint(velocity=SPEED, alpha=alpha)
    return asb.AeroBuildup(airplane=make_airplane(x_cg, wing), op_point=op).run_with_stability_derivatives(
        alpha=True, beta=False, p=False, q=False, r=False)


def trim(x_cg, wing, guess=4.0):
    opti = asb.Opti()
    alpha = opti.variable(init_guess=guess, lower_bound=-5, upper_bound=15)
    aero = aero_at(x_cg, alpha, wing)
    opti.subject_to(aero["Cm"] == 0)
    sol = opti.solve(verbose=False)
    c = wing.mean_aerodynamic_chord()
    CL, CD, xnp = float(sol(aero["CL"])), float(sol(aero["CD"])), float(sol(aero["x_np"]))
    return dict(x_cg_mm=x_cg * 1e3, alpha_deg=float(sol(alpha)), CL=CL, CD=CD, LD=CL / CD,
                Cma=float(sol(aero["Cma"])), x_np_mm=xnp * 1e3, static_margin_pct=(xnp - x_cg) / c * 100)


def optimum(wing, guess_x=0.078):
    opti = asb.Opti()
    alpha = opti.variable(init_guess=5, lower_bound=-5, upper_bound=15)
    x_cg = opti.variable(init_guess=guess_x, lower_bound=0.05, upper_bound=0.10)
    aero = aero_at(x_cg, alpha, wing)
    opti.subject_to([aero["Cm"] == 0, aero["Cma"] <= 0])  # trimmed and statically stable
    opti.maximize(aero["CL"] / aero["CD"])
    sol = opti.solve(verbose=False)
    x = float(sol(x_cg))
    return trim(x, wing, float(sol(alpha)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=float, default=60.0, help="first center of gravity (mm from the nose)")
    ap.add_argument("--stop", type=float, default=85.0)
    ap.add_argument("--step", type=float, default=0.5)
    ap.add_argument("--measured", type=float, default=75.0, help="measured center of gravity (mm)")
    ap.add_argument("--out", default="cg_sweep_results.csv")
    ap.add_argument("--plot", action="store_true", help="also save the two figures")
    a = ap.parse_args()

    wing = make_wing()
    rows, guess = [], 2.0
    for x_mm in np.arange(a.start, a.stop + 1e-9, a.step):
        r = trim(x_mm / 1e3, wing, guess)
        rows.append(r)
        guess = r["alpha_deg"]
        print(f"{r['x_cg_mm']:5.1f} mm  alpha={r['alpha_deg']:5.2f} deg  CL={r['CL']:.4f}  "
              f"L/D={r['LD']:.2f}  SM={r['static_margin_pct']:.1f}%")
    with open(a.out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader(); wr.writerows(rows)

    meas = trim(a.measured / 1e3, wing)
    best = optimum(wing)
    print("\nmeasured center of gravity:", {k: round(v, 3) for k, v in meas.items()})
    print("optimal center of gravity :", {k: round(v, 3) for k, v in best.items()})

    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        x = np.array([r["x_cg_mm"] for r in rows])
        ld = np.array([r["LD"] for r in rows])
        sm = np.array([r["static_margin_pct"] for r in rows])
        al = np.array([r["alpha_deg"] for r in rows])

        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(x, ld, color="#d95f0e", lw=2); ax.plot(best["x_cg_mm"], best["LD"], "o", color="#d95f0e")
        ax.axvline(a.measured, color="#555", ls="--", lw=1)
        ax.set_xlabel("Center of gravity from the nose (mm)"); ax.set_ylabel("Trimmed lift-to-drag ratio")
        ax.set_title("Trimmed lift-to-drag ratio vs. center of gravity position", fontsize=11)
        ax.spines[["top", "right"]].set_visible(False)
        plt.tight_layout(); plt.savefig("lift_to_drag_vs_cg.png", dpi=200)

        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(x, sm, color="#2c7fb8", lw=2); ax.axhline(0, color="#999", lw=1)
        ax.axvline(a.measured, color="#555", ls="--", lw=1)
        ax.axvline(best["x_cg_mm"], color="#d95f0e", ls=":", lw=1)
        if (al > 8).any():
            ax.axvspan(x[al > 8].min(), x.max(), color="#999", alpha=0.15)
        ax.set_xlabel("Center of gravity from the nose (mm)"); ax.set_ylabel("Static margin (% of mean aerodynamic chord)")
        ax.set_title("Static margin vs. center of gravity position", fontsize=11)
        ax.spines[["top", "right"]].set_visible(False)
        plt.tight_layout(); plt.savefig("static_margin_vs_cg.png", dpi=200)
        print("figures saved: lift_to_drag_vs_cg.png, static_margin_vs_cg.png")


if __name__ == "__main__":
    main()
