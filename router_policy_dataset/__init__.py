"""Read versioned Parquet data without exposing evaluator columns to a router."""
import copy
import hashlib
import json
import re
from pathlib import Path

VERSION = '2026.11.27.1'
MODES = ('prompt_only', 'raw_history', 'typed_state', 'typed_state_judgments')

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

def load_cases(root='.', version=VERSION, track='main', split=None):
    import pyarrow.parquet as pq
    if track not in ('main', 'auxiliary', 'matched'):
        raise ValueError('track must be main, auxiliary or matched')
    path = release_path(root, version)
    manifest = json.loads((path / 'manifest.json').read_text())
    files = [(path / name).resolve() for name in manifest['files_sha256']
             if name.startswith(track + '/') and name.endswith('.parquet')]
    if any(not target.is_relative_to(path) for target in files):
        raise ValueError('Unsafe data shard path')
    if not files:
        raise ValueError('No published data in this track')
    return pq.read_table(files, filters=[('evaluation_split', '=', split)] if split else None)

def task_input(case):
    value = json.loads(case['router_input_json'])
    return {key: copy.deepcopy(value[key]) for key in ('state', 'question', 'tool_registry', 'menu_status') if key in value}

def routing_view(case, mode='typed_state_judgments', include_phase=False):
    if mode not in MODES or type(include_phase) is not bool:
        raise ValueError('Unknown view or phase variant')
    if case.get('annotation_disposition') != 'qualified_for_strict_comparison':
        raise ValueError('Case is outside the qualified annotation comparison cohort')
    views = json.loads(case.get('routing_views_json') or '{}')
    key = mode + ('_phase_on' if include_phase else '_phase_off')
    if key not in views:
        raise ValueError('Frozen routing view is unavailable')
    return copy.deepcopy(views[key])

def router_request(case, candidates, rate_card, cache_scenario=None, *, mode='typed_state_judgments', include_phase=False):
    if not candidates or any(not isinstance(c, dict) or not c.get('id') or not c.get('model') or 'effort' not in c for c in candidates):
        raise ValueError('Provide explicit candidate id, model and effort')
    if len({c['id'] for c in candidates}) != len(candidates):
        raise ValueError('Candidate IDs must be unique')
    return dict(task=routing_view(case, mode, include_phase),
                candidates=copy.deepcopy(candidates), rate_card=copy.deepcopy(rate_card),
                cache_scenario=copy.deepcopy(cache_scenario))
