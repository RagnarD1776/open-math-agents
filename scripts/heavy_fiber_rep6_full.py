#!/usr/bin/env python3
"""Attempt a complete heavy-domain box cover for representative 6."""

import argparse
import json
from functools import lru_cache
from pathlib import Path

from heavy_fiber_box_pilot import N, TARGET, box_upper_stars
from heavy_fiber_pilot import best_cut, direct_cost, load_models


REPRESENTATIVE = 6
MASS = 22
MAX_NODES = 300_000


@lru_cache(maxsize=None)
def count_box(low, high):
    ways = [0] * (MASS + 1)
    ways[0] = 1
    for i in range(N):
        next_ways = [0] * (MASS + 1)
        for subtotal, count in enumerate(ways):
            if count:
                for value in range(low[i], high[i] + 1):
                    if subtotal + value <= MASS:
                        next_ways[subtotal + value] += count
        ways = next_ways
    return ways[MASS]


def tighten_box(low, high):
    sum_low = sum(low)
    sum_high = sum(high)
    tightened_low = tuple(
        max(low[i], MASS + high[i] - sum_high) for i in range(N)
    )
    tightened_high = tuple(
        min(high[i], MASS + low[i] - sum_low) for i in range(N)
    )
    if any(tightened_low[i] > tightened_high[i] for i in range(N)):
        return None
    return tightened_low, tightened_high


def heavy_roots():
    roots = []
    for first_heavy in range(N):
        low = [1] * N
        high = [10] * N
        for i in range(first_heavy):
            high[i] = 2
        low[first_heavy] = 3
        roots.append((tuple(low), tuple(high)))
    return roots


def split_coordinate(low, high, degree):
    candidates = [
        ((high[i] - low[i]) * (degree[i] + 1), high[i] - low[i], degree[i], -i, i)
        for i in range(N)
        if low[i] < high[i]
    ]
    return max(candidates)[-1] if candidates else None


def midpoint_vector(low, high, degree):
    vector = [(low[i] + high[i]) // 2 for i in range(N)]
    difference = MASS - sum(vector)
    order = sorted(
        range(N),
        key=lambda i: (
            (high[i] - vector[i]) * (degree[i] + 1),
            high[i] - vector[i],
            degree[i],
            -i,
        ),
        reverse=True,
    )
    if difference > 0:
        for i in order:
            addition = min(difference, high[i] - vector[i])
            vector[i] += addition
            difference -= addition
            if difference == 0:
                break
    elif difference < 0:
        for i in order:
            removal = min(-difference, vector[i] - low[i])
            vector[i] -= removal
            difference += removal
            if difference == 0:
                break
    if difference != 0:
        raise RuntimeError("Could not construct a feasible box probe")
    return tuple(vector)


class CounterexampleFound(Exception):
    def __init__(self, vector, cost, mask):
        self.vector = vector
        self.cost = cost
        self.mask = mask


class SearchLimitReached(Exception):
    pass


def generate_leaves(representative):
    edges, matrix = load_models()[representative]
    degree = [sum(row) for row in matrix]
    leaves = []
    counters = {
        "nodes": 0,
        "mask_searches": 0,
        "largest_sampled_minimum": -1,
        "largest_sampled_vector": None,
    }

    def visit(root_id, low, high, path, inherited_masks):
        counters["nodes"] += 1
        if counters["nodes"] > MAX_NODES:
            raise SearchLimitReached

        tightened = tighten_box(low, high)
        if tightened is None:
            return
        low, high = tightened
        vector_count = count_box(low, high)
        if vector_count == 0:
            return

        candidates = []
        seen_masks = set()
        for mask in inherited_masks:
            if mask not in seen_masks:
                bound, threshold, _ = box_upper_stars(matrix, low, high, mask)
                candidates.append((bound, threshold, mask))
                seen_masks.add(mask)

        candidates.sort()
        if candidates and candidates[0][0] <= TARGET:
            best_bound, threshold, best_mask = candidates[0]
            leaves.append(
                {
                    "root": root_id,
                    "path": path,
                    "low": list(low),
                    "high": list(high),
                    "mask": best_mask,
                    "threshold_t": threshold,
                    "upper_stars_bound": best_bound,
                    "vector_count": vector_count,
                }
            )
            return

        probe = midpoint_vector(low, high, degree)
        cost, mask = best_cut(edges, probe)
        counters["mask_searches"] += 1
        if direct_cost(matrix, probe, mask) != cost:
            raise RuntimeError(f"Mask evaluation mismatch at {probe}")
        if cost > counters["largest_sampled_minimum"]:
            counters["largest_sampled_minimum"] = cost
            counters["largest_sampled_vector"] = probe
        if cost > TARGET:
            raise CounterexampleFound(probe, cost, mask)
        if mask not in seen_masks:
            bound, threshold, _ = box_upper_stars(matrix, low, high, mask)
            candidates.append((bound, threshold, mask))
            seen_masks.add(mask)

        candidates.sort()
        if not candidates:
            raise RuntimeError("No mask candidates available for a feasible box")
        best_bound, threshold, best_mask = candidates[0]
        if best_bound <= TARGET:
            leaves.append(
                {
                    "root": root_id,
                    "path": path,
                    "low": list(low),
                    "high": list(high),
                    "mask": best_mask,
                    "threshold_t": threshold,
                    "upper_stars_bound": best_bound,
                    "vector_count": vector_count,
                }
            )
            return

        coordinate = split_coordinate(low, high, degree)
        if coordinate is None:
            raise CounterexampleFound(probe, cost, mask)
        pivot = (low[coordinate] + high[coordinate]) // 2
        left_high = list(high)
        left_high[coordinate] = pivot
        right_low = list(low)
        right_low[coordinate] = pivot + 1
        left_high = tuple(left_high)
        right_low = tuple(right_low)

        left_count = count_box(low, left_high)
        right_count = count_box(right_low, high)
        if left_count + right_count != vector_count:
            raise RuntimeError("A split failed to partition the feasible vectors")

        next_masks = tuple(mask for _, _, mask in candidates[:2])
        if left_count:
            visit(root_id, low, left_high, path + "L", next_masks)
        if right_count:
            visit(root_id, right_low, high, path + "R", next_masks)

    roots = heavy_roots()
    root_counts = [count_box(low, high) for low, high in roots]
    for root_id, (low, high) in enumerate(roots):
        visit(root_id, low, high, "", ())
        print(
            f"rep={representative} root={root_id} "
            f"root_vectors={root_counts[root_id]} "
            f"leaves_so_far={len(leaves)} nodes={counters['nodes']} "
            f"mask_searches={counters['mask_searches']}",
            flush=True,
        )
    return edges, matrix, roots, root_counts, leaves, counters


def replay_leaf_path(root_low, root_high, path, degree):
    low, high = root_low, root_high
    for side in path:
        tightened = tighten_box(low, high)
        if tightened is None:
            raise RuntimeError("Certificate path enters an infeasible box")
        low, high = tightened
        coordinate = split_coordinate(low, high, degree)
        if coordinate is None:
            raise RuntimeError("Certificate path splits a singleton")
        pivot = (low[coordinate] + high[coordinate]) // 2
        if side == "L":
            high = tuple(
                pivot if i == coordinate else high[i] for i in range(N)
            )
        elif side == "R":
            low = tuple(
                pivot + 1 if i == coordinate else low[i] for i in range(N)
            )
        else:
            raise RuntimeError(f"Unknown path step {side}")
    tightened = tighten_box(low, high)
    if tightened is None:
        raise RuntimeError("Certificate leaf is infeasible")
    return tightened


def validate_certificate(certificate, representative):
    _, matrix = load_models()[representative]
    degree = [sum(row) for row in matrix]
    roots = heavy_roots()
    root_counts = [count_box(low, high) for low, high in roots]
    leaves = certificate["boxes"]
    paths_by_root = [[] for _ in roots]
    counts_by_root = [0] * len(roots)
    worst_bound = 0

    for box in leaves:
        root_id = box["root"]
        if not 0 <= root_id < len(roots):
            raise RuntimeError("Invalid root index in certificate")
        path = box["path"]
        expected = replay_leaf_path(*roots[root_id], path, degree)
        low, high = tuple(box["low"]), tuple(box["high"])
        if expected != (low, high):
            raise RuntimeError(f"Leaf path does not reconstruct box {path}")
        if count_box(low, high) != box["vector_count"]:
            raise RuntimeError("Leaf vector count mismatch")
        bound, threshold, _ = box_upper_stars(
            matrix, low, high, box["mask"]
        )
        if bound != box["upper_stars_bound"] or bound > TARGET:
            raise RuntimeError("Leaf fails its upper_stars bound")
        if threshold != box["threshold_t"]:
            raise RuntimeError("Leaf threshold mismatch")
        paths_by_root[root_id].append(path)
        counts_by_root[root_id] += box["vector_count"]
        worst_bound = max(worst_bound, bound)

    for root_id, paths in enumerate(paths_by_root):
        path_set = set(paths)
        if len(path_set) != len(paths):
            raise RuntimeError(f"Duplicate leaf path under root {root_id}")
        for path in paths:
            if any(path[:i] in path_set for i in range(len(path))):
                raise RuntimeError(f"Leaf paths overlap under root {root_id}")
        if counts_by_root[root_id] != root_counts[root_id]:
            raise RuntimeError(f"Root {root_id} coverage count mismatch")

    total = sum(root_counts)
    if total != 293_215:
        raise RuntimeError(f"Heavy-domain cardinality mismatch: {total}")
    if certificate["summary"]["vectors_covered"] != total:
        raise RuntimeError("Certificate total coverage mismatch")
    if certificate["summary"]["boxes"] != len(leaves):
        raise RuntimeError("Certificate box count mismatch")
    if certificate["summary"]["worst_verified_bound"] != worst_bound:
        raise RuntimeError("Certificate worst-bound mismatch")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--representative", type=int, default=REPRESENTATIVE)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 0 <= args.representative < 24:
        parser.error("representative must be between 0 and 23")
    output = args.output or Path(__file__).with_name(
        f"heavy_fiber_rep{args.representative}_full_certificate.json"
    )

    try:
        edges, matrix, roots, root_counts, leaves, counters = generate_leaves(
            args.representative
        )
    except CounterexampleFound as error:
        print("RESULT=counterexample_found")
        print(f"representative={args.representative}")
        print(f"vector={error.vector}")
        print(f"minimum_cost={error.cost}")
        print(f"mask=0x{error.mask:04x}")
        return 2
    except SearchLimitReached:
        print("RESULT=search_limit_reached")
        print(f"representative={args.representative}")
        return 3

    total_vectors = sum(root_counts)
    certificate = {
        "format": "heavy-fiber-upper-stars-box-cover-v1",
        "representative": args.representative,
        "target_bound": TARGET,
        "domain": {
            "total_mass": MASS,
            "positive_coordinates": True,
            "heavy_condition": "at least one coordinate is >= 3",
            "partition": "first coordinate with value >= 3",
            "root_count": len(roots),
            "root_vector_counts": root_counts,
        },
        "summary": {
            "vectors_covered": total_vectors,
            "boxes": len(leaves),
            "worst_verified_bound": max(
                box["upper_stars_bound"] for box in leaves
            ),
            "uncovered_vectors": 0,
            "counterexamples": 0,
            "search_nodes": counters["nodes"],
            "exact_mask_searches": counters["mask_searches"],
            "largest_sampled_minimum": counters["largest_sampled_minimum"],
            "largest_sampled_vector": list(counters["largest_sampled_vector"]),
        },
        "roots": [
            {"id": root_id, "low": list(low), "high": list(high)}
            for root_id, (low, high) in enumerate(roots)
        ],
        "boxes": leaves,
    }
    output.write_text(json.dumps(certificate, separators=(",", ":")) + "\n", encoding="utf-8")
    persisted = json.loads(output.read_text(encoding="utf-8"))
    validate_certificate(persisted, args.representative)
    summary = persisted["summary"]
    print("RESULT=complete_representative_certificate")
    print(f"representative={args.representative}")
    print(f"total_vectors_covered={total_vectors}")
    print(f"final_box_count={summary['boxes']}")
    print(f"largest_verified_bound={summary['worst_verified_bound']}")
    print(f"uncovered_vectors={summary['uncovered_vectors']}")
    print(f"counterexamples={summary['counterexamples']}")
    print(f"exact_mask_searches={summary['exact_mask_searches']}")
    print(f"largest_sampled_minimum={summary['largest_sampled_minimum']}")
    print(f"largest_sampled_vector={summary['largest_sampled_vector']}")
    print(f"certificate_file={output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
