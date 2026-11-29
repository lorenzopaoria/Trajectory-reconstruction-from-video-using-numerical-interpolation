from scipy.interpolate import make_interp_spline

def s1(x, y, xq):
    model = make_interp_spline(x, y, k=1)
    return model(xq)
