import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import lagrange, CubicSpline
import sympy as sp

x = np.array([1, 2, 3, 4, 5, 6], dtype=float)
y = np.array([1, 3, 5, 8, 5, 2], dtype=float)

lag_poly = lagrange(x, y)
coeffs = np.poly1d(lag_poly).coef  # highest-first (used for plotting)

x_sym = sp.symbols('x')
points = list(zip([int(v) for v in x], [int(v) for v in y]))
poly_sym_simpl = sp.expand(sp.interpolate(points, x_sym))

print('Lagrange polynomial (sympy exact):')
print(poly_sym_simpl)

cs = CubicSpline(x, y)
intervals = []
for i in range(len(x) - 1):
    xi = x[i]
    a0, a1, a2, a3 = cs.c[:, i]
    # polynomial on interval [xi, xi+1]: a0 + a1*(t) + a2*(t)**2 + a3*(t)**3 where t = x - xi
    t = sp.symbols('t')
    nz = lambda v: sp.nsimplify(v, rational=True, tolerance=1e-9)
    poly_piece = sp.expand(nz(a0) + nz(a1) * t + nz(a2) * t**2 + nz(a3) * t**3)
    intervals.append((xi, x[i+1], poly_piece))

pieces = []
for xi, xip1, p in intervals:
    t = x_sym - sp.nsimplify(xi, rational=True)
    expr = sp.expand(p.subs({sp.symbols('t'): t}))
    cond = sp.And(x_sym >= xi, x_sym <= xip1)
    pieces.append((expr, cond))

piecewise_expr = sp.Piecewise(*pieces)
print('\nCubicSpline piecewise representation:')
for i, (expr, cond) in enumerate(pieces):
    print(f'Interval {i}: for x in [{intervals[i][0]}, {intervals[i][1]}] ->')
    print(expr)

xx = np.linspace(x.min() - 0.5, x.max() + 0.5, 400)
lag_vals = np.polyval(coeffs, xx)
spline_vals = cs(xx)

plt.figure(figsize=(8, 5))
plt.scatter(x, y, color='black', label='data points')
plt.plot(xx, lag_vals, label='Lagrange', linestyle='--')
plt.plot(xx, spline_vals, label='Cubic Spline', linestyle='-')
plt.legend()
plt.title('Lagrange vs Cubic Spline interpolation')
plt.xlabel('x')
plt.ylabel('y')
plt.grid(True)
plt.tight_layout()
plt.savefig('interpolation_plot.png', dpi=150)
print('\nSaved plot: interpolation_plot.png')
