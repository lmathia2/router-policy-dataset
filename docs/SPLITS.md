# Evaluation splits — 2026.12.06.1

| Split | Selected cases |
| --- | ---: |
| Development | 26,438 |
| Probe support | 8,266 |
| Locked test | 7,704 |
| Total | 42,408 |

The actual selected rows contain **15,379 split components, 33,130 native identities and 15,469 task groups**. None of those grouping keys crosses the delivered evaluation splits. These are exact grouping/alias controls, not a guarantee that every semantic near-duplicate or shared upstream context was discovered.

All **55 selected source variants** have at least one locked-test row. This does not establish an adequate holdout size for every source.

The seven redundant legacy HotpotQA samples are excluded under the existing sampling policy; no split is moved to create coverage. The retained native grounded HotpotQA source has 305 cases, including 189 locked-test cases. See the actual [per-source split table](../data/releases/2026.12.06.1/source-counts.csv).

## Context and historical exposure

The scoped delivered-context/source-ID check reports no context crossings, no retained ANLI exclusion violations and no SWE metadata-projection mismatches. Ten ANLI cases were excluded by the source-context policy; the existing admitted SWE context/split repair is retained. This check covers its declared exact context keys and supplied source IDs; it does not certify unseen documents or all semantic paraphrases. Earlier editions remain available and may have exposed current cases. A new version does not erase historical exposure.

Use `evaluation_split` for fitting/calibration/evaluation and keep `source_split` separate. Fit and select on development/designated support, freeze the complete policy/candidates/rates/cache setup, then evaluate locked test. Keep components intact for resampling and report family/source sample sizes alongside aggregate results. Reference weights do not remove selection bias.

**Sparse strata remain exploratory:** enterprise policy approval has 19 cases (2 locked test), and terminal operations has 2 cases (both locked test). Broad family coverage is not adequate within-family statistical power.
