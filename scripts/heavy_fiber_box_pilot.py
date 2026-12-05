#!/usr/bin/env python3
"""Prototype upper_stars box compression for one heavy-fiber region."""

from itertools import product

from heavy_fiber_pilot import direct_cost, direct_minimum, best_cut, load_models


N = 13
TARGET = 17
REPRESENTATIVE = 20
CENTER = (1, 1, 1, 1, 2, 1, 1, 3, 2, 1, 1, 2, 5)
RADIUS = 2


def region_bounds(center, radius):
    low = tuple(max(1, value - radius) if value > 1 else 1 for value in center)
    high = tuple(value + radius if value > 1 else 1 for value in center)
    return low, high


def region_points(low, high):
    return [
        vector
        for vector in product(
            *(range(low[i], high[i] + 1) for i in range(N))
        )
        if sum(vector) == 22 and max(vector) >= 3
    ]


def box_upper_stars(matrix, low, high, mask):
    lower_mass = sum(low)
    tightened_high = tuple(
        min(high[i], 22 + low[i] - lower_mass) for i in range(N)
    )
    terms = []
    largest_star = 0

    for i in range(N):
        out = [
            j
            for j in range(i, N)
            if matrix[i][j] and ((mask >> i) & 1) == ((mask >> j) & 1)
        ]
        inn = [
            j
            for j in range(i)
            if matrix[i][j] and ((mask >> i) & 1) == ((mask >> j) & 1)
        ]
        star = sum(tightened_high[j] for j in out) + sum(low[j] for j in inn)
        largest_star = max(largest_star, star)
        constant = low[i] * sum(low[j] for j in out)
        capacity = tightened_high[i] - low[i]
        terms.append((constant, capacity, star))

    bounds = [
        t * (22 - lower_mass)
        + sum(constant + capacity * max(0, star - t) for constant, capacity, star in terms)
        for t in range(largest_star + 1)
    ]
    best_bound = min(bounds)
    return best_bound, bounds.index(best_bound), tightened_high


def box_mask_cost(edges, vector, mask):
    return sum(
        vector[i] * vector[j]
        for i, j in edges
        if ((mask >> i) & 1) == ((mask >> j) & 1)
    )


def main():
    edges, matrix = load_models()[REPRESENTATIVE]
    region_low, region_high = region_bounds(CENTER, RADIUS)
    points = region_points(region_low, region_high)
    if not points:
        raise RuntimeError("The chosen region is empty")

    groups = {}
    for vector in points:
        cost, mask = best_cut(edges, vector)
        if direct_minimum(matrix, vector) != cost:
            raise RuntimeError(f"Mask minimization disagrees for {vector}")
        if direct_cost(matrix, vector, mask) != cost:
            raise RuntimeError(f"Reported mask is not optimal for {vector}")
        groups.setdefault(mask, []).append((vector, cost))

    boxes = []
    brute_checked = 0
    for mask, cases in sorted(groups.items()):
        vectors = [vector for vector, _ in cases]
        low = tuple(min(vector[i] for vector in vectors) for i in range(N))
        high = tuple(max(vector[i] for vector in vectors) for i in range(N))
        bound, threshold, tightened_high = box_upper_stars(
            matrix, low, high, mask
        )
        if bound > TARGET:
            raise RuntimeError(
                f"Box for mask {mask:#x} fails: upper_stars gives {bound}"
            )
        if any(
            not (low[i] <= vector[i] <= high[i])
            for vector in vectors
            for i in range(N)
        ):
            raise RuntimeError("A grouped point is outside its box")

        box_vectors = [
            vector
            for vector in product(
                *(range(low[i], high[i] + 1) for i in range(N))
            )
            if sum(vector) == 22
        ]
        brute_checked += len(box_vectors)
        brute_max = max(box_mask_cost(edges, vector, mask) for vector in box_vectors)
        if brute_max > bound:
            raise RuntimeError(
                f"Brute box maximum {brute_max} exceeds upper_stars bound {bound}"
            )

        boxes.append(
            {
                "mask": mask,
                "cases": cases,
                "low": low,
                "high": high,
                "bound": bound,
                "threshold": threshold,
                "tightened_high": tightened_high,
            }
        )

    if sum(len(box["cases"]) for box in boxes) != len(points):
        raise RuntimeError("The mask groups do not partition the region points")
    if any(
        not any(
            all(box["low"][i] <= vector[i] <= box["high"][i] for i in range(N))
            for box in boxes
        )
        for vector in points
    ):
        raise RuntimeError("The prototype boxes do not cover the region")

    print(f"representative={REPRESENTATIVE}")
    print(f"region_low={region_low}")
    print(f"region_high={region_high}")
    print(f"pointwise_cases={len(points)}")
    print(f"box_count={len(boxes)}")
    print(f"compression_ratio={len(points) / len(boxes):.2f}")
    print(f"maximum_upper_stars_bound={max(box['bound'] for box in boxes)}")
    print(f"box_hull_vectors_brute_checked={brute_checked}")
    for box in boxes:
        print(
            f"mask=0x{box['mask']:04x} cases={len(box['cases'])} "
            f"bound={box['bound']} t={box['threshold']} "
            f"low={box['low']} high={box['high']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
