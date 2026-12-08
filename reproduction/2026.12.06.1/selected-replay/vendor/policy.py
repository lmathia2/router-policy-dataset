"""Closed public projection: benchmark prompts are data; private review envelopes are not."""
import hashlib,json,re
from copy import deepcopy
PUBLIC_FIELDS=('dataset_version', 'example_id', 'source', 'source_url', 'source_license', 'source_task_id', 'task_group_id', 'native_task_identity', 'evaluation_split', 'source_split', 'task_family', 'phase', 'phase_provenance', 'worker_protocol', 'router_input_json', 'prepared_worker_prompt', 'worker_prompt_sha256', 'grader_spec_json', 'grader_spec_original_sha256', 'source_provenance_json', 'annotation_disposition', 'annotation_method', 'annotations_json', 'annotation_source_payload_json', 'annotation_source_payload_sha256', 'routing_views_json', 'grader_requires_external_assets', 'split_component_id', 'messages', 'message_mode', 'messages_sha256', 'message_count', 'tool_call_count', 'tool_result_count', 'execution_qualification', 'native_execution_eligible', 'native_execution_reason', 'native_request_sha256', 'grader_ready', 'evaluation_eligible', 'case_track', 'lineage_anchors', 'conversation_provenance_json', 'tool_registry_verified', 'effective_input_protocol', 'native_contract_status', 'legacy_annotations_reusable', 'legacy_responses_or_grades_reusable', 'additional_independent_case', 'archived_grader_spec_sha256', 'archived_worker_prompt_sha256', 'effective_input_replaces_parent_condition', 'effective_input_variant_id', 'effective_native_request_anthropic_sha256', 'effective_native_request_openai_sha256', 'model_response_abi_changed', 'upfront_model_information_changed', 'annotation_provenance_json', 'routing_view_bindings_json', 'routing_views_provenance_json', 'annotation_record_profile', 'release_annotation_status', 'release_raw_annotation_disposition', 'release_annotation_origin', 'release_annotation_scope', 'release_annotation_proof_sha256', 'release_routing_view_status', 'release_native_protocol', 'release_message_shape', 'release_grader_kind', 'release_grader_spec_sha256', 'release_blockers_json', 'release_source_only_views_json', 'release_documented_limitation_json', 'release_execution_profile_json', 'release_grading_runtime_manifest_sha256', 'release_legacy_annotations_json', 'release_legacy_annotation_origin', 'release_consistency_policy_sha256', 'release_primary_scoring_disposition', 'release_primary_scoring_reason', 'release_source_contract_proof_json', 'release_source_contract_diagnostic_annotations_json', 'release_source_contract_diagnostic_views_json', 'release_assessed', 'release_annotation_verified', 'release_native_verified', 'release_public_grader_closed', 'release_generation_ready', 'release_annotation_diagnostic_verified', 'release_complete_eight_view_cohort_eligible', 'release_unknown_request_hold', 'release_retry_permitted', 'release_consistency_policy_required', 'release_consistency_policy_qualified', 'release_legacy_annotation_verified', 'release_primary_scoring_eligible', 'release_root_demand_level_adjudicated', 'release_annotation_exact_alias', 'release_qualified_views', 'release_legacy_readiness_json', 'release_grading_runtime_lineage_json')
SOURCE_FIELDS=('dataset_version', 'example_id', 'source', 'source_url', 'source_license', 'source_task_id', 'task_group_id', 'native_task_identity', 'evaluation_split', 'source_split', 'task_family', 'phase', 'phase_provenance', 'worker_protocol', 'router_input_json', 'prepared_worker_prompt', 'worker_prompt_sha256', 'grader_spec_json', 'grader_spec_original_sha256', 'source_provenance_json', 'grader_requires_external_assets', 'split_component_id', 'messages', 'message_mode', 'messages_sha256', 'message_count', 'tool_call_count', 'tool_result_count', 'case_track', 'lineage_anchors', 'conversation_provenance_json', 'tool_registry_verified', 'effective_input_protocol', 'additional_independent_case', 'archived_grader_spec_sha256', 'archived_worker_prompt_sha256', 'effective_input_replaces_parent_condition', 'effective_input_variant_id', 'effective_native_request_anthropic_sha256', 'effective_native_request_openai_sha256', 'model_response_abi_changed', 'upfront_model_information_changed')
PROVENANCE_FIELDS={'annotation_provenance_json','routing_views_provenance_json','release_source_contract_proof_json','release_documented_limitation_json','release_grading_runtime_lineage_json'}
PRIVATE_KEYS=re.compile(r'(account|receipt|ledger|usage|budget|credit|token|authorization|request_body|response_body|raw_response|prompt|stdout|stderr|job_file|job_path|result_file|result_path)',re.I)
ENC=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
DIGEST=lambda v:hashlib.sha256(ENC(v).encode()).hexdigest()
def boolean_facts(value,path=''):
 out={}
 if isinstance(value,dict):
  for k,v in value.items():
   if not PRIVATE_KEYS.search(str(k)):out.update(boolean_facts(v,path+'/'+str(k)))
 elif isinstance(value,list):
  for i,v in enumerate(value):out.update(boolean_facts(v,path+'/'+str(i)))
 elif type(value) is bool:out[path]=value
 return out

def project(row):
 out={k:deepcopy(row.get(k)) for k in PUBLIC_FIELDS}
 for field in PROVENANCE_FIELDS:
  raw=out.get(field)
  if raw is not None:
   original=json.loads(raw);summary=dict(profile='public_replay_provenance_summary_v1',original_provenance_sha256=hashlib.sha256(raw.encode()).hexdigest(),preserved_public_boolean_facts=boolean_facts(original),private_physical_review_records_required=False,physical_review_reexecuted=False)
   if isinstance(original,dict):
    for key in ('author_kind','profile','independent_critic_model','independent_critic_effort'):
     value=original.get(key)
     if isinstance(value,str) and len(value)<=200:summary['declared_'+key]=value
   out[field]=ENC(summary)
 # Public self-bindings refer to the projected record, never to a private receipt.
 if out.get('annotations_json') is not None or out.get('annotation_provenance_json') is not None or out.get('release_annotation_proof_sha256') is not None:
  provenance=json.loads(out['annotation_provenance_json']) if out.get('annotation_provenance_json') else dict(profile='public_replay_provenance_summary_v1',preserved_public_boolean_facts={},private_physical_review_records_required=False,physical_review_reexecuted=False)
  provenance.update(declared_annotation_record_profile=row.get('annotation_record_profile'),declared_annotation_method=row.get('annotation_method'),declared_annotation_origin=row.get('release_annotation_origin'),worker_prompt_sha256=out['worker_prompt_sha256'],messages_sha256=out['messages_sha256'],annotation_sha256=DIGEST(json.loads(out['annotations_json'])) if out.get('annotations_json') else None,source_payload_sha256=out.get('annotation_source_payload_sha256'),source_snapshot_annotation_verified=out.get('release_annotation_verified'))
  out['annotation_provenance_json']=ENC(provenance);out['release_annotation_proof_sha256']=hashlib.sha256(out['annotation_provenance_json'].encode()).hexdigest();out['annotation_record_profile']='public_saved_annotation_state_replay_v1'
 if out.get('routing_views_json') is not None:
  views=json.loads(out['routing_views_json']);annotation=json.loads(out['annotations_json']) if out.get('annotations_json') else None
  out['routing_view_bindings_json']=ENC(dict(profile='public_current_view_snapshot_bindings_v1',example_id=out['example_id'],worker_prompt_sha256=out['worker_prompt_sha256'],messages_sha256=out['messages_sha256'],annotation_sha256=DIGEST(annotation) if annotation is not None else None,source_payload_sha256=out['annotation_source_payload_sha256'],body_sha256={key:DIGEST(body) for key,body in views.items()},declared_routing_view_status=out['release_routing_view_status'],physical_review_reexecuted=False))
 # Source and worker message bytes/targets/annotations/views/gates are never rewritten.
 for key in SOURCE_FIELDS:
  if key in row and out[key]!=row[key]:raise ValueError('Source projection changed: '+key)
 text=ENC(out)
 if any(mark in text for mark in ('/Users/','/private/var/folders/','file:///Users/','work/benchmark_v6/')):raise ValueError('Private workspace path in projected benchmark data')
 return out
