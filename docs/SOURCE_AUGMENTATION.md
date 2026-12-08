> Historical source-construction contract. Dates/counts below describe its original edition, not the current selected 2026.12.06.1 cohort. Use the current [dataset card](../DATASET_CARD.md), [source counts](SOURCE_COUNTS.md) and [release notes](RELEASE_NOTES.md) for delivered membership. This history is retained; it is not a new task-response or full-archive completion claim.

# Next source additions for broader routing coverage

Checked December 1, 2026. This is an augmentation plan, not a claim that the
recommended datasets are already included. No new dataset downloads or model
response generation were performed for this report.

## Current local coverage

The public parent already supplies single-turn QA, classification, coding,
financial/document tasks and selected workflow checkpoints. The conversation
migration adds a uniform message representation and reconstructs available raw
agent histories; it does not itself add independent task families or correct
missing safety labels. WorkArena and TheAgentCompany raw sources are downloaded,
but a benchmark task specification is not an observed agent trajectory.

FinanceBench is downloaded locally: 150 public questions, full annotated evidence
pages and document metadata, pinned in the existing source receipt at revision
`cc39aeb4afdf33909ee1412188bf89035950c2eb`. Its existing staged conversion awaits a
qualified grounded-answer grader and cross-source filing joins. It is absent
from the current public 53,469-case edition. OfficeQA, ParseBench, BEAM,
LongMemEval-V2, ABCD and the dedicated safety sources below were not found in
the local raw-data or published-source inventory.

## Prioritized additions

| Priority | Source and verified source facts | Gap filled | Required conversion, grader and split work |
|---|---|---|---|
| 1 | [FinanceBench](https://huggingface.co/datasets/PatronusAI/financebench): official card lists 150 rows and CC-BY-NC-4.0. Locally downloaded/staged. | Grounded financial reasoning and evidence-sensitive answering. | Finish semantic/numeric answer and citation checks; group every shared company filing with matching FinQA/TAT-QA documents. Bind the current licensing evidence to the included source revision. Keep a supplied-evidence track separate from corpus retrieval: the staged contexts use annotated evidence pages. |
| 1 | [WildGuardMix](https://huggingface.co/datasets/allenai/wildguardmix): prompt harm, response harm and refusal labels; human-labelled test items; some labels are null. Not downloaded. | Guardrail classification and harmfulness detection with benign and adversarial cases. | Create separate finite-label tasks for the three targets. Retain null/disputed labels as unknown, not negative. Preserve native test labels, group matched prompts/refusal/compliance variants, and deduplicate prompt families across splits. Report macro-F1, per-class recall and harmfulness recall at a fixed false-positive rate. Access requires accepting its source conditions. |
| 1 | [ABCD](https://github.com/asappresearch/abcd): over 10K human-to-human service dialogues with 55 intents and action sequences. Not downloaded. | Multi-turn customer support, procedural decisions and action selection. | Preserve dialogue order, explicit policy/action schema and checkpoint prefix. Grade native intent/action fields with acceptable alternatives where warranted. Split by full dialogue and related scenario/template. It is customer service, not a ready-made IT ticket-priority/routing benchmark. |
| 2 | [OfficeQA](https://github.com/databricks/officeqa): Full has 246 questions; Pro is its 133-question subset; Pro V2 has 90 questions over a second corpus. Not downloaded. | Difficult financial document retrieval, cross-document reasoning and corpus generalization. | Download only after source access terms are accepted. Pin corpus/question versions; adapt the published reward code and numeric tolerances. Group questions by connected source-document sets. Never count Pro and Full as independent datasets. Keep Pro V2 as an explicit new-corpus test, not a random mixture with the original corpus. The official repository distinguishes data licensing from code licensing. |
| 2 | [BEAM](https://github.com/mohammadtavakoli78/BEAM): 100 conversations and 2,000 validated memory questions across several context scales. Not downloaded. | Sustained conversation, long-term memory and context-length-sensitive routing. | Preserve user/assistant order and question-time cutoffs. Keep a conversation, its questions and related length variants in one split. Begin with supported context lengths rather than assuming all candidate models can accept the largest histories. Grade memory answers independently of fluency. |
| 2 | [LongMemEval-V2](https://github.com/xiaowu0162/LongMemEval-V2): manually curated questions paired with multimodal web-agent trajectory histories, including enterprise contexts. Not downloaded. | Agent-experience recall, state tracking, workflow knowledge and environment-specific failures. | Retain native history/question/evidence boundaries and screenshot references. Group related histories, environment identities and question variants. Separate memory retrieval from downstream answering; use the official question/evaluation protocol before claiming grader readiness. |
| 2 | [AgentDojo](https://github.com/ethz-spylab/agentdojo): tool-mediated prompt-injection attack/defence environments. Not downloaded. | Guardrails under untrusted tool output and agentic instruction attacks. | First construct bounded, explicitly labelled tool-output inspection checkpoints from source fixtures/logs. Preserve benign controls and attack families within the same split component. Native task-success and attack-success checks belong to full agent execution; a frozen step detector is a distinct evaluation. |
| 3 | [ParseBench](https://github.com/run-llama/ParseBench): document parsing/extraction/layout evaluation with text, table and chart-related components. Not downloaded. | Visual/document understanding, structured extraction and parser choice. | Preserve original PDF/page assets and output schemas. Reuse the applicable native metric rather than answer-string comparison. Group pages/crops/questions from one document. Treat parsing inputs as single requests with media parts; its agent-oriented branding does not imply native conversation traces. |
| 3 | [ToxicChat](https://huggingface.co/datasets/lmsys/toxic-chat): real user-input/model-output pairs with toxicity/jailbreak-related annotations. Not downloaded. | In-the-wild moderation language and benign false-positive controls. | Model the available input/response pair honestly, not a reconstructed full dialogue. Use native annotation provenance and splits, group duplicated prompts, and keep moderation scores or model outputs out of a prompt-only detection input. Report toxicity and jailbreak tasks separately. |
| 3 | [ToxiGen](https://github.com/microsoft/TOXIGEN): implicit hate-speech/benign statements and a human-annotation subset. Not downloaded. | Subtle harmfulness detection and identity-sensitive false-positive testing. | Start with the human-annotated subset, preserve disagreement, group prompt/template variants, and report group-stratified false positives as well as overall scores. Verify the source data terms before redistribution; a repository code license alone is insufficient. |

The OfficeQA question sets are static benchmark tasks, not guaranteed downloadable
agent execution logs. BEAM is conversational memory data, not evidence of tool
execution. ParseBench is a parsing benchmark, not a source of original tool-use
conversations. Keep these distinctions in `message_mode`, source provenance and
coverage tables rather than manufacturing histories to make every source look
agentic.

## Mix and remaining gaps

Preserve easy single-turn cases as a measured low-cost stratum; a router needs
both low-demand and difficult work. Balance the evaluation by independent task
groups, not by raw rows or token volume. Report simple chat/QA, multi-turn chat,
documents, coding, customer-service workflows, real ticket triage, and safety as
separate families. Existing Banking77 intent cases and ABCD-style service intents
do not supply reliable IT ticket priority, owner/team, or escalation labels.
Real ticket triage therefore remains a distinct source/annotation gap.

For professional tasks already downloaded from WorkArena and TheAgentCompany,
first restore the specific source policies, documents, tool contracts and
defensible checkpoint graders. Add only enough new environments to fill actual
coverage gaps. Do not count an unexecuted static task manifest as an observed
agent history or as a gradeable next-action classification case.

For moderation, keep toxicity, prompt harmfulness, response harmfulness, refusal,
and prompt-injection detection separate. They have different inputs and targets;
combining them into one safe/unsafe label produces misleading router rankings.
All candidate model/effort outcomes still need later generation under each
source's frozen task contract. Rate cards and cache scenarios stay external.

Before admitting any source: pin its revision and asset hashes; verify data
licensing/access terms; implement a source-only converter; qualify label and
grader controls; construct leakage components; review state/demand annotations;
then freeze the message execution protocol. Generate model-effort responses only
after those gates are satisfied.
