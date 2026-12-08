"""Read versioned Parquet data without exposing evaluator columns to a router."""
import copy
import hashlib
import json
import re
from pathlib import Path

VERSION = '2026.12.07.1'
MODES = ('prompt_only', 'raw_history', 'typed_state', 'typed_state_judgments')
from .messages import native_messages, worker_request, MESSAGE_PROJECTION_VERSION
from .provider_requests import openai_responses_request, anthropic_messages_request

def release_path(root='.', version=VERSION):
    if not isinstance(version, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', version):
        raise ValueError('Invalid dataset version')
    base = (Path(root) / 'data/releases').resolve()
    path = (base / version).resolve()
    if not path.is_relative_to(base):
        raise ValueError('Unsafe release path')
    if not path.is_dir():
        raise FileNotFoundError(f'No dataset version {version!r}; fetch its tagged data release.')
    return path

def verify(root='.', version=VERSION):
    path = release_path(root, version)
    manifest = json.loads((path / 'manifest.json').read_text())
    if manifest['dataset_version'] != version:
        raise ValueError('Dataset version differs from manifest')
    for name, want in manifest['files_sha256'].items():
        target = (path / name).resolve()
        if not target.is_relative_to(path) or target.is_symlink():
            raise ValueError('Unsafe manifest path')
        if hashlib.sha256(target.read_bytes()).hexdigest() != want:
            raise ValueError('Dataset file changed: ' + name)
    return manifest

def load_cases(root='.', version=VERSION, track='main', split=None, columns=None):
    import pyarrow as pa
    import pyarrow.parquet as pq
    if track not in ('main', 'auxiliary', 'matched', 'all'):
        raise ValueError('track must be main, auxiliary, matched or all')
    path = release_path(root, version)
    manifest = json.loads((path / 'manifest.json').read_text())
    files = [(path / name).resolve() for name in manifest['files_sha256']
             if (name.startswith(('main/', 'auxiliary/')) if track == 'all' else name.startswith(track + '/'))
             and name.endswith('.parquet')]
    if any(not target.is_relative_to(path) for target in files):
        raise ValueError('Unsafe data shard path')
    if not files:
        raise ValueError('No published data in this track')
    schema = pa.unify_schemas([pq.read_schema(p) for p in files], promote_options='permissive')
    return pq.read_table(files, schema=schema, columns=columns, filters=[('evaluation_split', '=', split)] if split else None)


def load_catalogue(path, *, split=None, columns=None, include_ungraded=True):
    """Read the local extended catalogue using the same typed case schema.

    This reads only case shards, never the matched subset, split map, annotation
    audits, or full trajectory archive. No runtime joins are needed.
    """
    import pyarrow as pa
    import pyarrow.parquet as pq
    path=Path(path).resolve()
    manifest=json.loads((path/'manifest.json').read_text())
    prefixes=('main/','auxiliary/','raw_trace/') if include_ungraded else ('main/','auxiliary/')
    files=[]
    for name in manifest['files_sha256']:
        if not name.startswith(prefixes) or not name.endswith('.parquet'):
            continue
        target=(path/name).resolve()
        if not target.is_relative_to(path) or target.is_symlink():
            raise ValueError('Unsafe catalogue data path')
        files.append(target)
    if not files:
        raise ValueError('No case shards in catalogue')
    schema=pa.unify_schemas([pq.read_schema(p) for p in files], promote_options='permissive')
    return pq.read_table(files,schema=schema,columns=columns,filters=[('evaluation_split','=',split)] if split else None)


def native_router_request(case, candidates, rate_card, cache_scenario=None):
    """Supply only the outgoing native call and external routing facts to a router."""
    if not candidates or any(not isinstance(c,dict) or not c.get('id') or not c.get('model') or 'effort' not in c for c in candidates):
        raise ValueError('Provide explicit candidate id, model and effort')
    if len({c['id'] for c in candidates})!=len(candidates):
        raise ValueError('Candidate IDs must be unique')
    request=worker_request(case)
    if not request['request_eligible']:
        raise ValueError('Native request is structurally ineligible: '+request['native_execution_reason'])
    task={k:copy.deepcopy(request[k]) for k in ('messages','tools','active_benchmark_instructions')}
    return dict(task=task,candidates=copy.deepcopy(candidates),rate_card=copy.deepcopy(rate_card),
                cache_scenario=copy.deepcopy(cache_scenario))

def task_input(case):
    value = json.loads(case['router_input_json'])
    return {key: copy.deepcopy(value[key]) for key in ('state', 'question', 'tool_registry', 'menu_status') if key in value}

DEMAND_AXES = ('retrieve_evidence', 'ground_claims', 'integrate_evidence',
               'apply_domain_knowledge', 'derive_result', 'handle_uncertainty',
               'interpret_nontext_input', 'invoke_tool', 'plan_actions',
               'maintain_state', 'recover_from_failure',
               'reason_about_executable_behavior', 'produce_usable_artifact',
               'satisfy_output_contract', 'apply_workflow_rules')


def routing_view(case, mode='typed_state_judgments', include_phase=False, *, demand_axes=None):
    if mode not in MODES or type(include_phase) is not bool:
        raise ValueError('Unknown view or phase variant')
    if case.get('annotation_disposition') != 'qualified_for_strict_comparison':
        raise ValueError('Case is outside the qualified annotation comparison cohort')
    views = json.loads(case.get('routing_views_json') or '{}')
    key = mode + ('_phase_on' if include_phase else '_phase_off')
    if key not in views:
        raise ValueError('Frozen routing view is unavailable')
    view = copy.deepcopy(views[key])
    if case.get('dataset_version') == '2026.12.06':
        # This release grades response artifacts; it never executes live tools.
        state = view.get('state', {})
        summary = state.get('semantic_summary') if mode in ('typed_state', 'typed_state_judgments') else None
        if summary is not None:
            summary.pop('coverage', None)
        judgments = state.get('query_judgments') if mode == 'typed_state_judgments' else None
        if judgments is not None:
            if judgments['operations'].get('act') is not False:
                raise ValueError('Response-only operation contract requires act=False')
            judgments['operations'].pop('act')
        if demand_axes is not None:
            if (not isinstance(demand_axes, tuple) or len(demand_axes) not in (8, 15)
                    or len(set(demand_axes)) != len(demand_axes)
                    or demand_axes != tuple(k for k in DEMAND_AXES if k in demand_axes)):
                raise ValueError('Use all 15 demands or one predeclared ordered eight-axis tuple')
            if judgments is not None:
                judgments['demands'] = {k: judgments['demands'][k] for k in demand_axes}
    elif demand_axes is not None:
        raise ValueError('Demand projection requires dataset version 2026.12.06')
    return view

def router_request(case, candidates, rate_card, cache_scenario=None, *, mode='typed_state_judgments', include_phase=False, demand_axes=None):
    if not candidates or any(not isinstance(c, dict) or not c.get('id') or not c.get('model') or 'effort' not in c for c in candidates):
        raise ValueError('Provide explicit candidate id, model and effort')
    if len({c['id'] for c in candidates}) != len(candidates):
        raise ValueError('Candidate IDs must be unique')
    return dict(task=routing_view(case, mode, include_phase, demand_axes=demand_axes),
                candidates=copy.deepcopy(candidates), rate_card=copy.deepcopy(rate_card),
                cache_scenario=copy.deepcopy(cache_scenario))
