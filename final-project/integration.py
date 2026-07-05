import numpy as np
from scipy.integrate import simpson, trapezoid, quad, fixed_quad

def f(x):
    return np.exp(x**2)


def numeric_trapezoid(a, b, n=10000):
    x = np.linspace(a, b, n+1)
    y = f(x)
    return trapezoid(y, x)


def numeric_simpson(a, b, n=10000):
    # simpson requires odd/even spacing; use n even
    x = np.linspace(a, b, n+1)
    y = f(x)
    return simpson(y, x)


def gaussian_quad(a, b, n=50):
    # fixed_quad uses Gauss-Legendre with fixed n
    val, _ = fixed_quad(f, a, b, n=n)
    return val


if __name__ == '__main__':
    a, b = 0.0, 1.0
    # Reference using adaptive quad
    ref, ref_err = quad(f, a, b)

    trap = numeric_trapezoid(a, b, n=20000)
    simp = numeric_simpson(a, b, n=20000)
    gauss = gaussian_quad(a, b, n=50)

    print('Integration of exp(x^2) from 0 to 1:')
    print(f'Reference (scipy.quad): {ref:.12f} (est. err {ref_err:.2e})')
    print(f'Trapezoid (n=20000): {trap:.12f}  | rel diff: {abs(trap-ref)/abs(ref):.2e}')
    print(f'Simpson   (n=20000): {simp:.12f}  | rel diff: {abs(simp-ref)/abs(ref):.2e}')
    print(f'Gauss-Leg (n=50)   : {gauss:.12f}  | rel diff: {abs(gauss-ref)/abs(ref):.2e}')
