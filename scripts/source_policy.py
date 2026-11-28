"""Publication decisions use data declarations, not a blanket code license."""
import json
from pathlib import Path

HF = {
    'ag_news': 'fancyzhx/ag_news', 'aime2025': 'math-ai/aime25',
    'anli': 'facebook/anli', 'arc_challenge': 'allenai/ai2_arc',
    'arc_easy': 'allenai/ai2_arc', 'banking77': 'legacy-datasets/banking77',
    'bbh': 'lukaemon/bbh', 'bfcl': 'gorilla-llm/Berkeley-Function-Calling-Leaderboard',
    'bigcodebench': 'bigcode/bigcodebench', 'commonsense_qa': 'tau/commonsense_qa',
    'glaive_fc': 'glaiveai/glaive-function-calling-v2', 'gsm8k': 'openai/gsm8k',
    'gsm8k_arithmetic_recovery': 'openai/gsm8k', 'gsm8k_bounded_plan': 'openai/gsm8k',
    'hellaswag': 'Rowan/hellaswag', 'hendrycks_math': 'EleutherAI/hendrycks_math',
    'hotpotqa': 'hotpotqa/hotpot_qa', 'humanevalplus': 'evalplus/humanevalplus',
    'imdb': 'stanfordnlp/imdb', 'legalbench': 'nguha/legalbench',
    'llmrouterbench': 'NPULH/LLMRouterBench', 'mbpp': 'google-research-datasets/mbpp',
    'mbpp_coding_recovery': 'google-research-datasets/mbpp',
    'medmcqa': 'openlifescienceai/medmcqa', 'medqa': 'openlifescienceai/medqa',
    'mmlu_pro': 'TIGER-Lab/MMLU-Pro', 'paws': 'google-research-datasets/paws',
    'pubmedqa': 'qiaojin/PubMedQA', 'routerbench_items': 'withmartian/routerbench',
    'sst2': 'stanfordnlp/sst2', 'truthful_qa': 'truthfulqa/truthful_qa',
    'winogrande': 'allenai/winogrande', 'xroutebench': 'ulab-ai/xRouteBench',
    'coqa': 'stanfordnlp/coqa', 'ifbench': 'allenai/IFBench_test',
    'ifeval': 'google/IFEval', 'trivia_qa': 'mandarjoshi/trivia_qa',
    'gdpval_financial_checkpoints': 'openai/gdpval',
    'gdpval_professional_checkpoints': 'openai/gdpval',
    'qasper_research_phase_extension': 'allenai/qasper',
    'qasper_research_planning': 'allenai/qasper',
    'swe_verified_coding_gather': 'princeton-nlp/SWE-bench_Verified',
    'swe_verified_coding_planning': 'princeton-nlp/SWE-bench_Verified',
    'swegym_openhands_handoff': 'SWE-Gym/OpenHands-Sampled-Trajectories',
    'spider': 'xlangai/spider', 'spider_recovery': 'xlangai/spider',
}
GH = {
    'appworld_completion_readiness': 'StonyBrookNLP/appworld',
    'arc_crm_native_preflight': 'Arc-Computer/CL-Bench',
    'finqa_official': 'czyssrs/FinQA',
    'naturalplan_calendar': 'google-deepmind/natural-plan',
    'naturalplan_meeting': 'google-deepmind/natural-plan',
    'naturalplan_trip': 'google-deepmind/natural-plan',
    'office_mail_evidence': 'zlwang-cs/OfficeBench',
    'public_terminal_recovery_slice': 'harbor-framework/terminal-bench-2',
    'qmsum_compaction': 'Yale-LILY/QMSum',
    'spreadsheetbench_verified': 'RUCKBReasoning/SpreadsheetBench',
    'tatqa_checkpoint_proposal': 'NExTplusplus/TAT-QA',
    'tatqa_native': 'NExTplusplus/TAT-QA',
    'tau2_cancellation_checkpoint': 'sierra-research/tau2-bench',
    'tau2_multi_operation_checkpoint': 'sierra-research/tau2-bench',
    'terminal_bench_calendar_checkpoints': 'harbor-framework/terminal-bench-2',
    'terminal_bench_regex_checkpoints': 'harbor-framework/terminal-bench-2',
    'theagentcompany': 'TheAgentCompany/TheAgentCompany',
    'searchqa': 'mrqa/MRQA-Shared-Task-2019',
}

def policy(source, root):
    metadata = json.loads((root / 'docs/publisher-license-metadata.json').read_text())
    byid = {r['repo_id']: r for r in metadata['datasets']}
    repo = HF.get(source)
    if repo:
        row = byid.get(repo, {})
        license = row.get('license', 'not declared')
        url = 'https://huggingface.co/datasets/' + repo
        evidence = url
        code = 'not separately assessed'
    elif source in GH:
        url = 'https://github.com/' + GH[source]
        license, code, evidence = 'not established for data', 'not assessed', url
    elif source in ('synthetic', 'constructed_decision_checks_v1'):
        url, evidence = 'original constructed checkpoint collection', 'construction provenance needs publication review'
        license, code = 'not assigned for public redistribution', 'original implementation'
    else:
        raise ValueError('Missing source inventory entry: ' + source)
    note = 'Publisher data declaration; retain attribution, modifications and applicable upstream conditions.'
    if source.startswith('naturalplan_'):
        license, code = 'cc-by-4.0', 'Apache-2.0'
        evidence = 'https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md'
    if source.startswith('tatqa_'):
        license, code = 'cc-by-4.0', 'MIT'
        evidence = 'https://github.com/NExTplusplus/TAT-QA/blob/870accc41953dcde885aabeb963d94aabdc0fbc3/README.md'
    if source == 'spreadsheetbench_verified':
        license, code = 'cc-by-sa-4.0', 'CC-BY-SA-4.0 (project declaration)'
        evidence = 'https://github.com/RUCKBReasoning/SpreadsheetBench/blob/49b73a94775fb489063f60ca1865e3a650079a79/README.md'
    if source == 'mmlu_pro':
        code = 'Apache-2.0'
        note = 'HF data card declares MIT; repository code LICENSE is Apache-2.0. Both publisher sources are retained; do not apply the code license to all dataset rows.'
    if source in ('finqa_official', 'arc_crm_native_preflight', 'theagentcompany') or source.startswith('tau2_'):
        code = 'MIT'
        note = 'Repository MIT declaration observed; separate data-scope review remains pending in this publication edition.'
    if source == 'office_mail_evidence':
        code = 'Apache-2.0'
        note = 'Repository code license does not establish permission to redistribute underlying mail content.'
    if source == 'qmsum_compaction':
        code = 'MIT (repository)'
        note = 'Repository MIT notice observed; underlying AMI/ICSI and other meeting-material conditions still need publication review.'
    if source == 'appworld_completion_readiness':
        code = 'Apache-2.0 (public code)'
        license = 'custom split licensing / dataset conditions require review'
    if source in ('routerbench_items', 'llmrouterbench', 'xroutebench', 'legalbench', 'searchqa', 'coqa', 'trivia_qa'):
        note = 'Mixed or underlying third-party materials: collection/evaluator license alone is insufficient for this edition; retain source-specific terms.'
        allowed = False
    else:
        allowed = license in ('mit', 'apache-2.0', 'cc-by-4.0', 'cc-by-sa-4.0')
    # Publisher tags alone do not establish AIME contest-material redistribution.
    if source == 'aime2025':
        allowed = False
        note = 'HF mirror declares Apache-2.0; original competition-problem rights are not established here.'
    return dict(source=source, upstream=url, data_license=license, code_license=code,
                evidence_url=evidence, checked_on='2026-11-27',
                public_data_allowed=allowed, note=note)
