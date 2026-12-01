"""NumPy/SciPy interpolants with shared input checks and no extrapolation."""

import numpy as np
from numpy.polynomial import Polynomial
from scipy.interpolate import (
    BarycentricInterpolator, CubicSpline, FloaterHormannInterpolator,
    KroghInterpolator, make_interp_spline,
)


class Interpolator:
    def __init__(self, method, *, endpoint_derivatives=None, rational_degree=3):
        self.method = method
        self.endpoint_derivatives = endpoint_derivatives
        self.rational_degree = rational_degree

    def fit(self, times, values):
        t = np.asarray(times, dtype=float)
        y = np.asarray(values, dtype=float)
        if (t.ndim != 1 or len(t) < 2 or y.ndim != 1 or y.shape != t.shape
                or not np.isfinite(t).all() or not np.isfinite(y).all()
                or np.any(np.diff(t) <= 0)):
            raise ValueError("Need at least two distinct increasing times and finite scalar values")
        self.times = t.copy()
        self.start, self.end = t[0], t[-1]
        self.scale = 2 / (self.end - self.start)
        tau = (t - self.start) * self.scale - 1
        if self.method == "s1":
            self.model = make_interp_spline(tau, y, k=1)
        elif self.method == "s3_natural":
            self.model = CubicSpline(tau, y, bc_type="natural", extrapolate=False)
        elif self.method == "s3_clamped":
            if self.endpoint_derivatives is None:
                n = min(3, len(t))
                left = Polynomial.fit(tau[:n], y[:n], n - 1).deriv()(tau[0])
                right = Polynomial.fit(tau[-n:], y[-n:], n - 1).deriv()(tau[-1])
            else:
                # User-supplied derivatives are in physical time, not normalized tau.
                left, right = np.asarray(self.endpoint_derivatives, dtype=float) / self.scale
            self.model = CubicSpline(tau, y, bc_type=((1, left), (1, right)), extrapolate=False)
        elif self.method == "vandermonde":
            self.model = Polynomial(np.linalg.solve(np.vander(tau, len(t), increasing=True), y))
        elif self.method == "lagrange":
            # Same Lagrange polynomial; barycentric evaluation avoids expansion
            # into monomial coefficients. Fix the weight-construction RNG.
            self.model = BarycentricInterpolator(tau, y, rng=0)
        elif self.method == "newton":
            # With distinct nodes, Krogh is Newton divided-difference interpolation.
            self.model = KroghInterpolator(tau, y)
        elif self.method == "rational_fh":
            d = self.rational_degree
            if not np.isfinite(d) or d < 0 or int(d) != d:
                raise ValueError("Rational degree must be a nonnegative integer")
            self.model = FloaterHormannInterpolator(tau, y, d=min(int(d), len(t) - 1))
        elif self.method == "s2":
            # Preserve the original first-piece second derivative equal to zero.
            # k=2 alone would select a different default knot/boundary policy.
            self.model = make_interp_spline(tau, y, k=2, bc_type=([(2, 0.0)], None))
        else:
            raise ValueError(f"Unknown interpolation method: {self.method}")
        return self

    def predict(self, query_times, order=0):
        if order < 0 or int(order) != order:
            raise ValueError("Derivative order must be a nonnegative integer")
        t = np.asarray(query_times, dtype=float)
        if not np.isfinite(t).all() or np.any(t < self.start) or np.any(t > self.end):
            raise ValueError("Nonfinite query or extrapolation requested")
        tau = (t - self.start) * self.scale - 1
        if self.method == "vandermonde":
            result = np.asarray(self.model.deriv(int(order))(tau))
        elif self.method in ("lagrange", "newton"):
            result = np.asarray(self.model.derivative(tau, der=int(order)) if order else self.model(tau))
        elif self.method == "rational_fh":
            if order:
                raise NotImplementedError("SciPy FloaterHormannInterpolator exposes position evaluation only")
            result = np.asarray(self.model(tau))
        else:
            result = np.asarray(self.model(tau, nu=int(order)))
        result = result * self.scale ** order
        # Ordinary derivatives at internal knots may not exist.
        if (self.method == "s1" and order >= 1) or (self.method == "s2" and order >= 2):
            knots = np.isclose(t[..., None], self.times[1:-1], rtol=0, atol=1e-12).any(axis=-1)
            result = np.where(knots, np.nan, result)
        return result

    def derivative(self, query_times, order=1):
        return self.predict(query_times, order=order)
