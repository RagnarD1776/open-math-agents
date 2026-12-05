# Research Checkpoint — 2026-12-05

## Executive decision

The durable core is (1) the Q14 postmortem, (2) the saved finite H3/Q14 pilot
datasets and their analysis tables, and (3) the complete heavy-fiber certificate
corpus together with its generator, replay code, and Lean verifier modules.
Preserve these as three distinct evidence families: historical audit, finite
computation, and formal proof. They do not combine into an H3 reduction.

**Commit now:** this checkpoint, [`REPO_REORG_PLAN.md`](./REPO_REORG_PLAN.md),
[`Q14_POSTMORTEM.md`](./Q14_POSTMORTEM.md), and the complete untracked
heavy-fiber full-certificate package (generator, required helper/replay code,
and representatives 0–23 outputs). Keep the existing tracked H3 pilot sources,
full profile datasets, tests, and CSV evidence. Do not commit the duplicate
cuts-only JSON or the superseded regional certificate as active results.

This report assumes prior mathematical audits are correct and does not reopen
provenance, the Q14–H3 bridge, theorem hunting, or counterexample searches.
Where a report or artifact is absent from the repository, this report says so
instead of treating a session summary as a durable source document.
It claims neither a proof nor a counterexample for direct \(\Phi\le 11\), a
completed certificate-verification pipeline, nor a Q14-to-H3 reduction.

## Evidence labels

- **PROVED:** a mathematical statement has a proof, including a Lean theorem
  whose successful kernel check is recorded.
- **COMPUTATIONALLY VERIFIED:** an exact finite computation or exhaustive
  enumeration was checked on its stated domain.
- **PARTIALLY VERIFIED:** some checks or a bounded subset passed, but the
  documented claim exceeds the checked/reproduced scope.
- **EXPLORATORY:** diagnostic or heuristic work; not a theorem or complete
  verification.
- **SUPERSEDED:** replaced by a stronger result or redundant with a more
  complete artifact.
- **UNKNOWN STATUS:** the file, source, or final verification record was not
  available to establish status.

These labels apply to the stated scope only. In particular, a finite census can
be computationally verified without proving its input catalogue complete.

### Evidence provenance: repository vs. session history

- **Repository facts** are based on files present in this checkout: the Q14
  postmortem, H3 pilot sources/data/tests, analysis CSVs, and certificate
  scripts/outputs. The inventory labels absence explicitly when a referenced
  report or historical Lean module is not present.
- **Session-history findings** are prior recorded results, not independently
  rerun here. This includes the reported compilation of all 24 representative
  Lean modules, the Phase-145 transition CSV and analysis, and prior local
  bad-neighborhood constructions. These remain qualified by the scope and
  reproducibility caveats in the relevant rows below.
- The long existing [Erdős 1 Lean proof](proofs/Erdos1.erdos_1.variants.least_N_9.R1.H2.R1.H2.R1.H3.R1.H1.R1.H2.R1.H1.lean)
  under `proofs/` is separate from the Q14, direct-Φ, and heavy-fiber evidence
  reviewed here. Its presence does not establish a Q14-to-H3 bridge or the
  parent integration boundary.

## 1. Certificate and research-asset status register

### 1.1 Q14 audit, counterexample, and report assets

| Artifact | Purpose; inputs → outputs; dependencies | Status and reproducibility | Recommendation |
|---|---|---|---|
| [`Q14_POSTMORTEM.md`](./Q14_POSTMORTEM.md) | Consolidates chronology, provenance conclusions, survived results, counterexamples, open questions, and research priorities. It relies on prior commits, saved pilot data, and audit records rather than a single executable. | **PARTIALLY VERIFIED** as a synthesis: its central caveats are explicit, but it is not itself a proof bundle. The text is reproducible as documentation, not by rerunning one command. | **COMMIT NOW.** Preserve as the first stop for future work. |
| Residual-degree counterexample: order-14 circulant on \(\mathbb Z/14\mathbb Z\), difference set \(\{1,4,7,10,13\}\) | The explicit graph and the two weight profiles \((7,3,1^{12})\), \((5,5,1^{12})\) test the proposed universal residual-budget threshold. The audit records graph predicates, 112 admissible root/heavy pairs per profile, residual minima 12 and 14, and direct objective minima 8 and 10. | Graph-specific structural facts are **PROVED** by the explicit construction; pair minima are **COMPUTATIONALLY VERIFIED** by exhaustive enumeration and independent implementations, as recorded in the postmortem. It refutes the residual-budget bound, not the direct certificate claim. The standalone manuscript/source package is not located in the repository. | **COMMIT NOW** the postmortem and exact supporting data; **ARCHIVE** the original manuscript and referee file if recovered. |
| Q14 bridge audit | Records the previously audited question of whether Q14 transfers to official H3. Inputs/outputs are audit evidence and a conclusion, not executable mathematics; no standalone file was found. | **UNKNOWN STATUS** as a file/reproducibility asset. The prior conclusion is assumed fixed: no proved bridge or lift. | **ARCHIVE** the exact original if recovered; do not reopen or regenerate the audit. |
| Research decision report | Ranks whether to continue, archive, or redirect the Q14 program. No standalone file was found. | **UNKNOWN STATUS** as a file; contents are assumed correct, but inputs and reproducibility links are not in the repository. | **ARCHIVE** the original if recovered. |
| Significance report | Assesses the independent value of the residual-degree result and route. No standalone file was found. | **UNKNOWN STATUS** as a file; the prior assessment that this refutes a proof route, not direct Φ, is preserved in the postmortem. | **ARCHIVE** the original if recovered. |
| Residual-degree counterexample manuscript | Presents the finite graph counterexample and its scope. The expected inputs are the explicit circulant and the two weight profiles; outputs are the graph verification and the 112-pair minima per profile. | **UNKNOWN STATUS** as a standalone manuscript; the graph and computations are summarized in the postmortem, but the full manuscript/source bundle is not in the repository. | **ARCHIVE** the exact original and its source/data if recovered; no publication claim. |
| Referee review | Reviews the residual-degree manuscript. Prior summary records major revision requested on domain, reproducibility, and novelty. | **UNKNOWN STATUS** as a standalone file; the outcome is known only from the prior review summary. | **ARCHIVE** the exact original if recovered; do not treat review as acceptance. |

### 1.2 H3 k=14 pilot source, data, and saved analyses

| Artifact | Purpose; inputs → outputs; dependencies | Status and reproducibility | Recommendation |
|---|---|---|---|
| `scripts/h3_k14_pilot.py`, `scripts/h3_k14_two_heavy_pilot.py` | Exact graph6 parsing, maximal-triangle-free/twin-free filtering, orbit reduction, weighted cut minimization, and optional map-witness search. The one-heavy input is the House of Graphs order-14 list (1,274 saved input graphs); the two-heavy runs consume prior pilot results and a supplied order-9 template. Outputs are JSON records of graph/profile/orbit, minimum cut, witness, and mapping data. | **COMPUTATIONALLY VERIFIED** on the saved input domain. The algorithms include direct witness checks and the test suite exercises small exhaustive cases. The external source list is not a completeness theorem. | **KEEP**; already tracked. Preserve the source URL and input snapshot/hash with any future rerun. |
| `scripts/test_h3_k14_graph6.py` | Unit checks for graph6 round trips, published sample graphs, automorphism-orbit partitions, cut minimization, and template-map witnesses. | **COMPUTATIONALLY VERIFIED:** the documented command ran successfully in this checkpoint: 12 tests passed. It does not regenerate or certify the large CSV analyses. | **KEEP**; already tracked. |
| `scripts/h3_k14_pilot_full.json`, `scripts/h3_k14_8_2_pilot_full.json`, `scripts/h3_k14_7_3_pilot_full.json`, `scripts/h3_k14_5_5_pilot_full.json` | Saved full one- and two-heavy profile outputs: respectively 831, 9,449, 9,449, and 4,919 orbit records (24,648 total across four profiles, as documented in `data/h3_k14/README.md`). The recorded maximum stored costs are 8, 10, 10, and 11. | **COMPUTATIONALLY VERIFIED** for the saved records and witnesses. The data do not establish completeness of the order-14 catalogue or a result for other profiles/orders. The README states this limitation. | **KEEP**; already tracked. Preserve as finite observations. |
| `scripts/h3_k14_pilot_cuts_only.json` | A cuts-only rerun of the one-heavy pilot. It has the same 831 records as `h3_k14_pilot_full.json` for graph6, heavy vertex, minimum cut, and witness mask. | **SUPERSEDED:** exact cut-record comparison found no distinct cut output; it has zero template targets while the full file records one target and zero map instances. | **DELETE** after recording this comparison; do not commit as a second dataset. |
| `data/h3_k14/README.md`; saved phase and MWIS CSVs | Scopes the profile census and records residual-surplus, root, residual-graph/pair, independent-set, gain-concentration, triple-conflict, gain-conflict, and MWIS-packing analyses. The data-directory files are `phase124_residual_surplus.csv`, `phase125_residual_families.csv`, `phase125_residual_roots.csv`, `phase128_residual_graphs.csv`, `phase128_residual_pairs.csv`, `mwis_exactness_cycles.csv`, `mwis_exactness_edges.csv`, `mwis_exactness_packing.csv`, and `mwis_exactness_records.csv`. The scripts-directory tables are `phase121_max_quotient_placements.csv`, `phase121_max_quotient_summary.csv`, `phase124_quotient_summary.csv`, `phase126_independent_set_diagnostics.csv`, `phase126_surplus_gap_representatives.csv`, `phase126_surplus_gap_roots.csv`, `phase127_all_maximum_roots.csv`, `phase127_min_independent_sets.csv`, `phase129_minimum_independent_sets.csv`, `phase130_gain_concentration.csv`, `phase131_triple_conflicts.csv`, `phase132_conflict_graphs.csv`, and `phase132_graph_classes.csv`. | **COMPUTATIONALLY VERIFIED** as finite tables over saved records; not standalone proof scripts. The README states that the CSVs do not certify catalogue completeness. In the 63 selected-root records, the packing condition holds; the MWIS-only reformulation is false in general (the saved order-8 example has surplus 16 versus positive-gain MWIS 12). | **KEEP**; already tracked. Reorganize by dataset and phase only after recording hashes and generation provenance. |
| Direct-Φ and reference-inequality reports | Define the exact objective, \(H_r(h)\), and equivalent residual formulations. No standalone report file was found. | The identities are **PROVED** under the established definitions; candidate bounds are **EXPLORATORY** or conjectural. Report-file and reproduction status is **UNKNOWN STATUS**. | **ARCHIVE** original reports if recovered. |
| Routing and role-switching reports | Analyze local bad neighborhoods and routing through \(A_1\), including the repaired local gadget. No standalone report files were found. | Local examples/finite calculations are **COMPUTATIONALLY VERIFIED** as reported; a universal compensation theorem is not established. Original report status is **UNKNOWN STATUS**. | **ARCHIVE** exact originals if recovered. |
| Global-badness report | Studies whether every admissible neighborhood can simultaneously be bad and identifies the aggregate \(P_r-R_r\) bottleneck. No standalone report file was found. | **EXPLORATORY:** no proof or global counterexample is known. Original report/reproduction status is **UNKNOWN STATUS**. | **ARCHIVE** exact original if recovered. |
| `phase145_complete_neighborhoods.csv` (session storage, not repository) and historically logged `phase145_analysis.py` | The CSV records 9,004 saved-set transitions used in the heavy-neighbor law analysis. The associated report states that the law holds in 8,904 cases when the second heavy vertex is in \(B\), and fails in 100 cases when it is in \(A\). | **PARTIALLY VERIFIED:** the generating run reportedly checked identities, but the report itself says independent verification and coverage beyond the scanned saved-set fields were not established. The script is recorded in session history but was not present in the session artifact directory listing. | **ARCHIVE** with the exact generator and scope note if recovered; do not elevate it to a universal theorem. |

### 1.3 Heavy-fiber certificate corpus and Lean files

| Artifact | Purpose; inputs → outputs; dependencies | Status and reproducibility | Recommendation |
|---|---|---|---|
| `scripts/heavy_fiber_pilot.py` | Reads the 24 representative adjacency matrices encoded in the tracked Erdős 23 reduction source; provides exact cut-cost, mask, and targeted-vector calculations for 13 coordinates, total mass 22, target 17. | **COMPUTATIONALLY VERIFIED** on its finite representative/model inputs; it is infrastructure, not the theorem statement. It is a dependency of the certificate tools. | **KEEP / COMMIT WITH THE CERTIFICATE PACKAGE.** |
| `scripts/heavy_fiber_box_pilot.py` | Defines the box upper-star bound and region helpers. The full certificate generator imports its `N`, `TARGET`, and bound routine; its own pilot constants also describe one exploratory region. | Bound routine is **PARTIALLY VERIFIED** through the generated corpus and historical Lean checks; standalone pilot output is **EXPLORATORY**. | **COMMIT WITH THE CERTIFICATE PACKAGE**, then separate reusable helpers from the fixed pilot in the proposed layout. |
| `scripts/heavy_fiber_rep6_full.py` | Adaptive box-cover generator for any representative 0–23. It checks direct mask costs, partitions the mass-22 heavy domain, writes JSON, reloads it, and validates root/box counts and bounds. Depends on `heavy_fiber_pilot.py` and `heavy_fiber_box_pilot.py`. | **COMPUTATIONALLY VERIFIED** for the saved outputs; prior Phase 76 records report all representative Lean modules compiled. | **COMMIT NOW WITH ALL 24 OUTPUTS AND REPLAY CODE.** |
| `scripts/heavy_fiber_rep{0..23}_full_certificate.json` | 24 saved certificate outputs in format `heavy-fiber-upper-stars-box-cover-v1`. Each records 293,215 vectors, 13 roots, zero uncovered vectors, zero counterexamples, and worst verified upper-star bound 17. Across the set: 7,037,160 vectors and 68,685 boxes, according to the prior H2 certificate report. | JSONs are **COMPUTATIONALLY VERIFIED**; corresponding generated Lean representative theorems are reported **PROVED** by successful compilation/kernel checking in prior verification phases. The domain is exactly the stated 24 representatives and mass/positivity/heavy-coordinate conditions, not all H3 inputs. | **COMMIT NOW AS ONE COHERENT CORPUS** with generator, verifier, source-model reference, and manifest. |
| `proofs/H2Lean/replay_saved_paths.py`; historical `HeavyWeightedPairsBase.lean`, `HeavyWeightedPairsAll.lean`, and `HeavyWeightedPairsRep*.lean` | Replay saved split paths, reconstruct per-representative Lean verifier inputs, and combine the representative theorems. The replay script reads all 24 JSON outputs, uses the representative models, and emits Lean source using the shared verifier. | Replay and all 24 module compilations are reported successful in the prior verification history; classify the formal representative results **PROVED** and the replay infrastructure **COMPUTATIONALLY VERIFIED**. Current-session reproduction was not completed because the local Lean invocation lacks Mathlib. Availability of every historical generated module was not independently checked here. | **COMMIT NOW** with the certificate package if any components are still untracked; preserve the historical compile log/toolchain in the manifest. |
| `proofs/rep6_root0_prototype.lean` | Standalone representative-6 formalization, including root soundness, the 13-root partition, and the representative-6 heavy-weighted-pairs result. Input is the encoded representative-6 graph and the same weight domain. | Prior phase records report the root-0 and complete rep-6 theorem compiled, so theorem status is **PROVED** on that recorded build. A fresh local `lake env lean` invocation failed at `import Mathlib` because Mathlib was absent from the active search path; present-day reproducibility is therefore **PARTIALLY VERIFIED**. | **COMMIT LATER** under `research/prototypes/lean/` after documenting whether it is distinct from the canonical generated rep-6 module. |
| `scripts/heavy_fiber_rep6_certificate.py` and `scripts/heavy_fiber_rep6_certificate.json` | Earlier regional certificate for representative 6, covering 5,741 vectors in 440 boxes. | **SUPERSEDED** by the full-domain rep-6 certificate; useful only as development history. | **ARCHIVE** together, not as the active certificate. |
| `scripts/heavy_fiber_box_broad.py`, `scripts/heavy_fiber_box_scaling.py`, `scripts/heavy_fiber_extremal.py` | Search candidate boxes, refine selected regions, and inspect extremal/structural vectors across saved representatives. Their output is diagnostic summaries; not every exploratory output is persisted. | **EXPLORATORY.** They can inform future hypotheses but are not universal results; their output must not be conflated with the verified full-certificate corpus. | **COMMIT LATER** under `research/experiments/heavy-fiber/` only with run instructions and a declared research question. |
| `scripts/validate_h3_template.py` and historically created `scripts/h3_template_fixture.g6` | One-off graph6/template round-trip and maximal-triangle-free check using the pilot helpers and a fixed template fixture. | **PARTIALLY VERIFIED** as a fixed-input checker; it is not a reusable theorem or a pilot result. The fixture's current index status and source provenance are not established by this checkpoint. | **ARCHIVE** together if that history is worth retaining; otherwise omit from the active tree. |

**Integration boundary:** prior records establish the 24 representative proofs
and a `heavy_weighted_pairs` result. They do not provide a final recorded outcome
for replacing the parent reduction's H2 assumption through `fiber_cut` and the
reduction wrapper. Treat that integration status as **UNKNOWN STATUS** until the
final compiled wrapper and its dependency chain are archived. Nothing in this
certificate corpus proves H3 or a Q14-to-H3 transfer.

## 2. Repository organization plan

The detailed plan is in [`REPO_REORG_PLAN.md`](./REPO_REORG_PLAN.md). Its main
decisions are:

1. Keep formal-conjecture production proofs under the existing `proofs/`
   convention; separate research-only proof prototypes and generated modules
   under `research/prototypes/` or `research/certificates/infrastructure/lean/`.
2. Group audit documents, mathematical reports, scripts, generated outputs, and
   experimental code into distinct `research/` subtrees.
3. Store generated certificate JSON with a manifest that pins source model,
   generator revision, domain, hashes, verifier command, toolchain, and result.
4. Retain the tracked `data/h3_k14/README.md` scope caveats beside its saved
   tables after any path-only move.
5. Archive superseded partial certificates; remove only the redundant
   cuts-only JSON after the exact comparison recorded above.
6. Do not attempt a broad file move in this checkpoint. First commit a stable
   inventory and preserve hashes; then move files atomically and update imports.

## 3. Asset preservation priorities

### Preservation rankings

Ratings are HIGH / MEDIUM / LOW. For report files absent from the working tree,
ratings refer to the asset as described by prior records; the file-existence
status remains unknown.

| Asset family | Archival value | Publication value | Reproducibility value | Future research value | Reason |
|---|---|---|---|---|---|
| Q14 postmortem | HIGH | LOW | MEDIUM | HIGH | Prevents historical overclaiming and records what was and was not established; currently present in the repository. |
| Bridge audit | HIGH | LOW | LOW | HIGH | Preserves a settled scope boundary; original report is not in the repository. |
| Research decision report | MEDIUM | LOW | LOW | MEDIUM | Useful for understanding why the program was continued or redirected; original file is not located. |
| Significance report | HIGH | LOW | LOW | MEDIUM | Records why the residual-degree result is narrow and does not settle direct Φ; original file is not located. |
| Residual-degree counterexample manuscript | HIGH | MEDIUM | MEDIUM | HIGH | A genuine negative result for a specific proof route; manuscript is not in the repository. |
| Referee review | HIGH | LOW | LOW | HIGH | Preserves revision requirements and novelty/domain concerns; not a publication acceptance and original file is not located. |
| H3 k=14 pilot sources, 4 full JSONs, tests, and CSV analyses | HIGH | LOW | HIGH | MEDIUM | Exact, reusable finite data and checked code; catalogue/profile scope remains bounded. |
| Direct-Φ identities and reference-inequality report | HIGH | MEDIUM | MEDIUM | HIGH | Exact identities isolate the remaining global problem; candidate sufficient bounds remain unproved. Original report file is not located. |
| Routing, role-switching, and local-badness reports | HIGH | LOW | MEDIUM | HIGH | Explain why local arguments fail and motivate compensation across centers; not a global theorem. Original reports are not located. |
| Global-badness and \(P_r-R_r\) report | HIGH | MEDIUM | MEDIUM | HIGH | Most direct record of the surviving bottleneck and its necessary aggregate inequality; original report is not located. |
| Heavy-fiber JSON corpus plus generator/replay/Lean modules | HIGH | MEDIUM | HIGH after environment restoration | HIGH | Exact finite coverage plus reported kernel-checked representative theorems; integration into the parent reduction must remain separately tracked. |
| Phase-145 neighborhood-transition CSV/report | MEDIUM | LOW | LOW | MEDIUM | A useful saved-set growth observation, but coverage and independent reproduction are explicitly limited. |

### Five assets to preserve if storage is sharply limited

1. **The Q14 postmortem** — the compact provenance/decision record and warning
   against treating the pilot as an H3 reduction.
2. **The exact residual-degree counterexample package** — graph definition,
   exhaustive 112-pair computations per profile, source code/data, manuscript,
   and referee comments, if originals are recovered.
3. **The complete H3 k=14 pilot package** — both pilot sources, graph6 tests,
   four full profile JSONs, data README, and phase/MWIS CSVs.
4. **The full heavy-fiber certificate/proof package** — all 24 full JSON
   outputs, generator, replay, shared verifier, all representative Lean
   modules, plus an explicit record of the parent-integration boundary.
5. **The direct-Φ endgame record** — exact \(H_r(h)\), \(P_r\), \(R_r\)
   identities, the reference-inequality report, and the global-badness/routing
   report originals. If those originals cannot be recovered, preserve this
   section and the relevant saved CSVs, but label the report assets as
   session-only.

## 4. Current mathematical state

### Surviving facts

- **PROVED identities:** for a permitted pair \((r,h)\), the direct objective
  has the exact form
  \[
  \Phi(r,h)=W(Q)+W(A_0,S)=W_B-H_r(h),
  \qquad
  H_r(h)=w(h)w(S)+W(S,Q)-W(A_0,S).
  \]
- **PROVED aggregate identity:** for fixed root \(r\),
  \[
  \sum_h H_r(h)=2W_B+R_r-P_r,
  \]
  with
  \[
  P_r=\sum_{as\in E(A,B)}w(a)w(s)d_B(s),\qquad
  R_r=\sum_{uv\in E(B)}w(u)w(v)(d_B(u)+d_B(v)-2).
  \]
  These are identities under the established definitions, not bounds on
  \(P_r-R_r\).
- **COMPUTATIONALLY VERIFIED finite facts:** the saved four-profile pilot
  contains 91 twin-free quotient graphs and 24,648 orbit records; the stored
  maximum cut costs are 8, 10, 10, and 11. The saved 63 selected-root hard
  records satisfy the recorded packing condition. These are not completeness
  claims.
- **COMPUTATIONALLY VERIFIED counterexamples to proof routes:** the
  residual-degree threshold-11 budget has minima 12 and 14 on the explicit
  circulant examples, while their direct objective minima are 8 and 10. The
  general MWIS-only surplus reformulation fails on the saved order-8 example.
- **PROVED by prior Lean verification records:** the 24 representative
  heavy-weighted-pair theorems, with total 7,037,160 heavy vectors covered by
  the finite corpus. Current local rebuild is not available because Mathlib is
  missing from the active Lean search path.

### Dead or insufficient routes

- The universal residual-degree budget \(R\le 11\) is **refuted**; its failure
  does not refute the actual direct objective.
- A universal MWIS-only reformulation is **refuted** by the order-8 example.
  The stronger packing condition is verified only on the saved 63 records.
- Covariance is **diagnostic**, not a proved fundamental explanation.
- Simple routing dichotomies do not control the \(A_1\)-routing mechanism.
- Twin-freeness does not rule out a locally bad neighborhood; maximal
  triangle-free, twin-free local constructions are recorded in prior reports.
  They establish only local failure; the exact witness reports are not present
  here, and they do not exhibit global all-neighborhood badness.
- The gain-moment route is sufficient in some arguments but is not equivalent
  to the direct target.
- The Q14 pilot and its finite catalog must not be used as evidence of a
  general H3 theorem. The previously audited quotient/profile/certificate
  assumptions remain **UNSUPPORTED**; this checkpoint does not reopen them.

### Open questions

- Does every instance in the intended class have an admissible pair with
  \(\Phi(r,h)\le 11\)?
- Can local badness be packed so that all admissible neighborhoods are bad,
  or must role-switching force a compensating good neighborhood?
- Can maximality, triangle-freeness, and twin-freeness control
  \(P_r-R_r\) and its dispersion across roots strongly enough for a global
  conclusion?
- Can the complete certificate replay and verification chain be reproduced
  from the saved inputs and a pinned toolchain, and does it integrate with the
  parent reduction?
- Is the full heavy-weighted-pairs result connected to the parent reduction
  through the final `fiber_cut`/wrapper interface? The final integration result
  is not in the available record.

### Unsupported assumptions

The existence of a universal direct-Φ theorem, a global
weighted-incidence bound, and any H3 conclusion from Q14 remain
**CONJECTURAL or UNSUPPORTED**, not proved. Finite saved records cannot promote
them to theorems.

## 5. Decisive lemma analysis

### Candidate incidence-compensation lemma

For each permitted root \(r\), use the established \(B_r\), \(W_B\), \(P_r\),
and \(R_r\) definitions above. A sufficient global statement is:

> **Conjectural lemma.** For every instance in the intended admissible class,
> there exists a permitted root \(r\) such that
> \[
> P_r-R_r
> <
> 12|B_r|-(|B_r|-2)W_B.
> \]

This is not asserted as proved and may be stronger than the direct-Φ target.
Its significance is exact: the aggregate identity gives
\[
\sum_h H_r(h)
>
|B_r|(W_B-12).
\]
Since the weights and \(H_r(h)\) are integral, at least one \(h\) then has
\(H_r(h)\ge W_B-11\), hence \(\Phi(r,h)\le 11\). The weakest exact target is
still simply \(\exists r,h:\Phi(r,h)\le 11\); the displayed lemma is the
smallest actionable aggregate sufficient condition identified in the prior
reports, not a logically necessary reformulation.

### Why it matters

It converts the unresolved pointwise search into one global weighted-incidence
bound. It directly captures the only identified compensation mechanism:
positive \(A\)-to-\(B\) incidence terms \(P_r\) must be balanced by internal
\(B\)-edge terms \(R_r\) for at least one root.

### Why current methods stop short

The identity is exact but provides no sign or upper bound for \(P_r-R_r\).
Local counterexamples show that no purely local neighborhood inequality
suffices. The repaired gadget shifts badness between centers, but no theorem
shows that this role-switching must occur globally in every admissible graph.
The finite pilot and packing tables only check saved instances.

### Promising techniques (research hypotheses, not results)

1. Double-count weighted \(A\)-\(B\) incidences while summing over roots, then
   compare each occurrence with the internal \(B\)-edge contribution.
2. Express \(P_r-R_r\) as an incidence-matrix or edge-moment identity and look
   for cancellation under center switching.
3. Pair a bad center with its role-switched centers and seek a local-to-global
   compensation inequality.
4. Use maximal triangle-freeness to constrain common-neighborhood incidence,
   then use twin-freeness only as a quantitative restriction on repeated
   neighborhoods. No such restriction is currently proved sufficient.

**Truth assessment:** weak, low-confidence lean toward true for the intended
class, because finite pilots find good witnesses and the known local gadget has
compensating centers. This is not strong evidence: the global class is not
exhaustively covered, and no proof or global counterexample is known.

## 6. Twenty-hour priority recommendation

| Rank | Option | Expected value | Risk | Likely payoff |
|---:|---|---|---|---|
| 1 | **A. Continue direct-Φ research** | High for a standalone graph-theoretic result | High; the global bound may fail or resist proof | Highest mathematical payoff if the incidence-compensation lemma or a sharper substitute is proved |
| 2 | **D. Return to H3 directly** | Highest if the sole objective is the official H3 theorem | High and independent of Q14; requires choosing an already-known open parent step | Direct progress toward H3 without spending time on an unsupported bridge |
| 3 | **B. Certificate infrastructure** | Medium–high | Low–medium | Stronger reproducibility and a cleaner, portable proof package; not itself a new theorem |
| 4 | **C. Formalization work** | Medium | Medium | Valuable once the next mathematical statement is clear; otherwise it risks formalizing an unproved bound |
| 5 | **E. Archive the program** | Low immediate mathematical value, high preservation value | Low | Prevents loss and overclaiming; best as a background organization action, not the whole budget |

### Recommended allocation

- **10 hours — A, direct-Φ incidence-compensation lemma.** Work only on deriving
  a non-tautological \(P_r-R_r\) estimate from the already stated identities
  and constraints. Stop if progress only restates the target.
- **5 hours — D, direct H3.** Resume one already identified open formal target
  from the official reduction path; do not use Q14 as a bridge and do not
  survey new targets.
- **3 hours — B, certificate package.** Add a manifest, pin inputs/toolchain,
  and make the generator/replay/Lean verification command reproducible.
- **2 hours — C, formalization.** Only formalize the incidence identities or a
  concrete proved sublemma; do not encode the conjectural global bound as an
  assumption disguised as a theorem.
- **0 hours — E as a separate project.** Perform the archival actions while
  doing B, rather than spending the full research budget on archiving.

### Single most valuable next step

Write and attempt to prove the **global incidence-compensation lemma** in §5
for one permitted root, with all weights, root rules, and the intended class
fixed exactly as in the existing reports. It is the narrowest known bridge from
the surviving exact identity to a good neighborhood. Keep the statement marked
conjectural until a proof is complete; if a useful bound cannot be obtained,
switch the remaining time to the already-open direct H3 target rather than
expanding Q14's finite census.

## Verification and limits of this checkpoint

- From `scripts/`, `python -B -m unittest -v test_h3_k14_graph6` passed all
  12 H3 graph6/two-heavy tests.
- All local Markdown links were checked and resolved: five in this checkpoint
  and one in the reorganization plan.
- Comparing `h3_k14_pilot_cuts_only.json` with the tracked one-heavy full JSON
  confirmed identical cut records for all 831 placements on the selected
  fields; it adds no unique cut witness.
- A fresh Lean invocation did not compile because the active Lean search path
  has no Mathlib installation. Prior session records report successful
  compilation of the representative modules; this report preserves that
  historical status and does not claim a fresh rebuild.
- Bulk certificate replay and the parent-reduction integration were not rerun
  in this checkpoint, so this report does not claim a completed
  certificate-verification pipeline. No new mathematical search, census, or
  counterexample search was performed.
