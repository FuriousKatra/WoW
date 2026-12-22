import csv
import unittest

from model import np, sweep


class ResultsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = np.array(list(sweep()))

    def test_published_grid(self):
        published = np.loadtxt("coverage.csv", delimiter=",", skiprows=1)
        np.testing.assert_allclose(self.rows, published, atol=1e-10, rtol=0)

    def test_shadow_threshold(self):
        depth, _, angle, _, spray = self.rows.T
        full = np.pi * depth * np.tan(np.radians(angle)) <= 1
        np.testing.assert_array_equal(full, np.isclose(spray, 100))

    def test_monotonic_reach(self):
        paper, spray = self.rows[:, 3:].reshape(6, 7, 16, 2).transpose(3, 0, 1, 2)
        self.assertTrue((np.diff(paper, axis=1) <= 1e-10).all())
        self.assertTrue((np.diff(spray, axis=2) <= 1e-10).all())

    def test_study_means(self):
        with open("data/glove-study.csv") as f:
            paper, rinse = csv.DictReader(f)
        self.assertEqual((paper["pmid"], rinse["pmid"]), ("35100172", "35100172"))
        ratio = float(rinse["mean_cfu_per_glove"]) / float(paper["mean_cfu_per_glove"])
        self.assertEqual(round(100 * (1 - ratio), 1), 89.5)
