import numpy as np

def trigonometric(t, y, tq, T, t0=0.0):
    N = len(t)
    def design(times):
        phase = 2 * np.pi * (times - t0) / T
        columns = [np.ones_like(times)]
        for k in range(1, (N-1)//2 + 1):
            columns.extend([np.cos(k*phase), np.sin(k*phase)])
        if N % 2 == 0:
            columns.append(np.cos((N//2)*phase))
        return np.column_stack(columns)
    coefficients = np.linalg.solve(design(t), y)
    return design(tq) @ coefficients
