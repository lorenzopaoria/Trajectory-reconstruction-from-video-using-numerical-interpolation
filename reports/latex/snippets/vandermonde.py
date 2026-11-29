import numpy as np
from numpy.polynomial import Polynomial

def vandermonde(x, y, xq):
    V = np.vander(x, N=len(x), increasing=True)
    coefficients = np.linalg.solve(V, y)
    return Polynomial(coefficients)(xq)
