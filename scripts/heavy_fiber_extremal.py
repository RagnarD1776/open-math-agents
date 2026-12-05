#!/usr/bin/env python3
"""Exact mask search on extremal and structurally concentrated heavy vectors."""

from itertools import combinations, permutations

from heavy_fiber_pilot import TARGET, best_cut, direct_minimum, load_models


N = 13
PAIR_PROFILES = ((9, 2), (8, 3), (7, 4), (6, 5))
TRIPLE_EXCESS = ((7, 1, 1), (6, 2, 1), (5, 3, 1), (5, 2, 2), (4, 3, 2), (3, 3, 3))
QUAD_EXCESS = ((6, 1, 1, 1), (5, 2, 1, 1), (4, 3, 1, 1), (4, 2, 2, 1), (3, 3, 2, 1), (3, 2, 2, 2))
NEAR_MAX_EDGE_MASS_GAP = 2


def edge_mass_maxima(edges):
    degree = [0] * N
    previous_neighbors = [[] for _ in range(N)]
    for i, j in edges:
        degree[i] += 1
        degree[j] += 1
        previous_neighbors[j].append(i)

    surplus = [0] * N
    maximum = -1
    maximizers = []
    top = []
    counter = 0

    def visit(i, remaining, heavy, mass):
        nonlocal maximum, counter
        if i == N:
            if remaining or not heavy:
                return
            vector = tuple(value + 1 for value in surplus)
            if mass > maximum:
                maximum = mass
                maximizers.clear()
            if mass == maximum:
                maximizers.append(vector)
            item = (mass, counter, vector)
            counter += 1
            if len(top) < 24:
                top.append(item)
                if len(top) == 24:
                    top.sort()
            elif mass > top[0][0]:
                top[0] = item
                top.sort()
            return

        for extra in range(remaining + 1):
            surplus[i] = extra
            cross = sum(surplus[j] for j in previous_neighbors[i])
            visit(
                i + 1,
                remaining - extra,
                heavy or extra >= 2,
                mass + extra * (degree[i] + cross),
            )
        surplus[i] = 0

    visit(0, 9, False, len(edges))
    top_vectors = [item[2] for item in sorted(top, reverse=True)]
    near_vectors = []
    minimum_mass = maximum - NEAR_MAX_EDGE_MASS_GAP

    def collect_near(i, remaining, heavy, mass):
        if i == N:
            if remaining == 0 and heavy and mass >= minimum_mass:
                near_vectors.append(tuple(value + 1 for value in surplus))
            return

        for extra in range(remaining + 1):
            surplus[i] = extra
            cross = sum(surplus[j] for j in previous_neighbors[i])
            collect_near(
                i + 1,
                remaining - extra,
                heavy or extra >= 2,
                mass + extra * (degree[i] + cross),
            )
        surplus[i] = 0

    collect_near(0, 9, False, len(edges))
    return maximum, maximizers, top_vectors, near_vectors


def structural_vectors(matrix):
    degree = [sum(row) for row in matrix]
    high_degree = sorted(range(N), key=lambda i: (-degree[i], i))[:6]
    edges = [(i, j) for i in range(N) for j in range(i + 1, N) if matrix[i][j]]
    pairs = set(edges)
    pairs.update((i, j) for i, j in combinations(sorted(high_degree), 2))

    neighbors = [{j for j in range(N) if matrix[i][j]} for i in range(N)]
    overlap_pairs = sorted(
        combinations(range(N), 2),
        key=lambda pair: (
            -len(neighbors[pair[0]] & neighbors[pair[1]]),
            -(degree[pair[0]] + degree[pair[1]]),
            pair,
        ),
    )[:12]
    pairs.update(overlap_pairs)

    cases = {}

    def add(label, assignments):
        vector = [1] * N
        for coordinate, weight in assignments:
            vector[coordinate] = weight
        vector = tuple(vector)
        if sum(vector) != 22 or max(vector) < 3:
            raise RuntimeError(f"Invalid structural vector: {vector}")
        cases.setdefault(vector, label)

    for i in range(N):
        add(f"single_10_vertex_{i}", [(i, 10)])

    for i, j in sorted(pairs):
        relation = (
            "adjacent"
            if matrix[i][j]
            else "overlap"
            if (i, j) in overlap_pairs
            else "high_degree_pair"
        )
        for large, small in PAIR_PROFILES:
            add(f"{relation}_{large}_{small}", [(i, large), (j, small)])
            add(f"{relation}_{small}_{large}", [(i, small), (j, large)])

    for size, patterns, limit in (
        (3, TRIPLE_EXCESS, 8),
        (4, QUAD_EXCESS, 5),
    ):
        subsets = list(combinations(range(N), size))
        subsets.sort(
            key=lambda subset: (
                -sum(matrix[i][j] for i, j in combinations(subset, 2)),
                -sum(degree[i] for i in subset),
                subset,
            )
        )
        for subset in subsets[:limit]:
            dense_edges = sum(matrix[i][j] for i, j in combinations(subset, 2))
            for pattern in patterns:
                for assignment in set(permutations(pattern)):
                    add(
                        f"dense_{size}_edges_{dense_edges}",
                        list(zip(subset, (value + 1 for value in assignment))),
                    )

    return cases


def main():
    models = load_models()
    tested_cases = 0
    largest = -1
    best_case = None

    for rep, (edges, matrix) in enumerate(models):
        max_mass, maximizers, top_vectors, near_vectors = edge_mass_maxima(edges)
        candidates = {vector: "near_max_weighted_edge_mass" for vector in near_vectors}
        candidates.update({vector: "max_weighted_edge_mass" for vector in maximizers})
        candidates.update(
            {vector: "top_weighted_edge_mass" for vector in top_vectors}
        )
        candidates.update(structural_vectors(matrix))
        print(
            f"rep={rep} edges={len(edges)} max_edge_mass={max_mass} "
            f"maximizers={len(maximizers)} near_max_gap={NEAR_MAX_EDGE_MASS_GAP} "
            f"near_max_vectors={len(near_vectors)} candidates={len(candidates)}",
            flush=True,
        )

        for vector, family in candidates.items():
            cost, mask = best_cut(edges, vector)
            tested_cases += 1
            if cost > largest:
                if direct_minimum(matrix, vector) != cost:
                    raise RuntimeError("Gray-code minimum failed direct verification")
                largest = cost
                best_case = (rep, family, vector, cost, mask)
            if cost >= TARGET:
                kind = "COUNTEREXAMPLE" if cost > TARGET else "TIGHT_CASE"
                print(f"STOP={kind}")
                print(f"representative={rep}")
                print(f"family={family}")
                print(f"vector={vector}")
                print(f"min_cost={cost}")
                print(f"best_mask=0x{mask:04x}")
                print(f"tested_cases={tested_cases}")
                return 0

    rep, family, vector, cost, mask = best_case
    print("RESULT=no_tight_case")
    print(f"representatives_tested={len(models)}")
    print(f"extremal_edge_mass_vectors_exhaustively_enumerated={len(models) * 293215}")
    print(f"mask_minimizations={tested_cases}")
    print(f"maximum_minimum_cost={largest}")
    print(f"best_representative={rep}")
    print(f"best_family={family}")
    print(f"best_vector={vector}")
    print(f"best_mask=0x{mask:04x}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
