import unittest

from model import coverage, np, paper, profile, sweep, water


class ReachTest(unittest.TestCase):
    def test_flat_surface(self):
        x, y, _ = profile(0)
        self.assertTrue(paper(y, .35)[1].all())
        self.assertTrue(water(x, y, 75)[1].all())

    def test_valley(self):
        x, y, length = profile(.4)
        small = paper(y, .05)[1]
        large = paper(y, .2)[1]
        self.assertTrue(small.all())
        self.assertFalse(large[len(y) // 2])
        wipe = coverage(large, length)
        self.assertLess(coverage(water(x, y, 55)[1], length), wipe)
        self.assertGreater(coverage(water(x, y, 0)[1], length), wipe)

    def test_resolution_and_published_results(self):
        base = np.array(list(sweep()))
        finer = np.array(list(sweep(2000)))
        self.assertEqual(len(base), 672)
        np.testing.assert_allclose(base, finer, atol=.11, rtol=0)
        winners = np.sign(base[:, 4] - base[:, 3])
        np.testing.assert_array_equal(winners, np.sign(finer[:, 4] - finer[:, 3]))
        self.assertEqual([(winners == i).sum() for i in (1, -1, 0)], [219, 222, 231])
