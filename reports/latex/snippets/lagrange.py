from scipy.interpolate import BarycentricInterpolator

def lagrange(x, y, xq):
    model = BarycentricInterpolator(x, y, rng=0)
    return model(xq)
