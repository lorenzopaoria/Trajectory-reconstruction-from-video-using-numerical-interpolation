from pathlib import Path
import runpy
import unittest

import numpy as np

from src.interpolation import Interpolator
from src.methods import VIDEO_METHODS

SNIPPETS = Path(__file__).resolve().parents[1] / "reports/latex/snippets"


def function(name):
    return runpy.run_path(str(SNIPPETS / (name + ".py")))[name]


class ReportSnippetTests(unittest.TestCase):
    def test_snippets_cover_exactly_the_video_methods(self):
        self.assertEqual({path.stem for path in SNIPPETS.glob("*.py")}, set(VIDEO_METHODS))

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


if __name__ == "__main__":
    unittest.main()
