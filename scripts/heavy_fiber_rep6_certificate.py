#!/usr/bin/env python3
"""Generate and validate a box certificate for one heavy-fiber region."""

import json
from pathlib import Path

from heavy_fiber_box_pilot import (
    N,
    TARGET,
    box_upper_stars,
    region_bounds,
    region_points,
)
from heavy_fiber_box_scaling import refine_box
from heavy_fiber_pilot import best_cut, direct_cost, direct_minimum, load_models


REPRESENTATIVE = 6
CENTER = (2, 1, 1, 1, 1, 1, 3, 2, 2, 2, 2, 2, 2)
RADIUS = 2
OUTPUT = Path(__file__).with_name("heavy_fiber_rep6_certificate.json")


def create_certificate():
    edges, matrix = load_models()[REPRESENTATIVE]
    region_low, region_high = region_bounds(CENTER, RADIUS)
    points = region_points(region_low, region_high)
    groups = {}
    pointwise = []
    largest_cost = -1
    largest_case = None
    counterexamples = []

    for vector in points:
        cost, mask = best_cut(edges, vector)
        if direct_cost(matrix, vector, mask) != cost:
            raise RuntimeError(f"Reported mask cost disagrees for {vector}")
        if cost > largest_cost:
            largest_cost = cost
            largest_case = (vector, mask)
        if cost > TARGET:
            counterexamples.append((vector, cost, mask))
        groups.setdefault(mask, []).append((vector, cost))
        pointwise.append((vector, cost, mask))

    if counterexamples:
        return None, {
            "vectors_covered": len(points),
            "counterexamples": counterexamples,
            "largest_cost": largest_cost,
        }

    leaves = [
        leaf
        for mask, cases in sorted(groups.items())
        for leaf in refine_box(cases, mask, matrix)
    ]

    certificate_boxes = []
    assigned_cases = 0
    for leaf in leaves:
        mask = leaf["mask"]
        low = tuple(leaf["low"])
        high = tuple(leaf["high"])
        bound, threshold, tightened_high = box_upper_stars(
            matrix, low, high, mask
        )
        if bound > TARGET or bound != leaf["bound"]:
            raise RuntimeError(f"Invalid leaf bound for mask {mask:#x}")
        if threshold != leaf["threshold"]:
            raise RuntimeError(f"Threshold mismatch for mask {mask:#x}")
        count = len(leaf["cases"])
        assigned_cases += count
        certificate_boxes.append(
            {
                "low": list(low),
                "high": list(high),
                "mask": mask,
                "threshold_t": threshold,
                "upper_stars_bound": bound,
                "assigned_point_cases": count,
                "tightened_high": list(tightened_high),
            }
        )

    uncovered = [
        vector
        for vector in points
        if not any(
            all(
                box["low"][i] <= vector[i] <= box["high"][i]
                for i in range(N)
            )
            for box in certificate_boxes
        )
    ]
    if uncovered:
        raise RuntimeError(f"Certificate leaves {len(uncovered)} vectors uncovered")
    if assigned_cases != len(points):
        raise RuntimeError(
            f"Leaf assignment count {assigned_cases} != region size {len(points)}"
        )
    if largest_case is not None and direct_minimum(matrix, largest_case[0]) != largest_cost:
        raise RuntimeError("Independent direct minimum check failed")

    certificate = {
        "format": "heavy-fiber-upper-stars-box-cover-v1",
        "representative": REPRESENTATIVE,
        "target_bound": TARGET,
        "domain": {
            "total_mass": 22,
            "positive_coordinates": True,
            "heavy_condition": "at least one coordinate is >= 3",
            "region_center": list(CENTER),
            "radius": RADIUS,
            "region_low": list(region_low),
            "region_high": list(region_high),
        },
        "summary": {
            "vectors_covered": len(points),
            "boxes": len(certificate_boxes),
            "assigned_point_cases": assigned_cases,
            "worst_verified_bound": max(
                box["upper_stars_bound"] for box in certificate_boxes
            ),
            "largest_pointwise_minimum": largest_cost,
            "largest_pointwise_vector": list(largest_case[0]),
            "largest_pointwise_mask": largest_case[1],
            "uncovered_vectors": 0,
            "counterexamples": 0,
        },
        "boxes": certificate_boxes,
    }
    return certificate, {
        "vectors_covered": len(points),
        "counterexamples": counterexamples,
        "largest_cost": largest_cost,
    }


def validate_persisted_certificate(certificate):
    edges, matrix = load_models()[REPRESENTATIVE]
    region_low, region_high = region_bounds(CENTER, RADIUS)
    low, high = region_low, region_high
    points = region_points(low, high)
    boxes = certificate["boxes"]
    summary = certificate["summary"]
    if certificate["representative"] != REPRESENTATIVE:
        raise RuntimeError("Persisted certificate has the wrong representative")
    if summary["boxes"] != len(boxes):
        raise RuntimeError("Persisted box count mismatch")
    if sum(box["assigned_point_cases"] for box in boxes) != len(points):
        raise RuntimeError("Persisted assigned-case count mismatch")
    if any(
        box["low"][i] < region_low[i] or box["high"][i] > region_high[i]
        for box in boxes
        for i in range(N)
    ):
        raise RuntimeError("Persisted box extends outside the selected region")
    recomputed_worst = 0
    for box in boxes:
        if len(box["low"]) != N or len(box["high"]) != N:
            raise RuntimeError("Persisted box has the wrong dimension")
        bound, threshold, tightened_high = box_upper_stars(
            matrix, tuple(box["low"]), tuple(box["high"]), box["mask"]
        )
        if bound != box["upper_stars_bound"] or bound > TARGET:
            raise RuntimeError("Persisted box fails its upper_stars bound")
        if threshold != box["threshold_t"]:
            raise RuntimeError("Persisted box has the wrong threshold")
        if list(tightened_high) != box["tightened_high"]:
            raise RuntimeError("Persisted tightened upper bounds disagree")
        recomputed_worst = max(recomputed_worst, bound)

    uncovered = [
        vector
        for vector in points
        if not any(
            all(
                box["low"][i] <= vector[i] <= box["high"][i]
                for i in range(N)
            )
            for box in boxes
        )
    ]
    if uncovered:
        raise RuntimeError(f"Persisted certificate misses {len(uncovered)} vectors")
    if summary["vectors_covered"] != len(points):
        raise RuntimeError("Persisted region cardinality mismatch")
    if summary["uncovered_vectors"] != 0:
        raise RuntimeError("Persisted certificate reports uncovered vectors")
    if summary["counterexamples"] != 0:
        raise RuntimeError("Persisted certificate reports counterexamples")
    if summary["worst_verified_bound"] != recomputed_worst:
        raise RuntimeError("Persisted worst bound mismatch")


def main():
    certificate, result = create_certificate()
    if certificate is None:
        print("RESULT=counterexample_found")
        print(f"vectors_examined={result['vectors_covered']}")
        print(f"counterexamples={result['counterexamples']}")
        return 1

    OUTPUT.write_text(json.dumps(certificate, indent=2) + "\n", encoding="utf-8")
    persisted = json.loads(OUTPUT.read_text(encoding="utf-8"))
    validate_persisted_certificate(persisted)
    summary = persisted["summary"]
    print("RESULT=complete_region_certificate")
    print(f"representative={REPRESENTATIVE}")
    print(f"region_low={persisted['domain']['region_low']}")
    print(f"region_high={persisted['domain']['region_high']}")
    print(f"vectors_covered={summary['vectors_covered']}")
    print(f"boxes_generated={summary['boxes']}")
    print(f"worst_verified_bound={summary['worst_verified_bound']}")
    print(f"largest_pointwise_minimum={summary['largest_pointwise_minimum']}")
    print(f"largest_pointwise_vector={summary['largest_pointwise_vector']}")
    print(f"largest_pointwise_mask=0x{summary['largest_pointwise_mask']:04x}")
    print(f"uncovered_vectors={summary['uncovered_vectors']}")
    print(f"counterexamples={summary['counterexamples']}")
    print(f"certificate_file={OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
