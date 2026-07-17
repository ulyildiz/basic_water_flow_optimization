# basic_water_flow_optimization

Homework for **ME 212 – Strength of Materials**, Gebze Technical University: a constrained optimization script that finds the trapezoidal open-channel cross-section that maximizes the hydraulic radius for a fixed flow area, using `scipy.optimize`.

## Problem

For an open channel with a trapezoidal cross-section, defined by:

- `T` — top (water-surface) width
- `h` — water depth
- `θ` — side-wall angle, measured from the horizontal channel bed (`θ = 90°` means vertical walls, i.e. a rectangular channel)

**Maximize** the hydraulic radius `Rh = A / P` (cross-sectional area over wetted perimeter), **subject to**:

- Fixed cross-sectional area: `A = 3 m²`
- `T ≥ 2 m`
- `h ≥ 1 m`
- `θ ≤ 90°`
- A physically valid (non-negative) bottom width

using the geometry:

```
bottom width   b  = T − 2h·tan(90° − θ)
area           A  = h·(b + T) / 2
wetted perim.  P  = b + 2·√(((T − b)/2)² + h²)
hydraulic rad. Rh = A / P
```

## Method

`scipy.optimize.minimize` with the **SLSQP** solver, minimizing `-Rh` (equivalent to maximizing `Rh`) subject to one equality constraint (fixed area) and four inequality constraints (the bounds above, plus a small positive lower bound on the bottom width to keep the trapezoid valid).

`T`, `h`, and `θ` are normalized by their respective limits (`T/2`, `h/1`, `θ/90`) before being handed to the solver and denormalized inside every function — SLSQP converges poorly when variables are on very different scales, so this keeps all three roughly in the same `~0–3` range. The initial guess is `T = 2.0 m`, `h = 1.0 m`, `θ = 70°`.

## Requirements

```bash
pip install numpy scipy matplotlib
```

## Usage

```bash
python water_flow_optimization.py
```

This prints the optimal geometry to the console and opens a two-panel plot: the optimized trapezoid cross-section on the left, and a curve of hydraulic radius vs. top width `T` (at the optimal `h` and `θ`) on the right, with the optimum marked.

> Note: the console output and code comments are in English, but the plot's title and axis labels are in Turkish (*"Optimize Edilmiş Kesit"* = optimized cross-section, *"Üst Genişlik T (m)"* = top width, *"Hidrolik Yarıçap (m)"* = hydraulic radius).

## Example output

```
Optimum T: 3.03933 m
Optimum h: 1.31608 m
Optimum θ: 60.00013 degree
Optimum Bottom Width: 1.51966 m
Optimum Area: 3.00000 m^2
Optimum Wetted Perimeter: 4.55901 m
Max Rh   : 0.65804 m
```

(Numbers above are from an actual run of the script as committed — the solver finds the classic hydraulically-optimal trapezoid shape, a half-hexagon, within the given constraints: note `θ` converges to `60°`, and the bottom width comes out to almost exactly half of `T`.)

## License

[MIT](LICENSE)
