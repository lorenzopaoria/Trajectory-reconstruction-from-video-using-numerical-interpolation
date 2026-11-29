from numpy.polynomial.chebyshev import chebpts1
from scipy.interpolate import BarycentricInterpolator

def chebyshev(n, grid):
    nodes = chebpts1(n + 1)
    values = 1 / (1 + 25 * nodes**2)
    return BarycentricInterpolator(nodes, values, rng=0)(grid)
