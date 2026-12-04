#!/usr/bin/env python3
"""Exact k=14 two-heavy-class quotient pilot for the Erdos23 H3 branch."""

from __future__ import annotations

import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

from h3_k14_pilot import (
    CUT_LIMIT,
    VERTEX_COUNT,
    all_same_side_costs,
    decode_graph6,
    encode_graph6,
    has_automorphism,
    heavy_vertex_orbits,
    is_maximal_triangle_free,
    is_twin_free,
    load_graphs,
    refined_colors,
)


def joint_orbits(adjacency: tuple[int, ...]):
    colors = refined_colors(adjacency)
    orbits = []
    for heavy_orbit in heavy_vertex_orbits(adjacency):
        heavy = heavy_orbit[0]
        fixed_colors = list(colors)
        fixed_colors[heavy] = max(colors) + 1
        remaining = set(range(len(adjacency))) - {heavy}
        while remaining:
            medium = min(remaining)
            medium_orbit = [
                vertex
                for vertex in sorted(remaining)
                if has_automorphism(adjacency, tuple(fixed_colors), medium, vertex)
            ]
            orbits.append((heavy, medium, heavy_orbit, medium_orbit))
            remaining.difference_update(medium_orbit)
    if sum(len(h) * len(m) for _, _, h, m in orbits) != len(adjacency) * (len(adjacency) - 1):
        raise RuntimeError("Joint orbits do not cover the ordered pairs")
    return orbits


def unordered_joint_orbits(adjacency: tuple[int, ...]):
    ordered = joint_orbits(adjacency)
    colors = refined_colors(adjacency)
    representatives = {
        vertex: heavy for heavy, _, heavy_orbit, _ in ordered for vertex in heavy_orbit
    }
    remaining = set(range(len(ordered)))
    result = []
    while remaining:
        index = min(remaining)
        remaining.remove(index)
        heavy, medium, heavy_orbit, medium_orbit = ordered[index]
        reverse_heavy = representatives[medium]
        reverse = [
            other
            for other, (h, m, _, _) in enumerate(ordered)
            if h == reverse_heavy
            and has_automorphism(adjacency, colors, medium, h, ((heavy, m),))
        ]
        if len(reverse) != 1:
            raise RuntimeError("Could not identify the unique reverse ordered orbit")
        reverse_index = reverse[0]
        ordered_size = len(heavy_orbit) * len(medium_orbit)
        if reverse_index == index:
            if ordered_size % 2:
                raise RuntimeError("Self-reverse ordered orbit has odd size")
            pair_size = ordered_size // 2
        else:
            if reverse_index not in remaining:
                raise RuntimeError("Reverse ordered orbit was already consumed")
            remaining.remove(reverse_index)
            pair_size = ordered_size
        result.append((heavy, medium, heavy_orbit, medium_orbit, pair_size))
    if sum(orbit[4] for orbit in result) != len(adjacency) * (len(adjacency) - 1) // 2:
        raise RuntimeError("Unordered orbits do not cover the vertex pairs")
    return result


def weighted_cut_cost(
    adjacency: tuple[int, ...], weights: tuple[int, ...], side: int
) -> int:
    return sum(
        weights[i] * weights[j]
        for i in range(len(adjacency))
        for j in range(i + 1, len(adjacency))
        if (adjacency[i] >> j) & 1 and ((side >> i) & 1) == ((side >> j) & 1)
    )


def minimum_two_heavy_cut(
    adjacency: tuple[int, ...], same_costs: list[int], heavy: int, medium: int,
    heavy_size: int = 8, medium_size: int = 2,
) -> tuple[int, int]:
    full = (1 << len(adjacency)) - 1
    best = None
    witness = 0
    for side in range(1 << len(adjacency)):
        if (side >> heavy) & 1:
            continue
        heavy_same = adjacency[heavy] & (full ^ side)
        medium_side = side if (side >> medium) & 1 else full ^ side
        medium_same = adjacency[medium] & medium_side
        cost = (
            same_costs[side]
            + (heavy_size - 1) * heavy_same.bit_count()
            + (medium_size - 1) * medium_same.bit_count()
            + (heavy_size - 1) * (medium_size - 1) * ((heavy_same >> medium) & 1)
        )
        if best is None or cost < best:
            best, witness = cost, side
    if best is None:
        raise RuntimeError("No cut assignments were evaluated")
    return best, witness


def template_map_witness(
    quotient: tuple[int, ...],
    heavy: int,
    medium: int,
    template: tuple[int, ...],
    heavy_size: int = 8,
    medium_size: int = 2,
) -> list[list[int]] | None:
    """Find a surjective homomorphism, represented by target labels per fiber."""
    target_n = len(template)
    full = (1 << target_n) - 1
    domains = {v: full for v in range(len(quotient)) if v not in (heavy, medium)}

    def finish(used: int, heavy_allowed: int, medium_allowed: int):
        medium_labels = [i for i in range(target_n) if (medium_allowed >> i) & 1]
        for size in range(1, min(medium_size, len(medium_labels)) + 1):
            for chosen in combinations(medium_labels, size):
                allowed = heavy_allowed
                if (quotient[heavy] >> medium) & 1:
                    for label in chosen:
                        allowed &= template[label]
                if not allowed:
                    continue
                missing = full & ~(used | sum(1 << label for label in chosen))
                if missing & ~allowed or missing.bit_count() > heavy_size:
                    continue
                heavy_labels = [i for i in range(target_n) if (missing >> i) & 1]
                if not heavy_labels:
                    heavy_labels = [(allowed & -allowed).bit_length() - 1]
                return (
                    heavy_labels + [heavy_labels[0]] * (heavy_size - len(heavy_labels)),
                    list(chosen) + [chosen[0]] * (medium_size - len(chosen)),
                    {},
                )
        return None

    def search(current: dict[int, int], used: int, heavy_allowed: int, medium_allowed: int):
        if not current:
            return finish(used, heavy_allowed, medium_allowed)
        possible = used | heavy_allowed | medium_allowed
        for domain in current.values():
            possible |= domain
        if possible != full:
            return None
        vertex = min(current, key=lambda v: (current[v].bit_count(), -quotient[v].bit_count(), v))
        domain = current[vertex]
        while domain:
            bit = domain & -domain
            domain ^= bit
            label = bit.bit_length() - 1
            next_heavy = heavy_allowed
            next_medium = medium_allowed
            if (quotient[heavy] >> vertex) & 1:
                next_heavy &= template[label]
            if (quotient[medium] >> vertex) & 1:
                next_medium &= template[label]
            if not next_heavy or not next_medium:
                continue
            next_domains = dict(current)
            del next_domains[vertex]
            for neighbor in next_domains:
                if (quotient[vertex] >> neighbor) & 1:
                    next_domains[neighbor] &= template[label]
            if any(not value for value in next_domains.values()):
                continue
            result = search(next_domains, used | bit, next_heavy, next_medium)
            if result is not None:
                heavy_labels, medium_labels, assignments = result
                assignments[vertex] = label
                return heavy_labels, medium_labels, assignments
        return None

    result = search(domains, 0, full, full)
    if result is None:
        return None
    heavy_labels, medium_labels, assignments = result
    witness = [[assignments[v]] if v not in (heavy, medium) else [] for v in range(len(quotient))]
    witness[heavy] = heavy_labels
    witness[medium] = medium_labels
    return witness


def validate_template_witness(
    adjacency: tuple[int, ...], template: tuple[int, ...],
    weights: tuple[int, ...], witness: list[list[int]]
) -> bool:
    return (
        len(witness) == len(adjacency)
        and all(len(witness[i]) == weights[i] for i in range(len(adjacency)))
        and {label for labels in witness for label in labels} == set(range(len(template)))
        and all(
            (template[a] >> b) & 1
            for i in range(len(adjacency))
            for j in range(i + 1, len(adjacency))
            if (adjacency[i] >> j) & 1
            for a in witness[i]
            for b in witness[j]
        )
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-results", type=Path, required=True)
    parser.add_argument("--templates", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profile", choices=("8,2", "7,3", "5,5"), default="8,2")
    args = parser.parse_args()
    heavy_size, medium_size = (int(value) for value in args.profile.split(","))

    raw = args.prior_results.read_bytes()
    prior = json.loads(raw)
    graph6_records = list(dict.fromkeys(result["graph6"] for result in prior["results"]))
    if len(graph6_records) != prior["twin_free_quotients"]:
        raise RuntimeError("Prior results do not contain the reported quotient catalogue")
    graphs = [decode_graph6(record) for record in graph6_records]
    if any(len(g) != VERTEX_COUNT or not is_maximal_triangle_free(g) or not is_twin_free(g) for g in graphs):
        raise RuntimeError("Prior results contain an invalid quotient")
    templates = load_graphs(args.templates, "")
    if len(templates) != 1 or len(templates[0]) != 9 or not is_maximal_triangle_free(templates[0]):
        raise RuntimeError("Expected exactly one order-9 maximal triangle-free template")
    template = templates[0]
    results = []
    for graph_index, graph in enumerate(graphs):
        same_costs = all_same_side_costs(graph)
        orbits = (
            unordered_joint_orbits(graph)
            if heavy_size == medium_size
            else [(*orbit, None) for orbit in joint_orbits(graph)]
        )
        for heavy, medium, heavy_orbit, medium_orbit, pair_size in orbits:
            weights = tuple(
                heavy_size if i == heavy else medium_size if i == medium else 1
                for i in range(len(graph))
            )
            cost, cut = minimum_two_heavy_cut(
                graph, same_costs, heavy, medium, heavy_size, medium_size
            )
            if weighted_cut_cost(graph, weights, cut) != cost:
                raise RuntimeError("Cut witness failed direct objective verification")
            mapping = template_map_witness(
                graph, heavy, medium, template, heavy_size, medium_size
            )
            if mapping is not None and not validate_template_witness(graph, template, weights, mapping):
                raise RuntimeError("Template-map witness failed direct verification")
            record = {
                "graph6": encode_graph6(graph),
                "input_index": graph_index,
                "heavy_vertex": heavy,
                "medium_vertex": medium,
                "heavy_orbit": heavy_orbit,
                "medium_stabilizer_orbit": medium_orbit,
                "min_cut_cost": cost,
                "side_one_mask": hex(cut),
                "cut_certified": cost <= CUT_LIMIT,
                "template_map_exists": mapping is not None,
                "template_map_witness": mapping,
            }
            if pair_size is not None:
                record["unordered_pair_orbit_size"] = pair_size
            results.append(record)
    exceptions = [r for r in results if not r["cut_certified"] and not r["template_map_exists"]]
    report = {
        "prior_results": str(args.prior_results),
        "prior_results_sha256": hashlib.sha256(raw).hexdigest(),
        "input_url": prior["input_url"],
        "input_graphs_from_prior": prior["input_graphs"],
        "twin_free_quotients": len(graphs),
        "template_graph6": encode_graph6(template),
        "weight_profile": [heavy_size, medium_size] + [1] * 12,
        "orbit_symmetry": "unordered" if heavy_size == medium_size else "ordered",
        "joint_placement_orbits": len(results),
        "template_map_instances": sum(r["template_map_exists"] for r in results),
        "cut_certified_instances": sum(r["cut_certified"] for r in results),
        "exceptions_over_17_without_template_map": len(exceptions),
        "minimum_stored_cut_cost": min(r["min_cut_cost"] for r in results),
        "maximum_stored_cut_cost": max(r["min_cut_cost"] for r in results),
        "exceptions": exceptions,
        "results": results,
    }
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(report, output, indent=2)
        output.write("\n")
    for key, value in report.items():
        if key not in {"results", "exceptions"}:
            print(f"{key}={value}")
    if exceptions:
        print(f"first_exception={json.dumps(exceptions[0])}")
    print(f"output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
