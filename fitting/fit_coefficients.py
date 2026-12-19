"""Fit the lift and drag coefficients (CL, CD) of a paper airplane to a Tracker trajectory.

The airplane is modelled as a point mass that moves in a vertical plane under gravity,
lift and drag (Eq. 1.1 to Eq. 1.6 in the paper):

    m dV/dt      = -D - m g sin(gamma)
    m V dgamma/dt =  L - m g cos(gamma)
    dx/dt = V cos(gamma),  dy/dt = V sin(gamma)
    CL = L / (0.5 rho V^2 S),  CD = D / (0.5 rho V^2 S)

CL and CD are assumed constant during the fitting period. They are found, together with a
small correction to the initial velocity, by the least squares method so that the simulated
positions match the measured positions. The goodness of fit is the root mean square (RMS)
error of the positions.

Usage:
    python fit_coefficients.py ../data/suzanne_catapult_data.txt --t0 0.35 --t1 0.85 \
        --mass 4.00e-3 --area 155.5e-4 --rho 1.197 --plot fit.png
"""
import argparse

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

G = 9.81  # gravitational acceleration (m/s^2)


def load_tracker(path):
    """Read a Tracker text export with columns t, x, y (further columns are ignored)."""
    rows = []
    with open(path) as f:
        for line in f:
            parts = line.split()
            try:
                rows.append([float(v) for v in parts[:3]])
            except ValueError:
                continue  # header lines
    t, x, y = np.array([r for r in rows if len(r) == 3]).T
    if x[-1] < x[0]:  # make the direction of flight positive
        x = -x
    return t, x, y


def rhs(_, s, CL, CD, mass, area, rho):
    """Equations of motion written with the velocity components (vx, vy)."""
    _, _, vx, vy = s
    V = np.hypot(vx, vy)
    k = 0.5 * rho * V * area / mass  # (0.5 rho V^2 S / m) / V
    ax = k * (-CD * vx - CL * vy)
    ay = k * (-CD * vy + CL * vx) - G
    return [vx, vy, ax, ay]


def fit(t, x, y, t0, t1, mass, area, rho):
    w = (t >= t0 - 1e-9) & (t <= t1 + 1e-9)
    tw, xw, yw = t[w], x[w], y[w]
    # initial position and velocity from a quadratic fit to the first five points
    cx = np.polyfit(tw[:5] - tw[0], xw[:5], 2)
    cy = np.polyfit(tw[:5] - tw[0], yw[:5], 2)
    s0 = np.array([cx[2], cy[2], cx[1], cy[1]])

    def simulate(p, t_eval):
        CL, CD, dvx, dvy = p
        sol = solve_ivp(rhs, (tw[0], tw[-1]), [s0[0], s0[1], s0[2] + dvx, s0[3] + dvy],
                        t_eval=t_eval, args=(CL, CD, mass, area, rho), rtol=1e-8, atol=1e-10)
        return sol.y

    def residuals(p):
        y_sim = simulate(p, tw)
        if y_sim.shape[1] != len(tw):
            return np.ones(2 * len(tw))
        return np.concatenate([y_sim[0] - xw, y_sim[1] - yw])

    best = None
    for p0 in ([0.05, 0.05, 0, 0], [0.3, 0.1, 0, 0], [0.8, 0.2, 0, 0]):
        r = least_squares(residuals, p0, bounds=([-1, 1e-3, -2, -2], [3, 3, 2, 2]))
        if best is None or r.cost < best.cost:
            best = r
    CL, CD = best.x[:2]
    rms = np.sqrt(np.mean(best.fun ** 2))
    return dict(CL=CL, CD=CD, LD=CL / CD, rms=rms, n=len(tw), params=best.x,
                simulate=simulate, window=(tw[0], tw[-1]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data")
    ap.add_argument("--t0", type=float, required=True, help="start of the fitting period (s)")
    ap.add_argument("--t1", type=float, required=True, help="end of the fitting period (s)")
    ap.add_argument("--mass", type=float, default=4.00e-3, help="mass (kg)")
    ap.add_argument("--area", type=float, default=155.5e-4, help="wing area (m^2)")
    ap.add_argument("--rho", type=float, default=1.197, help="air density (kg/m^3)")
    ap.add_argument("--plot", help="save a figure of the fit to this file")
    a = ap.parse_args()

    t, x, y = load_tracker(a.data)
    r = fit(t, x, y, a.t0, a.t1, a.mass, a.area, a.rho)
    print(f"fitting period : {r['window'][0]:.3f}-{r['window'][1]:.3f} s ({r['n']} data points)")
    print(f"CL             : {r['CL']:.3f}")
    print(f"CD             : {r['CD']:.3f}")
    print(f"CL/CD          : {r['LD']:.2f}")
    print(f"RMS error      : {r['rms'] * 100:.2f} cm")

    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        tt = np.linspace(*r["window"], 200)
        ys = r["simulate"](r["params"], tt)
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
        ax[0].plot(x, y, "o", ms=3, color="#888", label="Tracker data")
        ax[0].plot(ys[0], ys[1], color="#c0392b", lw=2, label=f"Model fit (CL={r['CL']:.3f}, CD={r['CD']:.3f})")
        ax[0].set_xlabel("x (m)"); ax[0].set_ylabel("y (m)"); ax[0].legend(frameon=False, fontsize=8)
        ax[1].plot(t, y, "o", ms=3, color="#888"); ax[1].plot(tt, ys[1], color="#c0392b", lw=2)
        ax[1].axvspan(*r["window"], color="#3498db", alpha=0.08)
        ax[1].set_xlabel("t (s)"); ax[1].set_ylabel("y (m)")
        for axi in ax:
            axi.spines[["top", "right"]].set_visible(False)
        plt.tight_layout(); plt.savefig(a.plot, dpi=200)
        print(f"figure saved to {a.plot}")


if __name__ == "__main__":
    main()
