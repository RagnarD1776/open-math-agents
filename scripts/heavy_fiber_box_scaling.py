#!/usr/bin/env python3
"""Scale-test same-optimal-mask box compression on selected heavy regions."""

from heavy_fiber_box_pilot import (
    N,
    TARGET,
    box_mask_cost,
    box_upper_stars,
    region_bounds,
    region_points,
)
from heavy_fiber_pilot import best_cut, direct_cost, direct_minimum, load_models


RADIUS = 2
REGIONS = (
    (0, (2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 4, 3, 2)),
    (16, (1, 2, 1, 1, 1, 1, 1, 6, 1, 3, 2, 1, 1)),
    (20, (1, 1, 1, 1, 2, 1, 1, 3, 2, 1, 1, 2, 5)),
    (21, (1, 5, 3, 1, 1, 1, 1, 1, 2, 3, 1, 1, 1)),
    (23, (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 5, 6, 1)),
)


def build_mask_boxes(points, edges, matrix):
    groups = {}
    for vector in points:
        cost, mask = best_cut(edges, vector)
        if direct_cost(matrix, vector, mask) != cost:
            raise RuntimeError(f"Reported mask cost disagrees for {vector}")
        groups.setdefault(mask, []).append((vector, cost))

    boxes = []
    for mask, cases in sorted(groups.items()):
        vectors = [vector for vector, _ in cases]
        low = tuple(min(vector[i] for vector in vectors) for i in range(N))
        high = tuple(max(vector[i] for vector in vectors) for i in range(N))
        bound, threshold, _ = box_upper_stars(matrix, low, high, mask)
        boxes.append(
            {
                "mask": mask,
                "cases": cases,
                "low": low,
                "high": high,
                "bound": bound,
                "threshold": threshold,
            }
        )

    for vector in points:
        if not any(
            all(box["low"][i] <= vector[i] <= box["high"][i] for i in range(N))
            for box in boxes
        ):
            raise RuntimeError(f"Mask-cluster boxes fail to cover {vector}")
    return boxes


def refine_box(cases, mask, matrix):
    vectors = [vector for vector, _ in cases]
    low = tuple(min(vector[i] for vector in vectors) for i in range(N))
    high = tuple(max(vector[i] for vector in vectors) for i in range(N))
    bound, threshold, _ = box_upper_stars(matrix, low, high, mask)
    if bound <= TARGET:
        return [
            {
                "mask": mask,
                "cases": cases,
                "low": low,
                "high": high,
                "bound": bound,
                "threshold": threshold,
            }
        ]

    split_options = [
        (len({vector[i] for vector in vectors}), high[i] - low[i], i)
        for i in range(N)
        if low[i] < high[i]
    ]
    if not split_options:
        raise RuntimeError(f"Singleton box for mask {mask:#x} fails")
    _, _, coordinate = max(split_options)
    values = sorted({vector[coordinate] for vector in vectors})
    pivot = values[(len(values) - 1) // 2]
    left = [case for case in cases if case[0][coordinate] <= pivot]
    right = [case for case in cases if case[0][coordinate] > pivot]
    if not left or not right:
        raise RuntimeError("Box refinement produced an empty child")
    return refine_box(left, mask, matrix) + refine_box(right, mask, matrix)


def main():
    models = load_models()
    total_points = 0
    total_boxes = 0
    total_certified_points = 0
    total_mask_clusters = 0
    total_refined_boxes = 0
    total_refined_points = 0
    worst_bound = 0

    for rep, center in REGIONS:
        if len(center) != N or sum(center) != 22 or max(center) < 3:
            raise RuntimeError(f"Invalid region center for representative {rep}")
        edges, matrix = models[rep]
        low, high = region_bounds(center, RADIUS)
        points = region_points(low, high)
        boxes = build_mask_boxes(points, edges, matrix)
        certified = [
            box for box in boxes if box["bound"] <= TARGET
        ]
        certified_points = sum(len(box["cases"]) for box in certified)
        refined = [
            leaf
            for box in boxes
            for leaf in refine_box(box["cases"], box["mask"], matrix)
        ]
        refined_points = sum(len(box["cases"]) for box in refined)
        if refined_points != len(points):
            raise RuntimeError(f"Refined boxes lost cases for representative {rep}")
        if any(box["bound"] > TARGET for box in refined):
            raise RuntimeError(f"Refined box exceeds target for representative {rep}")
        if any(
            not any(
                all(
                    box["low"][i] <= vector[i] <= box["high"][i]
                    for i in range(N)
                )
                for box in refined
            )
            for vector in points
        ):
            raise RuntimeError(f"Refined boxes fail to cover rep {rep}")
        max_bound = max(box["bound"] for box in boxes)
        if points:
            hardest = max(points, key=lambda vector: best_cut(edges, vector)[0])
            hardest_cost, hardest_mask = best_cut(edges, hardest)
            if direct_minimum(matrix, hardest) != hardest_cost:
                raise RuntimeError("Direct minimum check failed on region maximum")
            if hardest_cost > TARGET:
                raise RuntimeError(
                    f"Pointwise cost exceeds target at rep={rep}: {hardest}"
                )

        total_points += len(points)
        total_boxes += len(certified)
        total_certified_points += certified_points
        total_mask_clusters += len(boxes)
        total_refined_boxes += len(refined)
        total_refined_points += refined_points
        worst_bound = max(worst_bound, max(box["bound"] for box in refined))

        ratio = certified_points / len(certified) if certified else 0
        fraction = certified_points / len(points) if points else 0
        print(
            f"rep={rep} center={center} points={len(points)} "
            f"mask_clusters={len(boxes)} certified_boxes={len(certified)} "
            f"certified_vectors={certified_points} fraction={fraction:.3f} "
            f"compression={ratio:.2f} max_box_bound={max_bound} "
            f"refined_boxes={len(refined)} "
            f"refined_compression={len(points) / len(refined):.2f}"
        )
        for box in boxes:
            if box["bound"] > TARGET:
                print(
                    f"  uncertified mask=0x{box['mask']:04x} "
                    f"cases={len(box['cases'])} bound={box['bound']}"
                )

    print(f"representatives_tested={len(REGIONS)}")
    print(f"pointwise_vectors={total_points}")
    print(f"exact_mask_evaluations={total_points}")
    print(f"mask_clusters={total_mask_clusters}")
    print(f"certified_boxes={total_boxes}")
    print(f"certified_vectors={total_certified_points}")
    print(
        "certified_fraction="
        f"{total_certified_points / total_points:.3f}"
    )
    print(
        "certified_compression_ratio="
        f"{total_certified_points / total_boxes:.2f}"
    )
    print(f"refined_boxes={total_refined_boxes}")
    print(f"refined_certified_vectors={total_refined_points}")
    print(f"refined_certified_fraction={total_refined_points / total_points:.3f}")
    print(f"refined_compression_ratio={total_points / total_refined_boxes:.2f}")
    print(f"worst_verified_upper_stars_bound={worst_bound}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
