#!/usr/bin/env python3
"""Box-compression validation around high-cost and max-mass vectors."""

from heavy_fiber_extremal import edge_mass_maxima, structural_vectors
from heavy_fiber_pilot import (
    best_cut,
    direct_cost,
    direct_minimum,
    load_models,
    targeted_vectors,
)
from heavy_fiber_box_pilot import N, TARGET, box_upper_stars, region_bounds, region_points
from heavy_fiber_box_scaling import refine_box


RADIUS = 2


def candidate_vectors(edges, matrix):
    _, maximizers, top_vectors, near_vectors = edge_mass_maxima(edges)
    candidates = set(maximizers)
    candidates.update(top_vectors)
    candidates.update(near_vectors)
    candidates.update(structural_vectors(matrix))
    candidates.update(vector for vector, _ in targeted_vectors(matrix))
    return maximizers, candidates


def box_groups(points, pointwise, matrix):
    groups = {}
    for vector in points:
        _, mask = pointwise[vector]
        groups.setdefault(mask, []).append((vector, pointwise[vector][0]))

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
    return boxes


def main():
    models = load_models()
    summaries = []
    regional_case_count = 0
    unique_region_cases = 0
    total_direct_vectors = 0
    total_direct_boxes = 0
    total_refined_boxes = 0
    total_refined_vectors = 0
    worst_verified_bound = 0
    seed_case_count = 0
    region_cache_misses = 0

    for rep, (edges, matrix) in enumerate(models):
        maximizers, seeds = candidate_vectors(edges, matrix)
        seed_case_count += len(seeds)
        pointwise = {}
        high_cost_center = None
        high_cost_value = -1
        for vector in seeds:
            cost, mask = best_cut(edges, vector)
            pointwise[vector] = (cost, mask)
            if direct_cost(matrix, vector, mask) != cost:
                raise RuntimeError(f"Mask cost mismatch at rep {rep}, {vector}")
            if cost > high_cost_value:
                high_cost_center = vector
                high_cost_value = cost

        centers = (
            ("high_cost", high_cost_center, high_cost_value),
            ("max_edge_mass", maximizers[0], None),
        )
        rep_vectors = set()
        rep_rows = []
        for kind, center, seed_cost in centers:
            low, high = region_bounds(center, RADIUS)
            points = region_points(low, high)
            regional_case_count += len(points)
            rep_vectors.update(points)
            for vector in points:
                if vector not in pointwise:
                    pointwise[vector] = best_cut(edges, vector)
                    region_cache_misses += 1
                cost, mask = pointwise[vector]
                if direct_cost(matrix, vector, mask) != cost:
                    raise RuntimeError(
                        f"Pointwise mask cost mismatch at rep {rep}, {vector}"
                    )

            boxes = box_groups(points, pointwise, matrix)
            direct_boxes = [box for box in boxes if box["bound"] <= TARGET]
            direct_vectors = sum(len(box["cases"]) for box in direct_boxes)
            refined = [
                leaf
                for box in boxes
                for leaf in refine_box(box["cases"], box["mask"], matrix)
            ]
            refined_vectors = sum(len(box["cases"]) for box in refined)
            if refined_vectors != len(points):
                raise RuntimeError(f"Refinement lost cases at rep {rep}, {kind}")
            if any(box["bound"] > TARGET for box in refined):
                raise RuntimeError(f"Uncertified refined box at rep {rep}, {kind}")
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
                raise RuntimeError(f"Refined boxes fail coverage at rep {rep}, {kind}")

            hardest = max(points, key=lambda vector: pointwise[vector][0])
            hardest_cost, hardest_mask = pointwise[hardest]
            if direct_minimum(matrix, hardest) != hardest_cost:
                raise RuntimeError(f"Direct minimum mismatch at rep {rep}, {kind}")
            if hardest_cost > TARGET:
                raise RuntimeError(
                    f"Cost exceeds target at rep={rep}, kind={kind}: {hardest}"
                )

            worst = max(box["bound"] for box in refined)
            worst_verified_bound = max(worst_verified_bound, worst)
            total_direct_vectors += direct_vectors
            total_direct_boxes += len(direct_boxes)
            total_refined_vectors += refined_vectors
            total_refined_boxes += len(refined)
            direct_fraction = direct_vectors / len(points)
            ratio = len(points) / len(refined)
            rep_rows.append(
                {
                    "kind": kind,
                    "center": center,
                    "seed_cost": seed_cost,
                    "points": len(points),
                    "clusters": len(boxes),
                    "direct_boxes": len(direct_boxes),
                    "direct_vectors": direct_vectors,
                    "direct_fraction": direct_fraction,
                    "refined_boxes": len(refined),
                    "compression": ratio,
                    "worst": worst,
                    "raw_worst": max(box["bound"] for box in boxes),
                }
            )

        unique_region_cases += len(rep_vectors)
        summaries.append((rep, rep_rows))

    for rep, rows in summaries:
        for row in rows:
            label = "HC" if row["kind"] == "high_cost" else "MM"
            print(
                f"rep={rep:02d} kind={label} center={row['center']} "
                f"seed_cost={row['seed_cost']} vectors={row['points']} "
                f"clusters={row['clusters']} direct_boxes={row['direct_boxes']} "
                f"direct_vectors={row['direct_vectors']} "
                f"direct_fraction={row['direct_fraction']:.3f} "
                f"refined_boxes={row['refined_boxes']} "
                f"compression={row['compression']:.2f} "
                f"raw_worst={row['raw_worst']} "
                f"verified_worst={row['worst']}"
            )

    print(f"representatives_tested={len(models)}")
    print(f"regions_tested={2 * len(models)}")
    print(f"region_vector_sum={regional_case_count}")
    print(f"unique_region_vectors={unique_region_cases}")
    print(f"direct_certified_vectors={total_direct_vectors}")
    print(f"direct_certified_boxes={total_direct_boxes}")
    print(f"direct_certified_fraction={total_direct_vectors / regional_case_count:.3f}")
    print(f"refined_certified_vectors={total_refined_vectors}")
    print(f"refined_boxes={total_refined_boxes}")
    print(f"refined_compression_ratio={total_refined_vectors / total_refined_boxes:.2f}")
    print(f"worst_verified_bound={worst_verified_bound}")
    print(f"seed_candidate_cases={seed_case_count}")
    print(f"new_region_mask_evaluations={region_cache_misses}")
    print(f"total_exact_mask_evaluations={seed_case_count + region_cache_misses}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
