from random import Random
import unittest
from packed_translation_cover import first_hits, Hit


def cover(rows, moves, w, h=1, x=0, y=0):
    return list(first_hits(rows, moves, left=x, bottom=y, width=w, height=h))


class Coverage(unittest.TestCase):
    def test_priority_and_holes(self):
        self.assertEqual(cover([5], [(0, 0), (2, 0), (0, 0)], 6),
                         [Hit(0, 0, 5), Hit(0, 1, 16), Hit(0, None, 42)])

    def test_negative_and_clipping(self):
        self.assertEqual(cover([31], [(-2, -3)], 5, 2, -1, -3),
                         [Hit(-3, 0, 15), Hit(-3, None, 16), Hit(-2, None, 31)])

    def test_empty(self):
        self.assertEqual(cover([], [], 0), [])
        self.assertEqual(cover([3], [], 5, 0), [])
        self.assertEqual(cover([3], [], 5), [Hit(0, None, 31)])
        self.assertEqual(cover([], [(0, 0)], 5), [Hit(0, None, 31)])

    def test_far_offsets(self):
        self.assertEqual(cover([1], [(10**100, 0), (-10**100, 0)], 3),
                         [Hit(0, None, 7)])
        self.assertEqual(cover([1], [(10**100, 0)], 3, x=10**100),
                         [Hit(0, 0, 1), Hit(0, None, 6)])

    def test_validation(self):
        for args, err in [
            (([-3], [], 2), ValueError), (([True], [], 2), TypeError),
            (([1], [(0, 0.5)], 2), TypeError), (([], [], -1), ValueError),
            (([], [], 1, -1), ValueError), (([], [], 0.5), TypeError),
        ]:
            with self.assertRaises(err):
                cover(*args)

    def test_reference(self):
        rng = Random(992)
        for _ in range(500):
            rows = [rng.getrandbits(rng.randrange(130)) for _ in range(rng.randrange(12))]
            moves = [(rng.randint(-80, 80), rng.randint(-10, 10))
                     for _ in range(rng.randrange(9))]
            left, bottom = rng.randint(-90, 80), rng.randint(-10, 10)
            w, h = rng.randrange(140), rng.randrange(14)
            got = {}
            for y, i, bits in cover(iter(rows), iter(moves), w, h, left, bottom):
                self.assertTrue(0 < bits < 1 << w)
                for j in range(w):
                    if (bits >> j) & 1:
                        self.assertNotIn((j+left, y), got)
                        got[j+left, y] = i
            want = {(x, y): next((i for i, (dx, dy) in enumerate(moves)
                                  if 0 <= y-dy < len(rows) and x >= dx
                                  and (rows[y-dy] >> (x-dx)) & 1), None)
                    for y in range(bottom, bottom+h) for x in range(left, left+w)}
            self.assertEqual(got, want)


if __name__ == "__main__":
    unittest.main()
