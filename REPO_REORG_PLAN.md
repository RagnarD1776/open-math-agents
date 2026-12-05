# Research Repository Reorganization Plan

**Date:** 2026-12-05  
**Scope:** Q14, direct-Φ, residual-surplus, and heavy-fiber certificate assets.  
**Policy:** Preserve provenance and evidence; do not make exploratory material look
like an official proof or a complete census.

## Proposed layout

Keep the website/application tree and its official proof workflow unchanged.
Put this research program in a clearly separate `research/` tree:

```text
research/
  README.md
  audits/
    Q14_POSTMORTEM.md
    provenance/
    decisions/
  reports/
    mathematical/
    direct-phi/
    routing/
    counterexamples/
    referee/
  certificates/
    README.md
    infrastructure/
      python/
      lean/
    outputs/
      heavy-fiber-v1/
        rep0.json
        ...
        rep23.json
        MANIFEST.json
  prototypes/
    lean/
  experiments/
    h3-k14/
    heavy-fiber/
  data/
    h3-k14/
  archive/
    superseded/
    session-only/
```

`research/` is deliberately separate from `proofs/`. The repository's
`proofs/<id>.lean` convention is for official, checker-facing results. Research
prototypes, generated certificate modules, and partial formalizations should not
be mistaken for accepted proofs or official submissions.

## File-family decisions

| File/family | Recommendation | Destination / condition |
|---|---|---|
| `RESEARCH_CHECKPOINT_2026.md`, this plan, and `Q14_POSTMORTEM.md` | **COMMIT NOW** | Keep the checkpoint at the repository root as the entry point; place the postmortem under `research/audits/` in a later path-only move. |
| [Existing Erdős 1 Lean proof](proofs/Erdos1.erdos_1.variants.least_N_9.R1.H2.R1.H2.R1.H3.R1.H1.R1.H2.R1.H1.lean) | **COMMIT NOW** (already tracked; retain in place) | It is outside the Q14/direct-Φ/heavy-fiber research package. Do not move or rename official proof-path files during this research reorganization, and do not treat this file as evidence for the Q14-to-H3 bridge. |
| `scripts/heavy_fiber_rep6_full.py`, `scripts/heavy_fiber_box_pilot.py`, `proofs/H2Lean/replay_saved_paths.py`, and `scripts/heavy_fiber_rep{0..23}_full_certificate.json` | **COMMIT NOW**, as one atomic package | Move to `research/certificates/{infrastructure,outputs}/heavy-fiber-v1/` after preserving hashes and recording the exact generator, input model source, verification command, toolchain, and historical Lean results in a manifest. Do not commit the data without the generator/replay path. |
| `proofs/H2Lean/HeavyWeightedPairsBase.lean`, `HeavyWeightedPairsAll.lean`, and representative modules, if present in the checkout | **COMMIT NOW** if not already tracked | Put research-only modules under `research/certificates/infrastructure/lean/` in a later move. The existing official proof path should only receive a parent theorem after the integration boundary is verified. |
| `scripts/heavy_fiber_pilot.py` | **COMMIT NOW** (already tracked) | It extracts the 24 graph representatives from the Lean reduction data and supports the certificate tools. Move with the certificate infrastructure, not into production site scripts. |
| `proofs/rep6_root0_prototype.lean` | **COMMIT LATER** | Preserve under `research/prototypes/lean/` after comparing it with the canonical representative-6 module and documenting its exact distinct role. |
| `scripts/heavy_fiber_box_broad.py`, `heavy_fiber_box_scaling.py`, and `heavy_fiber_extremal.py` | **COMMIT LATER** | Place under `research/experiments/heavy-fiber/`; keep only with run instructions and a short statement of which saved result each script supports. |
| `scripts/heavy_fiber_rep6_certificate.py` and `heavy_fiber_rep6_certificate.json` | **ARCHIVE** | Store under `research/archive/superseded/` with a note that this 5,741-vector regional certificate is superseded by the full-domain representative-6 certificate. Do not present it as a complete domain result. |
| `scripts/h3_k14_pilot_cuts_only.json` | **DELETE** after recording its comparison in the checkpoint | Its 831 cut records match `h3_k14_pilot_full.json` on graph, heavy vertex, minimum cut, and witness mask; the full file also records the one-template run. It adds no distinct cut result. |
| `scripts/validate_h3_template.py` and `scripts/h3_template_fixture.g6` | **ARCHIVE** | Keep together only if the fixed-template fixture and its provenance are preserved. The script is a one-off console validation, not a general proof or census. |
| `scripts/h3_k14_pilot.py`, `h3_k14_two_heavy_pilot.py`, `test_h3_k14_graph6.py`, four full pilot JSONs, `data/h3_k14/README.md`, and the saved phase/MWIS CSVs | **COMMIT NOW** (already tracked; retain) | In a later path-only reorganization, group code, data, and analyses under `research/experiments/h3-k14/` and `research/data/h3-k14/`. Retain the README's finite-scope and non-completeness caveats. |
| Bridge, decision, significance, counterexample-manuscript, referee, direct-Φ, routing, and global-badness reports not present as repository files | **ARCHIVE** if the originals are recovered; otherwise **UNKNOWN STATUS** | Put exact original documents under `research/reports/` with dates and source/session provenance. Do not recreate them from summaries and label them as originals. |
| `phase145_complete_neighborhoods.csv` in session storage and any recovered generator/report | **ARCHIVE** until packaged | Preserve the CSV with its generating script, inputs, and verification limits. It is not currently a repository artifact. |

## Commit sequence

1. Commit the checkpoint, reorganization plan, and Q14 postmortem.
2. Commit the complete full-domain certificate package atomically. Historical
   session records report Lean verification of all 24 representative modules;
   record that evidence in the manifest. The current environment's missing
   Mathlib build path is a reproducibility issue, not a reason to silently
   downgrade or overstate the historical result.
3. Keep the four H3/Q14 pilot datasets and their tests/analysis tables as the
   finite computational record. Do not add the redundant cuts-only JSON.
4. Archive superseded/one-off files separately. Do not mix them into the active
   certificate bundle.
5. Recover exact report originals and missing generators before archiving them.
   The master checkpoint is a summary, not a substitute for missing source
   reports.

## Required certificate manifest fields

For each output family, record:

- generator path and revision/hash;
- input graph/model source and hash;
- domain, representative identifier, and target bound;
- vector and box counts;
- validator and Lean commands, toolchain, and result;
- whether the result is a computational certificate, a kernel-checked theorem,
  or both;
- known integration boundary to the parent reduction.

## Non-goals

- Do not move or rename official proofs as part of a research-data cleanup.
- Do not convert finite pilot coverage into a catalogue-completeness claim.
- Do not describe the Q14 pilot as an H3 reduction.
- Do not delete the superseded regional certificate until its historical
  relationship to the full certificate is documented.
- Do not run new theorem searches or counterexample searches as part of the
  reorganization.
