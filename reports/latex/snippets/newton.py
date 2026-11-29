import numpy as np

def newton(x, y, xq):
    d = np.asarray(y, dtype=float).copy()
    for k in range(1, len(x)):
        d[k:] = (d[k:] - d[k-1:-1]) / (x[k:] - x[:-k])
    yq = np.full_like(xq, d[-1], dtype=float)
    for i in range(len(x) - 2, -1, -1):
        yq = d[i] + (xq - x[i]) * yq
    return yq
