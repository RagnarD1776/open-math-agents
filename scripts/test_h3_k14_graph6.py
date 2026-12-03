import unittest

from h3_k14_pilot import (
    decode_graph6,
    encode_graph6,
    is_maximal_triangle_free,
    is_twin_free,
)


C5 = (0b10010, 0b00101, 0b01010, 0b10100, 0b01001)
N14_PUBLISHED_SAMPLES = (
    "MsaCCA?_C?O?_?_??",
    "MRrEEB?oE?W?o?o??",
    "MRrBBB?WE?K?o?W??",
    "MRrBBB?WE?K?W?W??",
    "MRrBBB?WB?K?W?W??",
    "MRrBB@_WB?K?W?W??",
    "MrXbB@_WB?K?W?W??",
    "MRY]EB?oE?W?o?o??",
)


class Graph6Tests(unittest.TestCase):
    def test_canonical_c5_reference(self):
        self.assertEqual(decode_graph6("Dhc"), C5)
        self.assertEqual(encode_graph6(C5), "Dhc")

    def test_small_canonical_fixtures_round_trip(self):
        fixtures = {
            "A?": (0, 0),
            "A_": (0b10, 0b01),
            "Dhc": C5,
        }
        for graph6, adjacency in fixtures.items():
            with self.subTest(graph6=graph6):
                self.assertEqual(decode_graph6(graph6), adjacency)
                self.assertEqual(encode_graph6(adjacency), graph6)

    def test_published_n14_samples_decode_as_maximal_triangle_free(self):
        for graph6 in N14_PUBLISHED_SAMPLES:
            with self.subTest(graph6=graph6):
                adjacency = decode_graph6(graph6)
                self.assertEqual(len(adjacency), 14)
                self.assertEqual(encode_graph6(adjacency), graph6)
                self.assertTrue(is_maximal_triangle_free(adjacency))

    def test_published_star_is_maximal_but_not_twin_free(self):
        adjacency = decode_graph6(N14_PUBLISHED_SAMPLES[0])
        self.assertEqual(adjacency[0], (1 << 14) - 2)
        self.assertEqual(adjacency[1:], (1,) * 13)
        self.assertTrue(is_maximal_triangle_free(adjacency))
        self.assertFalse(is_twin_free(adjacency))


if __name__ == "__main__":
    unittest.main()
