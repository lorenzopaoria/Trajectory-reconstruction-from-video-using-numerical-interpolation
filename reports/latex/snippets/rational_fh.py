import numpy as np

def rational_fh(x, y, xq):
    N, d = len(x), min(3, len(x) - 1)
    w = np.zeros(N)
    for i in range(N):
        for j in range(max(0, i-d), min(i, N-d-1) + 1):
            indices = [k for k in range(j, j+d+1) if k != i]
            w[i] += 1 / np.prod(np.abs(x[i] - x[indices]))
        w[i] *= (-1.0) ** (i-d)
    w /= np.max(np.abs(w))
    yq = np.empty_like(xq, dtype=float)
    for j, point in enumerate(xq):
        hit = np.flatnonzero(point == x)
        if len(hit):
            yq[j] = y[hit[0]]
        else:
            terms = w / (point - x)
            denominator = terms.sum()
            if denominator == 0 or not np.isfinite(denominator):
                raise FloatingPointError("Singular denominator")
            yq[j] = (terms @ y) / denominator
    return yq
