#!/usr/bin/env python3
"""Exact strategic mask search for the 13-class heavy-fiber bound."""

from itertools import combinations
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = (
    ROOT
    / "reductions"
    / "Erdos23.erdos_23.variants.n5.R2.H2.R3.H1.R1.H2.R1.H2.R2.lean"
)
N = 13
TARGET = 17


def load_models():
    text = SOURCE.read_text(encoding="utf-8")
    match = re.search(
        r"let model \(t : Fin 24\) \(i j : Fin 13\) := "
        r"\((0x[0-9a-f]+) : ℕ\)\.testBit "
        r"\(169\*t\.val\+13\*i\.val\+j\.val\)",
        text,
    )
    if match is None:
        raise RuntimeError("Could not locate the canonical 24-model bit table")
    packed = int(match.group(1), 16)
    models = []
    for t in range(24):
        matrix = [
            [
                (packed >> (169 * t + 13 * i + j)) & 1
                for j in range(N)
            ]
            for i in range(N)
        ]
        if any(matrix[i][i] for i in range(N)):
            raise RuntimeError(f"Representative {t} has a loop")
        if any(matrix[i][j] != matrix[j][i] for i in range(N) for j in range(N)):
            raise RuntimeError(f"Representative {t} is not symmetric")
        edges = [
            (i, j)
            for i in range(N)
            for j in range(i + 1, N)
            if matrix[i][j]
        ]
        models.append((edges, matrix))
    return models


def targeted_vectors(matrix):
    degrees = [sum(row) for row in matrix]
    high_degree = sorted(range(N), key=lambda i: (-degrees[i], i))[:6]
    candidate_pairs = {
        (i, j) for i in range(N) for j in range(i + 1, N) if matrix[i][j]
    }
    candidate_pairs.update(
        (min(i, j), max(i, j)) for i, j in combinations(high_degree, 2)
    )
    cases = {}

    def add(label, assignments):
        vector = [1] * N
        for coordinate, weight in assignments:
            vector[coordinate] = weight
        vector = tuple(vector)
        if sum(vector) != 22 or max(vector) < 3:
            raise RuntimeError(f"Invalid pilot vector: {vector}")
        cases.setdefault(vector, label)

    near_balanced = [3] + [2] * 7 + [1] * 5
    for shift in range(N):
        vector = tuple(near_balanced[(i - shift) % N] for i in range(N))
        cases.setdefault(vector, f"near_balanced_rotation_{shift}")

    for i in range(N):
        add(f"one_10_at_{i}", [(i, 10)])

    pair_profiles = [(9, 2), (8, 3), (7, 4), (6, 5)]
    for i, j in sorted(candidate_pairs):
        relation = "adjacent" if matrix[i][j] else "high_degree_pair"
        for large, small in pair_profiles:
            add(f"{relation}_{large}_{small}", [(i, large), (j, small)])
            add(f"{relation}_{small}_{large}", [(i, small), (j, large)])

    spread_profiles = [(5, 3, 3), (4, 3, 4)]
    for i, j in sorted(candidate_pairs):
        for large, second, twos in spread_profiles:
            fill = [v for v in high_degree if v not in (i, j)][:twos]
            if len(fill) != twos:
                fill.extend(v for v in range(N) if v not in (i, j) and v not in fill)
                fill = fill[:twos]
            add(
                f"spread_{large}_{second}",
                [(i, large), (j, second)] + [(v, 2) for v in fill],
            )
            add(
                f"spread_{second}_{large}",
                [(i, second), (j, large)] + [(v, 2) for v in fill],
            )

    return list(cases.items())


def best_cut(edges, vector):
    incident = [[] for _ in range(N)]
    cost = 0
    for i, j in edges:
        weight = vector[i] * vector[j]
        incident[i].append((j, weight))
        incident[j].append((i, weight))
        cost += weight

    best_cost = cost
    best_mask = 0
    previous_gray = 0
    for index in range(1, 1 << (N - 1)):
        gray = index ^ (index >> 1)
        changed_bit = (gray ^ previous_gray).bit_length() - 1
        vertex = changed_bit + 1
        old_bit = (previous_gray >> changed_bit) & 1
        for neighbor, weight in incident[vertex]:
            neighbor_bit = 0 if neighbor == 0 else (gray >> (neighbor - 1)) & 1
            cost += -weight if old_bit == neighbor_bit else weight
        if cost < best_cost:
            best_cost = cost
            best_mask = gray << 1
        previous_gray = gray
    return best_cost, best_mask


def direct_cost(matrix, vector, mask):
    return sum(
        vector[i] * vector[j]
        for i in range(N)
        for j in range(i, N)
        if matrix[i][j] and ((mask >> i) & 1) == ((mask >> j) & 1)
    )


def direct_minimum(matrix, vector):
    return min(
        direct_cost(matrix, vector, encoded_mask << 1)
        for encoded_mask in range(1 << (N - 1))
    )


def main():
    models = load_models()
    tested_reps = set()
    tested_vectors = 0
    largest = -1
    best_case = None
    for rep, (edges, matrix) in enumerate(models):
        cases = targeted_vectors(matrix)
        if cases:
            vector = cases[0][0]
            fast_cost, fast_mask = best_cut(edges, vector)
            direct_min = direct_minimum(matrix, vector)
            if fast_cost != direct_min or direct_cost(matrix, vector, fast_mask) != fast_cost:
                raise RuntimeError("Gray-code and direct cost evaluators disagree")
        for vector, label in cases:
            cost, mask = best_cut(edges, vector)
            tested_vectors += 1
            tested_reps.add(rep)
            if cost > largest:
                if direct_minimum(matrix, vector) != cost:
                    raise RuntimeError("Gray-code minimum failed direct verification")
                largest = cost
                best_case = (rep, label, vector, cost, mask)
            if cost >= TARGET:
                if direct_minimum(matrix, vector) != cost:
                    raise RuntimeError("Threshold case failed direct verification")
                kind = "COUNTEREXAMPLE" if cost > TARGET else "TIGHT_CASE"
                print(f"STOP={kind}")
                print(f"representative={rep}")
                print(f"profile={label}")
                print(f"vector={vector}")
                print(f"min_cost={cost}")
                print(f"best_mask=0x{mask:04x}")
                print(f"tested_representatives={sorted(tested_reps)}")
                print(f"tested_vectors={tested_vectors}")
                return 0

    rep, label, vector, cost, mask = best_case
    print("RESULT=no_tight_case")
    print(f"tested_representatives={sorted(tested_reps)}")
    print(f"tested_vectors={tested_vectors}")
    print(f"maximum_minimum_cost={largest}")
    print(f"best_representative={rep}")
    print(f"best_profile={label}")
    print(f"best_vector={vector}")
    print(f"best_mask=0x{mask:04x}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
