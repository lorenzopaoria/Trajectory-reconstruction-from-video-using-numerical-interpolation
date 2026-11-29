from scipy.interpolate import make_interp_spline

def s2(x, y, xq):
    model = make_interp_spline(x, y, k=2, bc_type=([(2, 0.0)], None))
    return model(xq)
