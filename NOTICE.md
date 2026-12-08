# Third-party attribution

Task data and source-derived annotations are modified/normalized from the original datasets listed in [the dataset card](DATASET_CARD.md#original-sources-and-licensing). Source authors/publishers retain their rights. Changes include common-format normalization, constructed phase checkpoints where identified, source-grounded annotations, input-order repairs where applicable, stable group aliases, and omission of private collection histories. Inputs and frozen views are preserved for admitted public rows; host/pipeline-only grader references are redacted.

There is no blanket MIT license on the data. Retain per-source attribution, license links and conditions. Apache-2.0, CC-BY-4.0, CC-BY-SA-4.0 texts and available upstream copyright notices are in `licenses/`. Follow publisher links in `sources.json` for original papers, further notices and source-specific terms. The data card records publication holds and code/data distinctions.

| Source | Publisher / original source | Data declaration | Changes |
| --- | --- | --- | --- |
| arc_challenge | https://huggingface.co/datasets/allenai/ai2_arc | cc-by-sa-4.0 | Normalization and annotation/publication projection; see card |
| arc_easy | https://huggingface.co/datasets/allenai/ai2_arc | cc-by-sa-4.0 | Normalization and annotation/publication projection; see card |
| banking77 | https://huggingface.co/datasets/legacy-datasets/banking77 | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| bfcl | https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard | apache-2.0 | Normalization and annotation/publication projection; see card |
| bigcodebench | https://huggingface.co/datasets/bigcode/bigcodebench | apache-2.0 | Normalization and annotation/publication projection; see card |
| commonsense_qa | https://huggingface.co/datasets/tau/commonsense_qa | mit | Normalization and annotation/publication projection; see card |
| glaive_fc | https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2 | apache-2.0 | Normalization and annotation/publication projection; see card |
| gsm8k | https://huggingface.co/datasets/openai/gsm8k | mit | Normalization and annotation/publication projection; see card |
| gsm8k_arithmetic_recovery | https://huggingface.co/datasets/openai/gsm8k | mit | Normalization and annotation/publication projection; see card |
| gsm8k_bounded_plan | https://huggingface.co/datasets/openai/gsm8k | mit | Normalization and annotation/publication projection; see card |
| hendrycks_math | https://huggingface.co/datasets/EleutherAI/hendrycks_math | mit | Normalization and annotation/publication projection; see card |
| humanevalplus | https://huggingface.co/datasets/evalplus/humanevalplus | apache-2.0 | Normalization and annotation/publication projection; see card |
| ifeval | https://huggingface.co/datasets/google/IFEval | apache-2.0 | Normalization and annotation/publication projection; see card |
| mbpp | https://huggingface.co/datasets/google-research-datasets/mbpp | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| mbpp_coding_recovery | https://huggingface.co/datasets/google-research-datasets/mbpp | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| medmcqa | https://huggingface.co/datasets/openlifescienceai/medmcqa | apache-2.0 | Normalization and annotation/publication projection; see card |
| mmlu_pro | https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro | mit | Normalization and annotation/publication projection; see card |
| naturalplan_calendar | https://github.com/google-deepmind/natural-plan | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| naturalplan_meeting | https://github.com/google-deepmind/natural-plan | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| naturalplan_trip | https://github.com/google-deepmind/natural-plan | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| pubmedqa | https://huggingface.co/datasets/qiaojin/PubMedQA | mit | Normalization and annotation/publication projection; see card |
| qasper_research_phase_extension | https://huggingface.co/datasets/allenai/qasper | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| qasper_research_planning | https://huggingface.co/datasets/allenai/qasper | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| spider | https://huggingface.co/datasets/xlangai/spider | cc-by-sa-4.0 | Normalization and annotation/publication projection; see card |
| spider_recovery | https://huggingface.co/datasets/xlangai/spider | cc-by-sa-4.0 | Normalization and annotation/publication projection; see card |
| spreadsheetbench_verified | https://github.com/RUCKBReasoning/SpreadsheetBench | cc-by-sa-4.0 | Normalization and annotation/publication projection; see card |
| tatqa_checkpoint_proposal | https://github.com/NExTplusplus/TAT-QA | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| tatqa_native | https://github.com/NExTplusplus/TAT-QA | cc-by-4.0 | Normalization and annotation/publication projection; see card |
| truthful_qa | https://huggingface.co/datasets/truthfulqa/truthful_qa | apache-2.0 | Normalization and annotation/publication projection; see card |


## Expanded edition 2026.11.27.1

Original benchmark-authored `constructed_decision_checks_v1` and `synthetic` content is made available by lmathia2 under CC-BY-4.0. Attribute this collection and indicate modifications. This assignment does not relicense third-party source content.

ANLI rows are CC-BY-NC-4.0 and are limited to noncommercial use. Filter out `source == "anli"` when that license does not suit your use. Inclusion in this mixed-license collection does not grant commercial use.

PAWS-Wiki uses the original Google permissive dataset notice in `licenses/paws-license.txt`; no PAWS-QQP content is included. IFBench data retains ODC-BY-1.0 and the publisher's stated research/education context and Responsible Use Guidelines; third-party model-output terms are separate and no candidate responses are distributed here.

SWE-bench metadata is MIT. Embedded repository source excerpts retain their individual upstream licenses and copyrights. See `licenses/swe-source-notices.json` for every selected instance, pinned base commit, original license paths and full original notices. These include Pylint GPL terms; do not treat all coding snippets as MIT. Copyright notices already present in source excerpts are preserved.

QMSum's selected Academic/ICSI and Product/AMI transcripts retain CC-BY-4.0 attribution to the original corpus creators (ICSI Meeting Corpus; AMI Meeting Corpus). QMSum benchmark annotations retain the Yale-LILY MIT notice. Parliamentary/Committee transcripts are excluded in this edition. CoQA literature and Wikipedia content retains CC-BY-SA-4.0; its other passage domains are excluded.

Tau2 task material retains Sierra Research's MIT notice. Terminal-Bench authored checkpoint/task material retains Apache-2.0. FinQA, MedQA, BIG-Bench-Hard and TheAgentCompany retain their original MIT notices in `licenses/`. OfficeBench selected example emails and WinoGrande retain Apache-2.0. HotpotQA retains CC-BY-SA-4.0. CL-Bench's pinned README declares MIT, although its referenced license file is absent at that revision; this evidence limitation is recorded explicitly. No right is granted over separate third-party runtime software or assets.

All source-specific decisions and evidence are recorded in `docs/license-review.json`. This review records publisher grants and unresolved restrictions; it cannot grant rights on a publisher's behalf.

## Source expansion 2026.11.28.1

Newly authored procedural CRM graphs, office records, policies and task text are made available by lmathia2 under CC-BY-4.0. They are explicitly constructed, not original upstream records or organizations. The unchanged bundled CL-Bench simulator retains its publisher MIT declaration and notice/evidence limitations. New native-workbook-derived cases retain the OfficeBench Apache-2.0 terms. New HotpotQA questions, passages and answer/support annotations retain CC-BY-SA-4.0, with attribution to the HotpotQA creators and underlying Wikipedia sources identified by passage titles. Preserve share-alike obligations for source-derived text and annotations. No third-party corporate press releases, academic papers or manuals from OfficeBench are newly exported.

## History checkpoint addition 2026.12.07.1

The 652 added cases are modified/normalized from Amorph/TwinRouterBench (BFCL subset, Apache-2.0), ashritha0907/replay-gap-trajectories (CC-BY-4.0) and yixuanli97/finding-the-right-fit (CC-BY-NC-4.0, analysis/evaluation only; no training/fine-tuning/distillation). Preserve publisher attribution and embedded upstream source terms. Modifications add explicit checkpoint audit requests, deterministic grader contracts and normalized native-message transport; original tier targets are retained only at exact source prefixes. Source IDs, revisions, file hashes, row offsets and cutoff provenance are recorded per case. These additions do not relicense third-party code or benchmark assets.
