# suzanne_simulation_model

Code and data for the ALESS paper on the center of gravity of the Suzanne paper airplane.

The repository has two parts:

1. **Fitting** (`fitting/`): finds the lift coefficient C_L and drag coefficient C_D of the
   Suzanne from its trajectory measured with Tracker, using a point-mass model of gliding flight
   and the least squares method.
2. **Simulation** (`aerosandbox/`): rebuilds the Suzanne wing in AeroSandbox and calculates the
   trimmed lift-to-drag ratio and static margin as the center of gravity is moved.

## Contents

| Path | What it does |
|---|---|
| `data/suzanne_catapult_data.txt` | Tracker export of the catapult flight (t, x, y, v_x, v_y in s, m, m/s) |
| `fitting/fit_coefficients.py` | Fits C_L and C_D to the trajectory (Eq. 1.1 to 1.6 in the paper) |
| `fitting/plot_tracker_data.py` | Plots position and velocity against time (Figure 2) |
| `aerosandbox/suzanne_model.py` | Wing geometry of the Suzanne, scaled to the airplane used in the experiment |
| `aerosandbox/cg_sweep.py` | Trim, lift-to-drag ratio, neutral point and static margin against the center of gravity (Figures 3 and 4, Tables 3 and 4) |
| `figures/` | Figures made by the scripts |

## Setup

```
pip install -r requirements.txt
```

The results in the paper were obtained with Python 3.13, AeroSandbox 4.2.10 and NeuralFoil 0.3.3.

## Usage

### 1. Lift and drag coefficients from the experiment

```
cd fitting
python fit_coefficients.py ../data/suzanne_catapult_data.txt --t0 0.35 --t1 0.85 \
    --mass 4.00e-3 --area 155.5e-4 --rho 1.197 --plot ../figures/fit_catapult.png
```

Output:

```
fitting period : 0.367-0.833 s (15 data points)
CL             : 0.094
CD             : 0.058
CL/CD          : 1.63
RMS error      : 0.50 cm
```

The model assumes that C_L and C_D stay constant during the fitting period. The initial velocity
is taken from the first data points and adjusted together with C_L and C_D.

### 2. Center-of-gravity sweep in AeroSandbox

```
cd aerosandbox
python cg_sweep.py --start 60 --stop 85 --step 0.5 --measured 75 --plot
```

For each center-of-gravity position (mm from the nose), the angle of attack at which the pitching
moment about the center of gravity is zero is found with `asb.Opti`, and the aerodynamic
coefficients are calculated with `asb.AeroBuildup`. The neutral point comes from the stability
derivatives at the trimmed angle of attack, and the static margin is

    static margin = (x_np - x_cg) / mean aerodynamic chord.

The total mass is kept constant (an idealized shift of the center of gravity). Results at the
measured (75 mm) and optimal centers of gravity:

| | Measured | Optimal |
|---|---|---|
| Center of gravity (mm) | 75.0 | 78.0 |
| Trimmed angle of attack (deg) | 4.5 | 5.9 |
| Static margin (%) | 6.1 | 6.2 |
| Lift-to-drag ratio | 6.36 | 6.75 |

## Model assumptions

- The wing is a thin NACA 0002 section; the keel, folds, staples and bending of the paper are not
  modelled, so the model drag is lower than the measured drag.
- The geometry comes from an STL model of the Suzanne (211 mm x 140 mm) scaled to the airplane
  used in the experiment (194 mm x 133 mm, 4.00 g).

## References

- Sharpe, P. D. (2021) AeroSandbox: A Differentiable Framework for Aircraft Design Optimization. MIT.
- Sharpe, P., and Hansman, R. J. (2025) NeuralFoil: An Airfoil Aerodynamics Analysis Tool Using Physics-Informed Machine Learning.
- APAC Paper Airplane Flying Club, Aichi. How to make the Suzanne.
