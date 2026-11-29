from scipy.interpolate import CubicSpline

def s3_natural(x, y, xq):
    model = CubicSpline(x, y, bc_type="natural", extrapolate=False)
    return model(xq)
