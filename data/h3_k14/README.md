# H3 k=14 pilot and residual analysis

The CSV files in this directory preserve the Phase 121-133 analyses of
the saved H3 pilots. Their inputs are the four full pilot datasets:

- [One heavy class: (9,1^13)](../../scripts/h3_k14_pilot_full.json)
- [Two heavy classes: (8,2,1^12)](../../scripts/h3_k14_8_2_pilot_full.json)
- [Two heavy classes: (7,3,1^12)](../../scripts/h3_k14_7_3_pilot_full.json)
- [Two heavy classes: (5,5,1^12)](../../scripts/h3_k14_5_5_pilot_full.json)

The saved data contain 91 quotient graphs and 24,648 orbit representatives
across these four profiles. The maximum stored cut costs are 8, 10, 10,
and 11, respectively. All saved witnesses have cost at most 17. These
results are computational evidence, not a proof of catalogue completeness
or of H3 for other profiles or quotient orders.

## Scope and conventions

Phase 121 selects the 43 quotient graphs occurring among the 84
profile-maximum records. The Phase 124-125 tables analyze those records
and other saved placements on those graphs. Later tables focus on the
63 profile-maximum records for which the simple surplus bound fails to
certify cost at most 11. The `record` field in the later tables corresponds
to `stored_record_index` in the Phase 124-125 tables.

For each selected record, the chosen root is a maximum-weight vertex
clean in the stored cut. If several such roots exist, Phase 126 chooses
the root with the smallest required-surplus-minus-simple-bound deficit,
breaking ties by vertex number. Tables explicitly labeled as root analyses
retain alternative roots as well. Vertices are numbered from zero; lists
inside CSV fields use semicolons.

For a selected root `v`, let `A = N(v)` and `B = V minus ({v} union A)`.
For `T` in `B` placed on the `A` side, the cut cost is
`W_B - delta_B(T) + P(T)`. Define the gain of `b` in `B` as its weighted
degree into `B`, less its weighted degree into `A`, multiplied by its
vertex weight. The surplus is

```
F(T) = delta_B(T) - P(T)
     = sum(g(b) for b in T) - 2 * sum(w(u) * w(v) for uv in E(B[T])).
```

The simple bound is the maximum of zero, the largest singleton gain, and
`ceil((W_B - W_AB) / 2)`. The later `mwis_exactness_*` tables preserve
the positive-gain conflict-graph, odd-cycle and packing checks. Odd-cycle
counts refer to simple cycles, which may have chords.

In the 63 selected-root records, a maximum-gain independent set achieves
the residual optimum. The packing tables verify this observation for
those records; the CSVs are analysis outputs, not standalone proof
scripts or Lean proofs.

## Counterexample to a general MWIS reformulation

The maximal triangle-free, twin-free graph `GsGYrG` has vertex weights
`(5,1,1,1,2,2,5,5)` and root 0. Here `A = {1,2,3}`, `B = {4,5,6,7}`,
and the gains on `B` are `(12,12,0,0)`. Vertices 4 and 5 are adjacent;
their conflict-edge penalty is 8. The positive-gain MWIS is 12, whereas
`T = {4,5}` has surplus 16. Since `W_B = 24`, the corresponding cut has
cost 8, while the independent-set surplus falls short of `W_B - 11 = 13`.
This example has quotient order 8; it is not a k=14 counterexample.

## Focused tests

From `scripts`, run `python -B -m unittest -v test_h3_k14_graph6`.
These tests cover the pilot machinery; they do not regenerate or formally
certify the CSV analyses.
