import numpy as np
from scipy.interpolate import PPoly

def s2(x, y, xq):
    h = np.diff(x)
    slopes = np.diff(y) / h
    b, c = np.empty_like(h), np.empty_like(h)
    b[0] = slopes[0]
    for i in range(len(h)):
        c[i] = (slopes[i] - b[i]) / h[i]
        if i + 1 < len(h):
            b[i+1] = b[i] + 2 * c[i] * h[i]
    model = PPoly(np.vstack((c, b, y[:-1])), x, extrapolate=False)
    return model(xq)
