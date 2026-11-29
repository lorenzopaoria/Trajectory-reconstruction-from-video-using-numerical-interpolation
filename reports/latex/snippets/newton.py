from scipy.interpolate import KroghInterpolator

def newton(x, y, xq):
    model = KroghInterpolator(x, y)
    return model(xq)
