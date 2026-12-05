# Q14 Postmortem

**For:** Future Steve  
**Status date:** 2026-12-04  
**Scope:** The order-14 weighted-graph investigation and its proposed relationship to the official H3 work.

## Executive summary

Q14 began as an H3-motivated computational pilot, not as a proved reduction of H3. It produced useful finite data and one rigorous negative result: the proposed universal residual-degree budget bound at threshold 11 is false for an explicit maximal triangle-free, twin-free graph with two specified weightings. It did **not** refute the direct low-cost certificate claim, prove certificate existence, or establish that Q14 represents any official H3 input.

The main lesson is to keep three things separate:

1. **The actual weighted cut/certificate objective.**
2. **The residual-degree score, a sufficient upper bound on that objective.**
3. **The proposed map from H3 inputs to Q14 instances.**

The second is not universally small enough at threshold 11; the third has not been proved. If the goal is official H3, work on the actual remaining H3 target directly. Preserve Q14 as an explicitly exploratory, potentially standalone weighted-graph investigation.

## 1. Chronology

### Origin: H3 pilot infrastructure

The first Q14 implementation appears in commit `e2ff9b92cce50cb899107de7e35846cce92a1d9d` (2026-12-03), titled **“Complete H2 formalization and H3 pilot infrastructure.”** It explicitly mentions an H3 template-data blocker. [`scripts/h3_k14_pilot.py`](scripts/h3_k14_pilot.py) calls itself an exact order-14 quotient pilot for the Erdős 23 H3 branch. It loads order-14 maximal triangle-free graphs, filters for twin-free graphs, uses a one-heavy profile `(9,1^13)`, computes weighted cuts, and can test a homomorphism from a constructed weighted blow-up to a supplied order-9 template.

That is evidence of an **H3-motivated experiment**, not evidence of an H3 reduction. The order 14 may have been inspired by the 14-vertex closed neighborhood of a degree-13 vertex, but no accessible source established this as a theorem-driven construction.

### Profile expansion and data collection

Commit `2edcd83176bf4f9ae7cf05c84df2731287bb3c03` (2026-12-03), titled **“H3 k=14 two-heavy pilots and residual gain analysis,”** added two-heavy profiles `(8,2,1^12)`, `(7,3,1^12)`, and `(5,5,1^12)`, along with orbit reductions, saved cut witnesses, and residual/MWIS analyses. All four profiles total **22**, not 25.

The [Q14 README](data/h3_k14/README.md) records 91 quotient graphs and 24,648 orbit representatives, with maximum stored cut costs 8, 10, 10, and 11. It explicitly says the data do not establish catalogue completeness or results for other profiles/orders. The generator cutoff was 17; threshold 11 emerged as an empirical boundary in the saved results, not as a derived universal constant.

### Residual and frontier analyses

Later phases analyzed saved profile-maximum placements, roots, gains, conflict graphs, MWIS witnesses, packing data, and profile transitions. These analyses refined descriptions of the saved records, but remained finite-data observations. In particular, six selected zero-slack records were all in profile `(5,5)`; comparisons showed that some transitions preserved the labelled unweighted positive-gain graph even as the required surplus increased. These patterns did not establish a general obstruction theorem.

The finite direct-cost check was corrected after an earlier triangle validator omitted one of the three required edges. The corrected check found the saved graph records satisfy the tested predicates. This repaired validation of the saved set; it did **not** prove that the set was complete.

### Counterexample and bridge audit

An exhaustive residual-degree check found a counterexample to the proposed threshold-11 budget claim. The graph is the circulant on `Z/14Z` with difference set `{1,4,7,10,13}`. It is 5-regular, triangle-free, maximal triangle-free, and twin-free. For weights `(7,3,1^12)` and `(5,5,1^12)`, the minimum residual budgets over the 112 admissible root/heavy pairs are 12 and 14.

The same graph has direct objective minima 8 and 10 for those profiles. Thus the counterexample refutes the **bound used to certify** a low-cost choice, not the existence of a low-cost choice itself.

The provenance/bridge audits found no documented map from arbitrary 25-vertex H3 inputs to order-14 weighted graphs, no derivation of the profiles, and no certificate lift back to 25 vertices. The pilot’s weighted-blow-up map is to a supplied order-9 template; it is not an H3-to-Q14 quotient construction.

## 2. Results that survived

### Theorem-level statements

- **Graph predicates.** The explicit circulant has 14 vertices, degree 5, and 35 edges; it is triangle-free, maximal triangle-free, and twin-free. These are graph-specific structural facts and need no H3 context.
- **Residual-degree inequality.** With the stated definitions, the score
  `R = ½ w(Q)D_Q + w(S)D_I`
  upper-bounds the corresponding residual cost `C = W(Q)+W(A₀,S)`. This follows from the weighted handshake identity on `Q` and the maximum weighted degree from `S` into `A₀`.
- **Saved-data MWIS counterexample.** The README records an order-8 maximal triangle-free, twin-free weighted example where the positive-gain MWIS gives surplus 12 but a non-independent set gives surplus 16. Therefore surplus is not universally characterized by positive-gain MWIS alone.

### Counterexample

For the order-14 circulant:

| Weighting | Minimum residual budget | Minimizing `(r,h)` pairs |
|---|---:|---|
| `(7,3,1^12)` | 12 | `(0,3)`, `(1,4)`, `(3,0)`, `(4,1)` |
| `(5,5,1^12)` | 14 | `(0,3)`, `(1,4)`, `(1,12)`, `(2,13)`, `(3,0)`, `(4,1)`, `(12,1)`, `(13,2)` |

This refutes the assertion that one can always find an admissible root/heavy pair with residual budget at most 11, for any claimed domain containing these instances. It does not show all actual residual costs exceed 11.

### Computational verifications

- On the 91 saved graphs and listed profiles, the recorded maximum minimum cut costs are 8, 10, 10, and 11. These are finite census facts only.
- Direct `Φ` checks over the saved graphs and listed placements found worst per-placement minima 9, 10, 11, and 11 by profile. Again, this is not a universal result because the saved catalog is not certified complete.
- The residual-budget minima above were exhaustively checked over 112 pairs for each weighting and cross-checked with independent set-based and bit-mask-based implementations.

### Open problems

- Does a universal direct low-cost certificate theorem hold for the relevant weighted graph class? The residual-budget counterexample does not answer this.
- Is there any theorem connecting Q14 instances to official H3 inputs? No such theorem was established.
- Is the finite 91-graph list exhaustive for any mathematically defined class? The README explicitly does not claim so.
- Is the residual-degree bound useful after replacing its separate maximum-degree estimates with sharper information? That is open; no such improvement is established here.

## 3. Statements refuted

1. **Universal residual budget `R≤11`.** False for the stated profiles on the explicit circulant: the minima are 12 and 14. This is the principal counterexample.
2. **Universal MWIS-only surplus reformulation.** False in general: the saved order-8 example has a non-independent set with surplus 16 while its positive-gain MWIS surplus is 12.

These are narrow refutations. The first does not refute the direct objective or certificate existence. The second does not invalidate MWIS as a tool on instances where it is exact.

## 4. Historically used but unproved assumptions

- **H3 coverage:** every relevant 25-vertex H3 input has a corresponding order-14 Q14 quotient.
- **Class transfer:** the H3 hypotheses imply maximal triangle-freeness and twin-freeness of that quotient.
- **Profile interpretation:** the four Q14 weight profiles represent actual H3 fiber sizes.
- **Order accounting:** the profiles total 22, while the H3 graph has 25 vertices; no source accounts for the difference of three.
- **Certificate lift:** a low-cost Q14 certificate yields the required partition/certificate on the original H3 graph with the correct cost.
- **Template relevance:** a Q14 weighted blow-up mapping to a supplied order-9 template is not shown to provide the required H3 certificate.
- **Catalogue completeness:** the 91 saved graphs are not shown to exhaust the relevant Q14 class.
- **Threshold derivation:** threshold 11 is an empirical boundary, not a proved consequence of total weight 22 or of a graph theorem.
- **Root and profile coverage:** the saved placements/roots are not shown to cover all cases arising from H3.

The order-14 connection to a degree-13 vertex’s closed neighborhood is a plausible historical inference, not a documented reduction.

## 5. Research lessons

### What went wrong

- The H3 label on the pilot code and commits made a computational program look more reduction-based than the evidence justified.
- A weighted blow-up-to-template map was too easy to conflate with a map from H3 inputs to Q14.
- Finite catalogue results were repeatedly at risk of being read as universal facts despite explicit incompleteness caveats.
- Threshold 11 was promoted from an observed boundary to a target without a theorem deriving it.
- The residual-degree score was confused with the actual residual cost. It is an upper bound; failure to make the upper bound small is not failure of the underlying certificate.
- A predicate-validation bug demonstrated the need to test validators against the literal definitions, not an incomplete proxy.
- Some early reports named a minimizing pair without noting that the minimum has ties; the complete tie lists are now recorded above.

### What worked

- Exact finite enumeration and independent implementations exposed a false universal bound.
- Structural checks of the explicit graph are short and independently auditable.
- The analyses increasingly separated proved identities, finite computations, conjectures, and provenance in the final reports.
- The README preserved important scope limitations, especially the absence of a completeness claim.

### What to do differently

1. Write the target theorem and quantifiers before building a census.
2. Prove the input-to-quotient map and certificate lift before calling a quotient program a reduction.
3. Maintain an explicit distinction between exact objective, sufficient bound, and numerical heuristic.
4. Treat every finite dataset as finite evidence unless a completeness theorem is separately proved.
5. Keep reproducible scripts, expected outputs, exact definitions, and independent validation together.
6. Make data lineage and any inferred motivation explicit in documentation.

## 6. Future directions, ranked

### 1. C — Return to official H3 work directly

Best choice if the principal objective remains the official theorem. Work on an actually open parent/reduction/formalization step; do not duplicate the H3 child already recorded as Lean-proved. This avoids dependence on a Q14 bridge.

### 2. D — Archive Q14 as an H3 route

Archive means preserve, label, and stop presenting Q14 as progress toward H3—not delete the code or data. Keep the finite results and residual counterexample available as a standalone record.

### 3. A — Continue Q14 as a standalone weighted-graph project

Worth doing only with a clearly stated independent question and a publication target. The residual-budget universal claim is already refuted; the direct certificate claim remains open. Any further work should be justified on its own mathematical merits, not by an assumed H3 connection.

### 4. B — Search for an actual Q14–H3 bridge

Lowest priority absent a concrete lead. The current gap involves coverage, weight/profile semantics, the 22-versus-25 discrepancy, and cost-preserving lifting; it is not a missing bookkeeping lemma. Reconsider only if a source or a specific construction gives credible bridge evidence.

## Bottom line for Future Steve

What was learned: Q14 was an H3-motivated computational heuristic; the saved census gives finite observations; the residual-degree threshold-11 claim is false on a fully verified graph; and the actual low-cost objective remains unresolved by that counterexample.

What remains worth doing: pursue the official H3 target directly if that is still the goal. Keep Q14 archived as exploratory work, and invest in it independently only if the weighted-graph question itself is compelling. Do not treat Q14 as an H3 reduction unless the missing map and lift are proved.
