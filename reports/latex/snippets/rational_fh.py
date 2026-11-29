from scipy.interpolate import FloaterHormannInterpolator

def rational_fh(x, y, xq):
    model = FloaterHormannInterpolator(x, y, d=min(3, len(x)-1))
    return model(xq)
