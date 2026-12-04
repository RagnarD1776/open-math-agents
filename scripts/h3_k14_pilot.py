#!/usr/bin/env python3
"""Exact k=14, (9,1,...,1) quotient pilot for the Erdos23 H3 branch."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.request import urlopen


GRAPH_LIST_URL = "https://houseofgraphs.org/data/mtf/MTF_N14.g6"
VERTEX_COUNT = 14
HEAVY_SIZE = 9
CUT_LIMIT = 17


def decode_graph6(line: str) -> tuple[int, ...]:
    text = line.strip()
    if not text or text.startswith(">>"):
        raise ValueError(f"Not a graph6 record: {line!r}")
    n = ord(text[0]) - 63
    if not 0 <= n <= 62:
        raise ValueError("Only one-byte graph6 orders are supported")
    values = [ord(char) - 63 for char in text[1:]]
    if any(value < 0 or value > 63 for value in values):
        raise ValueError(f"Invalid graph6 data: {line!r}")
    expected = (n * (n - 1) // 2 + 5) // 6
    if len(values) != expected:
        raise ValueError(
            f"Order {n} needs {expected} graph6 bytes, got {len(values)}"
        )

    adjacency = [0] * n
    bit_index = 0
    for j in range(1, n):
        for i in range(j):
            byte = values[bit_index // 6]
            edge = (byte >> (5 - bit_index % 6)) & 1
            if edge:
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i
            bit_index += 1
    return tuple(adjacency)


def encode_graph6(adjacency: tuple[int, ...]) -> str:
    n = len(adjacency)
    if n > 62:
        raise ValueError("Only one-byte graph6 orders are supported")
    bits = [
        (adjacency[i] >> j) & 1
        for j in range(1, n)
        for i in range(j)
    ]
    while len(bits) % 6:
        bits.append(0)
    values = []
    for start in range(0, len(bits), 6):
        value = 0
        for bit in bits[start : start + 6]:
            value = (value << 1) | bit
        values.append(chr(value + 63))
    return chr(n + 63) + "".join(values)


def load_graphs(path: Path | None, url: str) -> list[tuple[int, ...]]:
    if path is None:
        with urlopen(url, timeout=60) as response:
            content = response.read().decode("ascii")
    else:
        content = path.read_text(encoding="ascii")
    records = [
        line.strip()
        for line in content.splitlines()
        if line.strip() and not line.startswith(">>")
    ]
    return [decode_graph6(record) for record in records]


def is_maximal_triangle_free(adjacency: tuple[int, ...]) -> bool:
    n = len(adjacency)
    for i in range(n):
        neighbors = adjacency[i]
        for j in range(i + 1, n):
            adjacent = (neighbors >> j) & 1
            if adjacent and adjacency[j] & neighbors:
                return False
            if not adjacent and not (adjacency[j] & neighbors):
                return False
    return True


def is_twin_free(adjacency: tuple[int, ...]) -> bool:
    return len(set(adjacency)) == len(adjacency)


def refined_colors(adjacency: tuple[int, ...]) -> tuple[int, ...]:
    colors = tuple(mask.bit_count() for mask in adjacency)
    while True:
        signatures = [
            (colors[i], tuple(sorted(colors[j] for j in range(len(adjacency))
                                     if (adjacency[i] >> j) & 1)))
            for i in range(len(adjacency))
        ]
        palette = {signature: color for color, signature in enumerate(sorted(set(signatures)))}
        new_colors = tuple(palette[signature] for signature in signatures)
        if new_colors == colors:
            return colors
        colors = new_colors


def has_automorphism(
    adjacency: tuple[int, ...], colors: tuple[int, ...], source: int, target: int,
    additional_mapping: tuple[tuple[int, int], ...] = (),
) -> bool:
    if colors[source] != colors[target]:
        return False
    n = len(adjacency)
    mapping = {source: target}
    used = {target}
    for vertex, candidate in additional_mapping:
        if vertex in mapping:
            if mapping[vertex] != candidate:
                return False
            continue
        if candidate in used or colors[vertex] != colors[candidate]:
            return False
        if any(
            ((adjacency[vertex] >> old) & 1)
            != ((adjacency[candidate] >> mapped) & 1)
            for old, mapped in mapping.items()
        ):
            return False
        mapping[vertex] = candidate
        used.add(candidate)

    def candidates(vertex: int) -> list[int]:
        result = []
        for candidate in range(n):
            if candidate in used or colors[candidate] != colors[vertex]:
                continue
            if all(
                ((adjacency[vertex] >> old) & 1)
                == ((adjacency[candidate] >> mapped) & 1)
                for old, mapped in mapping.items()
            ):
                result.append(candidate)
        return result

    def search() -> bool:
        if len(mapping) == n:
            return True
        choices = []
        for vertex in range(n):
            if vertex in mapping:
                continue
            possible = candidates(vertex)
            if not possible:
                return False
            choices.append((len(possible), -adjacency[vertex].bit_count(), vertex, possible))
        _, _, vertex, possible = min(choices)
        for candidate in possible:
            mapping[vertex] = candidate
            used.add(candidate)
            if search():
                return True
            used.remove(candidate)
            del mapping[vertex]
        return False

    return search()


def heavy_vertex_orbits(adjacency: tuple[int, ...]) -> list[list[int]]:
    colors = refined_colors(adjacency)
    remaining = set(range(len(adjacency)))
    orbits = []
    while remaining:
        representative = min(remaining)
        orbit = [
            vertex
            for vertex in sorted(remaining)
            if has_automorphism(adjacency, colors, representative, vertex)
        ]
        orbits.append(orbit)
        remaining.difference_update(orbit)
    return orbits


def all_same_side_costs(adjacency: tuple[int, ...]) -> list[int]:
    n = len(adjacency)
    costs = [0] * (1 << n)
    costs[0] = sum(mask.bit_count() for mask in adjacency) // 2
    for subset in range(1, 1 << n):
        bit = subset & -subset
        vertex = bit.bit_length() - 1
        previous = subset ^ bit
        neighbors_already_inside = (adjacency[vertex] & previous).bit_count()
        degree = adjacency[vertex].bit_count()
        costs[subset] = (
            costs[previous] + 2 * neighbors_already_inside - degree
        )
    return costs


def minimum_weighted_cut(
    adjacency: tuple[int, ...], same_costs: list[int], heavy: int
) -> tuple[int, int]:
    n = len(adjacency)
    minimum = None
    witness = 0
    heavy_neighbors = adjacency[heavy]
    for side_one in range(1 << n):
        if (side_one >> heavy) & 1:
            continue
        heavy_same_count = (
            heavy_neighbors & ~side_one & ((1 << n) - 1)
        ).bit_count()
        cost = same_costs[side_one] + (HEAVY_SIZE - 1) * heavy_same_count
        if minimum is None or cost < minimum:
            minimum = cost
            witness = side_one
    if minimum is None:
        raise RuntimeError("No cut assignments were evaluated")
    return minimum, witness


def direct_weighted_cost(
    adjacency: tuple[int, ...], heavy: int, side_one: int
) -> int:
    total = 0
    for i, neighbors in enumerate(adjacency):
        for j in range(i + 1, len(adjacency)):
            if not ((neighbors >> j) & 1):
                continue
            same_side = ((side_one >> i) & 1) == ((side_one >> j) & 1)
            if same_side:
                total += HEAVY_SIZE if i == heavy or j == heavy else 1
    return total


def template_map_exists(
    quotient: tuple[int, ...], heavy: int, template: tuple[int, ...]
) -> bool:
    """Test a surjective homomorphism from the weighted blow-up to template."""
    n = len(quotient)
    target_n = len(template)
    full_target = (1 << target_n) - 1
    singleton_vertices = [v for v in range(n) if v != heavy]
    domains = {v: full_target for v in singleton_vertices}

    def search(current_domains: dict[int, int], used: int, heavy_allowed: int) -> bool:
        if not current_domains:
            missing = full_target & ~used
            return bool(heavy_allowed) and (missing & ~heavy_allowed) == 0

        for label in range(target_n):
            bit = 1 << label
            if (used & bit) == 0 and not any(
                domain & bit for domain in current_domains.values()
            ) and (heavy_allowed & bit) == 0:
                return False

        vertex = min(
            current_domains,
            key=lambda v: (
                current_domains[v].bit_count(),
                -quotient[v].bit_count(),
                v,
            ),
        )
        domain = current_domains[vertex]
        while domain:
            bit = domain & -domain
            domain ^= bit
            label = bit.bit_length() - 1
            next_allowed = heavy_allowed
            if (quotient[heavy] >> vertex) & 1:
                next_allowed &= template[label]
                if not next_allowed:
                    continue

            next_domains = dict(current_domains)
            del next_domains[vertex]
            valid = True
            for neighbor in list(next_domains):
                if (quotient[vertex] >> neighbor) & 1:
                    next_domains[neighbor] &= template[label]
                    if not next_domains[neighbor]:
                        valid = False
                        break
            if not valid:
                continue
            if search(next_domains, used | bit, next_allowed):
                return True
        return False

    return search(domains, 0, full_target)


def graph_record(adjacency: tuple[int, ...], heavy: int, template_maps: list[bool | None]):
    same_costs = all_same_side_costs(adjacency)
    cost, witness = minimum_weighted_cut(adjacency, same_costs, heavy)
    if direct_weighted_cost(adjacency, heavy, witness) != cost:
        raise RuntimeError("Cut witness failed direct objective verification")
    return {
        "graph6": encode_graph6(adjacency),
        "heavy_vertex": heavy,
        "min_cut_cost": cost,
        "side_one_mask": hex(witness),
        "cut_certified": cost <= CUT_LIMIT,
        "template_map_exists": template_maps[0] if len(template_maps) == 1 else None,
        "template_map_by_target": template_maps,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graphs", type=Path, help="Local graph6 list; defaults to House of Graphs")
    parser.add_argument("--graph-url", default=GRAPH_LIST_URL)
    parser.add_argument(
        "--templates",
        type=Path,
        help="graph6 file containing the exact target template graph(s)",
    )
    parser.add_argument(
        "--cuts-only",
        action="store_true",
        help="Run the cut census without the template-map CSP",
    )
    parser.add_argument("--output", type=Path, help="Write full per-instance JSON output")
    args = parser.parse_args()
    if not args.cuts_only and args.templates is None:
        parser.error("Provide --templates with the exact template graph(s), or use --cuts-only")

    graphs = load_graphs(args.graphs, args.graph_url)
    templates = [] if args.cuts_only else load_graphs(args.templates, "")
    if any(len(graph) != VERTEX_COUNT for graph in graphs):
        raise RuntimeError("The input list contains a graph whose order is not 14")
    if any(len(graph) != 9 for graph in templates):
        raise RuntimeError("Every template must have order 9")
    if any(not is_maximal_triangle_free(graph) for graph in templates):
        raise RuntimeError("A supplied template is not maximal triangle-free")

    valid_graphs = [
        graph for graph in graphs if is_maximal_triangle_free(graph)
    ]
    quotients = [graph for graph in valid_graphs if is_twin_free(graph)]
    invalid_mtf = len(graphs) - len(valid_graphs)
    results = []
    orbit_count = 0
    template_map_instances = 0
    cut_certified = 0
    exceptions = []

    for graph_index, graph in enumerate(quotients):
        orbits = heavy_vertex_orbits(graph)
        orbit_count += len(orbits)
        for orbit in orbits:
            heavy = orbit[0]
            maps = (
                [any(template_map_exists(graph, heavy, template) for template in templates)]
                if templates
                else [None]
            )
            result = graph_record(graph, heavy, maps)
            result["input_index"] = graph_index
            result["heavy_orbit"] = orbit
            results.append(result)
            template_map_instances += int(maps[0] is True)
            cut_certified += int(result["cut_certified"])
            if result["min_cut_cost"] > CUT_LIMIT and maps[0] is not True:
                exceptions.append(result)

    report = {
        "input_url": args.graph_url if args.graphs is None else str(args.graphs),
        "input_graphs": len(graphs),
        "input_mtf_count": len(valid_graphs),
        "rejected_non_mtf": invalid_mtf,
        "twin_free_quotients": len(quotients),
        "heavy_placement_orbits": orbit_count,
        "template_targets": len(templates),
        "template_map_instances": template_map_instances if templates else None,
        "cut_certified_instances": cut_certified,
        "instances": len(results),
        "exceptions_over_17_without_template_map": len(exceptions) if templates else None,
        "exceptions": exceptions,
        "results": results,
    }
    if args.output is not None:
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    for key, value in report.items():
        if key not in {"results", "exceptions"}:
            print(f"{key}={value}")
    for exception in exceptions:
        print(
            "EXCEPTION "
            f"graph6={exception['graph6']} heavy={exception['heavy_vertex']} "
            f"cost={exception['min_cut_cost']} "
            f"template_map={exception['template_map_exists']}"
        )
    if args.output is not None:
        print(f"output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
