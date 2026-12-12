import csv
import math
from pathlib import Path
import tempfile
import unittest

from gps_anomaly.core import distance, fit, load_features, score


class CoreTests(unittest.TestCase):
    def load(self, rows):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["trajectory_id", "timestamp", "lat", "lon"])
                writer.writerows(rows)
            return load_features(path)

    def test_known_distance(self):
        self.assertAlmostEqual(distance((0, 0, 0), (1, 0, 1)), 111194.93, delta=1)

    def test_sort_and_stationary(self):
        result = self.load([("a", 10, 31, 121), ("a", 0, 31, 121)])
        self.assertEqual(result["a"], [0, 10, 0, 0, 0])

    def test_bad_inputs(self):
        for rows in ([], [("a", 0, 31, 121)], [("a", 0, 91, 121)], [("a", 0, "nan", 121)], [("a", 0, 31, 121), ("a", 0, 31, 122)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.load(rows)

    def test_reference_and_outlier(self):
        rows = {str(i): [1000, 100, 10, 12, 0.9] for i in range(10)}
        model = fit(rows)
        before = dict(model)
        self.assertEqual(score(rows["0"], model), 0)
        self.assertTrue(math.isfinite(score([0, 0, 0, 0, 0], model)))
        self.assertGreater(score([10000, 100, 100, 120, 0.9], model), model["threshold"])
        self.assertEqual(before, model)


if __name__ == "__main__":
    unittest.main()
