import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from heavy_fiber_pilot import load_models


N = 13
MASS = 22
TARGET = 17


def tighten(low, high):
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


def split_coordinate(low, high, degree):
    candidates = [
        (
            (high[i] - low[i]) * (degree[i] + 1),
            high[i] - low[i],
            degree[i],
            -i,
            i,
        )
        for i in range(N)
        if low[i] < high[i]
    ]
    return max(candidates)[-1] if candidates else None


def build_module(representative):
    script_dir = Path(__file__).resolve().parent
    certificate_path = (
        ROOT
        / "scripts"
        / f"heavy_fiber_rep{representative}_full_certificate.json"
    )
    certificate = json.loads(certificate_path.read_text(encoding="utf-8"))
    if certificate["format"] != "heavy-fiber-upper-stars-box-cover-v1":
        raise ValueError(f"Unexpected certificate format: {certificate_path}")
    if certificate["representative"] != representative:
        raise ValueError(f"Representative mismatch: {certificate_path}")
    if certificate["target_bound"] != TARGET:
        raise ValueError(f"Unexpected target bound: {certificate_path}")
    if certificate["domain"]["root_count"] != N:
        raise ValueError(f"Unexpected root count: {certificate_path}")

    matrix = load_models()[representative][1]
    degree = [sum(row) for row in matrix]
    boxes_by_root = [{} for _ in range(N)]
    for box in certificate["boxes"]:
        root = box["root"]
        path = box["path"]
        if root not in range(N) or any(side not in "LR" for side in path):
            raise ValueError(f"Invalid root/path: root={root}, path={path!r}")
        if path in boxes_by_root[root]:
            raise ValueError(f"Duplicate leaf path: root={root}, path={path!r}")
        boxes_by_root[root][path] = box

    stats = {"nodes": 0, "leaves": 0, "empty": 0}

    def emit(root, path, low, high):
        stats["nodes"] += 1
        tightened = tighten(low, high)
        if tightened is None:
            stats["empty"] += 1
            return ".empty"
        low, high = tightened

        if path in boxes_by_root[root]:
            box = boxes_by_root[root][path]
            if tuple(box["low"]) != low or tuple(box["high"]) != high:
                raise ValueError(
                    f"Saved leaf bounds differ after path replay: "
                    f"root={root}, path={path!r}"
                )
            if box["mask"] >= 8192 or box["upper_stars_bound"] > TARGET:
                raise ValueError(
                    f"Invalid saved leaf claim: root={root}, path={path!r}"
                )
            stats["leaves"] += 1
            return f'.leaf {box["mask"]} {box["threshold_t"]}'

        if not any(saved_path.startswith(path) for saved_path in boxes_by_root[root]):
            raise ValueError(
                f"No saved leaf below nonempty path: root={root}, path={path!r}"
            )

        coordinate = split_coordinate(low, high, degree)
        if coordinate is None:
            raise ValueError(f"Unsplit singleton: root={root}, path={path!r}")
        pivot = (low[coordinate] + high[coordinate]) // 2
        left_high = tuple(
            pivot if i == coordinate else high[i] for i in range(N)
        )
        right_low = tuple(
            pivot + 1 if i == coordinate else low[i] for i in range(N)
        )

        left_paths = [
            p for p in boxes_by_root[root] if p.startswith(path + "L")
        ]
        right_paths = [
            p for p in boxes_by_root[root] if p.startswith(path + "R")
        ]
        if left_paths:
            left = emit(root, path + "L", low, left_high)
        else:
            if count_box(low, left_high) != 0:
                raise ValueError(
                    f"Missing nonempty left branch: root={root}, path={path!r}"
                )
            stats["nodes"] += 1
            stats["empty"] += 1
            left = ".empty"
        if right_paths:
            right = emit(root, path + "R", right_low, high)
        else:
            if count_box(right_low, high) != 0:
                raise ValueError(
                    f"Missing nonempty right branch: root={root}, path={path!r}"
                )
            stats["nodes"] += 1
            stats["empty"] += 1
            right = ".empty"
        return (
            f".split ({coordinate} : Fin 13) {pivot} ({left}) ({right})"
        )

    root_definitions = []
    validity_theorems = []
    soundness_theorems = []
    for root, saved_root in enumerate(certificate["roots"]):
        expected_low = tuple(3 if i == root else 1 for i in range(N))
        expected_high = tuple(2 if i < root else 10 for i in range(N))
        if saved_root["id"] != root:
            raise ValueError(f"Root order mismatch at {root}")
        if tuple(saved_root["low"]) != expected_low:
            raise ValueError(f"Root lower bound mismatch at {root}")
        if tuple(saved_root["high"]) != expected_high:
            raise ValueError(f"Root upper bound mismatch at {root}")
        tree = emit(
            root,
            "",
            tuple(saved_root["low"]),
            tuple(saved_root["high"]),
        )
        root_definitions.append(
            f"private def root{root}Tree : Node :=\n  {tree}"
        )
        validity_theorems.append(
            f"""theorem root{root}Valid :
    validCheck ({representative} : Fin 24)
      (rootLow ({root} : Fin 13)) (rootHigh ({root} : Fin 13))
      root{root}Tree = true := by
  decide +kernel"""
        )
        soundness_theorems.append(
            f"""theorem root{root}Sound :
    ∀ x : Fin 13 → ℕ, (∀ i, 1 ≤ x i) → (∑ i, x i) = 22 →
      (∀ j, j < ({root} : Fin 13) → x j ≤ 2) → 3 ≤ x {root} →
        ∃ mask, cost ({representative} : Fin 24) x mask ≤ 17 :=
  certified_root_sound ({representative} : Fin 24) ({root} : Fin 13)
    root{root}Tree root{root}Valid"""
        )

    theorem_cases = []
    for root in range(N):
        prefix_proof = "omega" if root == 0 else "exact hprefix j hj"
        theorem_cases.append(
            f"""  · exact root{root}Sound x hpos hmass (by
      intro j hj
      {prefix_proof}) hr"""
        )

    theorem = f"""theorem heavy_weighted_pairs_rep{representative} :
    ∀ x : Fin 13 → ℕ, (∀ i, 1 ≤ x i) → (∑ i, x i) = 22 →
      (∃ i, 3 ≤ x i) →
        ∃ mask, cost ({representative} : Fin 24) x mask ≤ 17 := by
  intro x hpos hmass hheavy
  obtain ⟨r, hr, hprefix⟩ := (roots_partition x).mp hheavy
  fin_cases r
{chr(10).join(theorem_cases)}"""
    source = f"""import HeavyWeightedPairsBase

namespace HWPRep{representative}
open HeavyWeightedPairs

{chr(10).join(root_definitions)}

{chr(10).join(validity_theorems)}

{chr(10).join(soundness_theorems)}

{theorem}

end HWPRep{representative}
"""
    if stats["leaves"] != len(certificate["boxes"]):
        raise ValueError(
            f"Not all saved leaves were replayed: "
            f"{stats['leaves']} of {len(certificate['boxes'])}"
        )
    return source, certificate, stats


def main():
    parser = argparse.ArgumentParser(
        description="Reconstruct Lean verifier input from saved certificate paths."
    )
    parser.add_argument("--representative", type=int, required=True, choices=range(24))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    source, certificate, stats = build_module(args.representative)
    output = args.output or (
        Path(__file__).resolve().parent
        / f"HeavyWeightedPairsRep{args.representative}.lean"
    )
    output.write_text(source, encoding="utf-8")
    print(f"output={output}")
    print(f"saved_boxes={len(certificate['boxes'])}")
    print(f"replayed_leaves={stats['leaves']}")
    print(f"tree_constructors={stats['nodes']}")
    print(f"empty_nodes={stats['empty']}")
    print(f"source_bytes={len(source.encode('utf-8'))}")


if __name__ == "__main__":
    main()
