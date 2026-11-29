from pathlib import Path
import runpy
import unittest

import numpy as np
from scipy.interpolate import BarycentricInterpolator
from numpy.polynomial.chebyshev import chebpts1

from src.interpolation import Interpolator
from src.methods import VIDEO_METHODS

SNIPPETS = Path(__file__).resolve().parents[1] / "reports/latex/snippets"


def function(name):
    return runpy.run_path(str(SNIPPETS / (name + ".py")))[name]


class ReportSnippetTests(unittest.TestCase):
    def test_video_snippets_match_project_with_four_six_and_eight_nodes(self):
        full = np.array([10., 10.2, 10.4, 10.6, 12.4, 12.6, 12.8, 13.])
        for per_side in (2, 3, 4):
            t = np.r_[full[4-per_side:4], full[4:4+per_side]]
            y = np.sin(t) + 0.2 * np.cos(4 * t)
            query = np.unique(np.r_[t, np.linspace(t[0], t[-1], 23)])
            x = 2 * (t - t[0]) / (t[-1] - t[0]) - 1
            xq = 2 * (query - t[0]) / (t[-1] - t[0]) - 1
            for method in VIDEO_METHODS:
                with self.subTest(method=method, nodes=len(t)):
                    expected = Interpolator(method).fit(t, y).predict(query)
                    np.testing.assert_allclose(function(method)(x, y, xq), expected, rtol=1e-9, atol=1e-9)

    def test_periodic_spline_snippet_matches_project(self):
        t = np.linspace(0., 6., 17)
        y = np.sin(2 * np.pi * t / 6)
        y[-1] = y[0]
        query = np.linspace(0., 6., 31)
        expected = Interpolator("s3_periodic", period=6).fit(t, y).predict(query)
        np.testing.assert_allclose(function("s3_periodic")(t / 3 - 1, y, query / 3 - 1), expected, atol=1e-12)

    def test_trigonometric_snippet_matches_odd_and_even_project_bases(self):
        period, origin = 3.7, 10.
        for count in (8, 9):
            t = np.delete(origin + period * np.arange(count + 2) / (count + 2), [3, 4])
            phase = 2 * np.pi * (t - origin) / period
            y = 1 + np.sin(phase) + 0.3 * np.cos(2 * phase)
            query = np.linspace(t[0], t[-1], 21)
            expected = Interpolator("trigonometric", period=period, origin=origin).fit(t, y).predict(query)
            np.testing.assert_allclose(function("trigonometric")(t, y, query, period, origin), expected, atol=1e-10)

    def test_chebyshev_snippet_matches_the_runge_experiment(self):
        degree = 16
        grid = np.linspace(-1., 1., 101)
        nodes = chebpts1(degree + 1)
        expected = BarycentricInterpolator(nodes, 1 / (1 + 25 * nodes**2), rng=0)(grid)
        np.testing.assert_allclose(function("chebyshev")(degree, grid), expected, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
