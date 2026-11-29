from numpy.polynomial import Polynomial
from scipy.interpolate import CubicSpline

def s3_clamped(x, y, xq):
    n = min(3, len(x))
    left = Polynomial.fit(x[:n], y[:n], n-1).deriv()(x[0])
    right = Polynomial.fit(x[-n:], y[-n:], n-1).deriv()(x[-1])
    model = CubicSpline(x, y, bc_type=((1, left), (1, right)),
                        extrapolate=False)
    return model(xq)
