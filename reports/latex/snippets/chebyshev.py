import numpy as np
from src.interpolation import NewtonPolynomial

def chebyshev(n, grid):
    j = np.arange(n + 1)
    nodes = np.sort(np.cos((2*j + 1) * np.pi / (2*(n + 1))))
    values = 1 / (1 + 25 * nodes**2)
    return NewtonPolynomial(nodes, values)(grid)
