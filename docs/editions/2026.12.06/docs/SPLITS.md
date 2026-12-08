# Evaluation splits — 2026.12.06

| Split | Cases |
| --- | ---: |
| Development | 7,305 |
| Probe support | 549 |
| Locked test | 940 |
| Total | 8,794 |

All 54 source variants have locked-test cases. The release contains 7,431 split components, 8,672 native identities and 7,521 task-group aliases. Current native identity, task-group and component memberships do not cross evaluation splits; source-native identity repetition is capped at three. These are alias/grouping controls, not a proof that all semantic near-duplicates or shared provenance have been found.

Use `evaluation_split` for fitting/calibration/evaluation. The original `source_split` is retained separately. Fit and select policies on development/designated support, freeze the full policy and candidate/rate/cache setup, then evaluate locked test. Keep components intact for resampling and uncertainty estimates, and report source/family sample sizes as well as pooled results.

## Retrospective membership and SWE reconciliation

This curated subset inherits the source/group protocol and explicit source-context reconciliation. SWE metadata uses the new source/current-context components: 13 former test conditions move to development, and 0 development conditions move into test. Do not reuse a prior split map or infer a newly unseen test cohort from a changed version number. The previous 2026.11.28 protocol had also promoted 599 development/support rows into test; those historical exposure risks are retained.

A model/router, support cache or retrieval index trained on older public memberships may already have seen current evaluation cases. Refit/calibrate with this edition's grouping and disclose earlier exposure. Public upstream tasks may also have been in model pretraining. Split checks establish the recorded grouping invariants, not absence of contamination.

## Sparse and constructed conditions

Locked-test counts are 2 for enterprise policy approval, 2 for terminal operations, 9 for closed-book QA and 18 for writing/instructions. Treat these as exploratory; a few test worlds cannot establish domain-wide performance. Constructed CRM/office worlds and phase fixtures share procedures, and multiple checkpoints do not become independent enterprises or autonomous episodes.

Use the exact [source/family counts](SOURCE_COUNTS.md) and release [reference weights](../data/releases/2026.12.06/plan-weights.json). Weights are normalized separately for each track and final split, by family→source→component→case. They are a declared balanced reference, not a required user workload mix. Auxiliary metrics stay separate from primary task success. All earlier release data and their historical split documents remain in the original tags/directories.
