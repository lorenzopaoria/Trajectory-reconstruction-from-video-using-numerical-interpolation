import numpy as np

def lagrange(x, y, xq):
    yq = np.zeros_like(xq, dtype=float)
    for i in range(len(x)):
        other = np.delete(x, i)
        denominator = np.prod(x[i] - other)
        basis = np.prod(xq[:, None] - other, axis=1) / denominator
        yq += y[i] * basis
    return yq
