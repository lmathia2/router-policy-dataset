"""Portable graders for the explicitly constructed expansion contracts."""
from collections import Counter
import json
import math
import re
import string


def normalize_answer(text):
    text = str(text).lower().translate(str.maketrans('', '', string.punctuation))
    return ' '.join(re.sub(r'\b(a|an|the)\b', ' ', text).split())


def equivalent(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isfinite(a) and math.isfinite(b) and math.isclose(a, b, rel_tol=0, abs_tol=1e-8)
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(equivalent(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(equivalent(x, y) for x, y in zip(a, b))
    return type(a) is type(b) and a == b


def grade(case, response):
    spec = json.loads(case['grader_spec_json'])
    if spec['kind'] not in ('expansion_json_exact_v1', 'expansion_hotpot_native_v1',
                            'trace_observation_audit_v1', 'source_tier_agreement_v1'):
        raise ValueError('Unsupported grader kind')
    if response is None:
        return dict(status='unknown', passed_all=None, reason='no_response')
    def pairs(items):
        value = {}
        for k, v in items:
            if k in value:
                raise ValueError('duplicate JSON key')
            value[k] = v
        return value
    try:
        value = json.loads(response, object_pairs_hook=pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite JSON')))
    except (ValueError, TypeError):
        return dict(status='graded', passed_all=False, quality=0.0, reason='invalid_json')
    reference = spec['reference']
    if spec['kind'] == 'trace_observation_audit_v1':
        if (not isinstance(value, dict) or set(value) != {'recent_calls', 'gate'}
                or not isinstance(value['recent_calls'], list)
                or any(not isinstance(c, dict) or set(c) != {'tool', 'arguments', 'exit_code', 'status'}
                       or not isinstance(c['arguments'], dict)
                       or (c['exit_code'] is not None and type(c['exit_code']) is not int)
                       for c in value['recent_calls'])):
            return dict(status='graded', passed_all=False, quality=0.0, reason='output_contract')
    if spec['kind'] in ('expansion_json_exact_v1', 'trace_observation_audit_v1', 'source_tier_agreement_v1'):
        passed = equivalent(value, reference)
        result = dict(status='graded', passed_all=passed, quality=float(passed))
        if spec['kind'] == 'trace_observation_audit_v1':
            result['gate_accuracy'] = float(isinstance(value, dict) and value.get('gate') == reference['gate'])
            result['recent_call_exact'] = float(isinstance(value, dict) and equivalent(value.get('recent_calls'), reference['recent_calls']))
            result['metric_scope'] = 'constructed_observation_audit_not_original_task_success'
        elif spec['kind'] == 'source_tier_agreement_v1':
            result['metric_scope'] = 'publisher_tier_agreement_not_candidate_response_quality'
        return result
    if spec['kind'] != 'expansion_hotpot_native_v1':
        raise ValueError('Unsupported grader kind')
    if not isinstance(value, dict) or set(value) != {'answer', 'supporting_facts'} or not isinstance(value['answer'], str):
        return dict(status='graded', passed_all=False, quality=0.0, reason='output_contract')
    a, b = normalize_answer(value['answer']), normalize_answer(reference['answer'])
    common = sum((Counter(a.split()) & Counter(b.split())).values())
    if a in ('yes', 'no', 'noanswer') or b in ('yes', 'no', 'noanswer'):
        common = common if a == b else 0
    precision = common / len(a.split()) if a else 0
    recall = common / len(b.split()) if b else 0
    answer_f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
    facts = value['supporting_facts']
    if not isinstance(facts, list) or any(not isinstance(f, list) or len(f) != 2 or
            not isinstance(f[0], str) or type(f[1]) is not int for f in facts):
        return dict(status='graded', passed_all=False, quality=0.0, reason='support_contract')
    predicted, target = {tuple(f) for f in facts}, {tuple(f) for f in reference['supporting_facts']}
    sp = len(predicted & target) / len(predicted) if predicted else 0
    sr = len(predicted & target) / len(target) if target else 0
    joint_p, joint_r = precision * sp, recall * sr
    joint_f1 = 2 * joint_p * joint_r / (joint_p + joint_r) if joint_p + joint_r else 0
    passed = a == b and predicted == target
    return dict(status='graded', passed_all=passed, quality=joint_f1, answer_em=float(a == b),
                answer_f1=answer_f1, supporting_fact_em=float(predicted == target),
                metric_scope='native_annotation_matching_not_exhaustive_semantic_equivalence')
