from scipy.interpolate import CubicSpline

def s3_periodic(x, y, xq):
    model = CubicSpline(x, y, bc_type="periodic", extrapolate=False)
    return model(xq)
