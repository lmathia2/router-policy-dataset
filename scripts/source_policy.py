"""Source publication decisions backed by the recorded publisher review."""
import json


def policy(source, root):
    records = json.loads((root / 'docs/license-review.json').read_text())['sources']
    matches = [r for r in records if r['source'] == source]
    if len(matches) != 1:
        raise ValueError('Missing or duplicate source policy: ' + source)
    return matches[0]


def row_is_allowed(row, rule):
    if not rule['public_data_allowed']:
        return False
    if 'allowed_example_ids' in rule:
        return row['example_id'] in rule['allowed_example_ids']
    domains = rule.get('allowed_native_domains')
    if domains is not None:
        domain = json.loads(row['source_ref_json']).get('source_qa_restoration', {}).get('domain')
        return domain in domains
    return True
