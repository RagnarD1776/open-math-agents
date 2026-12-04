import unittest
from itertools import permutations, product

from h3_k14_pilot import (
    all_same_side_costs,
    decode_graph6,
    encode_graph6,
    is_maximal_triangle_free,
    is_twin_free,
)
from h3_k14_two_heavy_pilot import (
    joint_orbits,
    minimum_two_heavy_cut,
    template_map_witness,
    unordered_joint_orbits,
    validate_template_witness,
    weighted_cut_cost,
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


class TwoHeavyTests(unittest.TestCase):
    def test_joint_orbits_use_the_heavy_vertex_stabilizer(self):
        orbits = joint_orbits(C5)
        self.assertEqual(len(orbits), 2)
        self.assertEqual(sum(len(h) * len(m) for _, _, h, m in orbits), 20)
        self.assertEqual(sorted(len(m) for _, _, _, m in orbits), [2, 2])

    def test_joint_orbits_match_brute_force_automorphisms(self):
        edges = tuple((i, j) for i in range(4) for j in range(i + 1, 4))
        for bits in range(1 << len(edges)):
            graph = [0] * 4
            for bit, (i, j) in enumerate(edges):
                if (bits >> bit) & 1:
                    graph[i] |= 1 << j
                    graph[j] |= 1 << i
            graph = tuple(graph)
            automorphisms = [
                p for p in permutations(range(4))
                if all(
                    ((graph[i] >> j) & 1) == ((graph[p[i]] >> p[j]) & 1)
                    for i, j in edges
                )
            ]
            found = []
            for heavy, medium, heavy_orbit, medium_orbit in joint_orbits(graph):
                pairs = {(p[heavy], p[medium]) for p in automorphisms}
                self.assertEqual(len(pairs), len(heavy_orbit) * len(medium_orbit))
                found.append(pairs)
            all_pairs = {(i, j) for i in range(4) for j in range(4) if i != j}
            with self.subTest(graph=bits):
                self.assertEqual(set().union(*found), all_pairs)
                self.assertEqual(sum(map(len, found)), len(all_pairs))

    def test_unordered_orbits_match_brute_force_automorphisms(self):
        edges = tuple((i, j) for i in range(4) for j in range(i + 1, 4))
        for bits in range(1 << len(edges)):
            graph = [0] * 4
            for bit, (i, j) in enumerate(edges):
                if (bits >> bit) & 1:
                    graph[i] |= 1 << j
                    graph[j] |= 1 << i
            graph = tuple(graph)
            automorphisms = [
                p for p in permutations(range(4))
                if all(
                    ((graph[i] >> j) & 1) == ((graph[p[i]] >> p[j]) & 1)
                    for i, j in edges
                )
            ]
            found = []
            for heavy, medium, _, _, size in unordered_joint_orbits(graph):
                pairs = {frozenset((p[heavy], p[medium])) for p in automorphisms}
                self.assertEqual(len(pairs), size)
                found.append(pairs)
            all_pairs = {frozenset((i, j)) for i, j in edges}
            with self.subTest(graph=bits):
                self.assertEqual(set().union(*found), all_pairs)
                self.assertEqual(sum(map(len, found)), len(all_pairs))

    def test_weighted_cut_matches_direct_enumeration(self):
        costs = all_same_side_costs(C5)
        for heavy_size, medium_size in ((8, 2), (7, 3), (5, 5)):
            for heavy, medium in ((0, 1), (0, 2)):
                weights = tuple(
                    heavy_size if i == heavy else medium_size if i == medium else 1
                    for i in range(5)
                )
                minimum, witness = minimum_two_heavy_cut(
                    C5, costs, heavy, medium, heavy_size, medium_size
                )
                self.assertEqual(minimum, min(weighted_cut_cost(C5, weights, s) for s in range(32)))
                self.assertEqual(minimum, weighted_cut_cost(C5, weights, witness))

    def test_template_map_respects_three_vertex_medium_fiber(self):
        quotient = (0b10, 0b01)
        template = tuple(0b11111 ^ (1 << i) for i in range(5))
        witness = template_map_witness(quotient, 0, 1, template, 2, 3)
        self.assertIsNotNone(witness)
        self.assertTrue(validate_template_witness(quotient, template, (2, 3), witness))
        self.assertIsNone(template_map_witness(quotient, 0, 1, template, 2, 2))

    def test_template_map_respects_balanced_fiber_capacities(self):
        quotient = (0b10, 0b01)
        template = tuple(0b111111111 ^ (1 << i) for i in range(9))
        witness = template_map_witness(quotient, 0, 1, template, 5, 5)
        self.assertIsNotNone(witness)
        self.assertTrue(validate_template_witness(quotient, template, (5, 5), witness))
        self.assertIsNone(template_map_witness(quotient, 0, 1, template, 4, 4))

    def test_two_heavy_cuts_match_all_four_vertex_graphs(self):
        edges = tuple((i, j) for i in range(4) for j in range(i + 1, 4))
        for bits in range(1 << len(edges)):
            graph = [0] * 4
            for bit, (i, j) in enumerate(edges):
                if (bits >> bit) & 1:
                    graph[i] |= 1 << j
                    graph[j] |= 1 << i
            graph = tuple(graph)
            costs = all_same_side_costs(graph)
            for heavy_size, medium_size in ((7, 3), (5, 5)):
                for heavy, medium in permutations(range(4), 2):
                    weights = tuple(
                        heavy_size if i == heavy else medium_size if i == medium else 1
                        for i in range(4)
                    )
                    minimum, witness = minimum_two_heavy_cut(
                        graph, costs, heavy, medium, heavy_size, medium_size
                    )
                    self.assertEqual(minimum, min(weighted_cut_cost(graph, weights, s) for s in range(16)))
                    self.assertEqual(minimum, weighted_cut_cost(graph, weights, witness))

    def test_template_maps_match_expanded_graph_brute_force(self):
        edges = ((0, 1), (0, 2), (1, 2))
        for quotient_bits in range(8):
            quotient = [0] * 3
            for bit, (i, j) in enumerate(edges):
                if (quotient_bits >> bit) & 1:
                    quotient[i] |= 1 << j
                    quotient[j] |= 1 << i
            for template_bits in range(8):
                template = [0] * 3
                for bit, (i, j) in enumerate(edges):
                    if (template_bits >> bit) & 1:
                        template[i] |= 1 << j
                        template[j] |= 1 << i
                quotient_tuple, template_tuple = tuple(quotient), tuple(template)
                fibers = (0, 0, 1, 1, 2)
                brute = any(
                    len(set(labels)) == 3
                    and all(
                        (template[labels[i]] >> labels[j]) & 1
                        for i in range(5)
                        for j in range(i + 1, 5)
                        if (quotient[fibers[i]] >> fibers[j]) & 1
                    )
                    for labels in product(range(3), repeat=5)
                )
                witness = template_map_witness(
                    quotient_tuple, 0, 1, template_tuple, heavy_size=2, medium_size=2
                )
                with self.subTest(quotient=quotient_bits, template=template_bits):
                    self.assertEqual(witness is not None, brute)
                    if witness is not None:
                        self.assertTrue(validate_template_witness(
                            quotient_tuple, template_tuple, (2, 2, 1), witness
                        ))


if __name__ == "__main__":
    unittest.main()
