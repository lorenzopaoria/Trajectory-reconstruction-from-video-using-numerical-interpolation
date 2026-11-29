from pathlib import Path
import tempfile
import unittest

from src.common import write_csv
from src.reproduce_saved import compare


class ReproductionTests(unittest.TestCase):
    def test_comparison_tolerates_roundoff_but_not_wrong_results(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = Path(directory) / "a.csv", Path(directory) / "b.csv"
            write_csv(a, [{"method": "s1", "value": 1.0}])
            write_csv(b, [{"method": "s1", "value": 1.0 + 1e-11}])
            self.assertEqual(compare(a, b, ("method",), ("value",)), 1)
            write_csv(b, [{"method": "s1", "value": 2.0}])
            with self.assertRaises(ValueError):
                compare(a, b, ("method",), ("value",))

    def test_comparison_rejects_missing_cases(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = Path(directory) / "a.csv", Path(directory) / "b.csv"
            write_csv(a, [{"method": "s1", "value": 0.}])
            write_csv(b, [{"method": "s2", "value": 0.}])
            with self.assertRaises(ValueError):
                compare(a, b, ("method",), ("value",))


if __name__ == "__main__":
    unittest.main()
