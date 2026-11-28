"""Exact published-source counts; the matched track is a subset, never additive."""
from collections import Counter, defaultdict
import csv
import json


def source_statistics(tracks, source_rules):
    rows = tracks['main'] + tracks['auxiliary']
    if len({r['example_id'] for r in rows}) != len(rows):
        raise ValueError('Cannot count duplicate published case IDs')
    matched = {r['example_id'] for r in tracks['matched']}
    if not matched <= {r['example_id'] for r in rows}:
        raise ValueError('Matched cases must be a subset of published task cases')
    result = {}
    for grouping in ('source', 'upstream'):
        groups = defaultdict(list)
        for track in ('main', 'auxiliary'):
            for row in tracks[track]:
                key = row['source'] if grouping == 'source' else source_rules[row['source']]['upstream']
                groups[key].append((track, row))
        records = []
        for key, items in sorted(groups.items()):
            values = [r for _, r in items]
            counts = Counter(r['evaluation_split'] for r in values)
            if set(counts) - {'development', 'probe_support', 'locked_test'}:
                raise ValueError('Unexpected evaluation split')
            records.append(dict(source=key, normalized_sources=';'.join(sorted({r['source'] for r in values})),
                cases=len(values), main_cases=sum(t == 'main' for t, _ in items),
                auxiliary_cases=sum(t == 'auxiliary' for t, _ in items),
                distinct_tasks=len({r['native_task_identity'] for r in values}),
                source_worlds=len({r['task_group_id'] for r in values}),
                split_components=len({r.get('split_component_id', r['task_group_id']) for r in values}),
                qualified_matched_cases=sum(r['example_id'] in matched for r in values),
                qualified_matched_development=sum(r['example_id'] in matched and r['evaluation_split'] == 'development' for r in values),
                qualified_matched_probe_support=sum(r['example_id'] in matched and r['evaluation_split'] == 'probe_support' for r in values),
                qualified_matched_locked_test=sum(r['example_id'] in matched and r['evaluation_split'] == 'locked_test' for r in values),
                development=counts['development'], probe_support=counts['probe_support'], locked_test=counts['locked_test']))
        assert sum(r['cases'] for r in records) == len(rows)
        result[grouping] = records
    return result


def write_statistics(out, tracks, source_rules):
    stats = source_statistics(tracks, source_rules)
    for grouping, values in stats.items():
        stem = 'source-counts' if grouping == 'source' else 'upstream-counts'
        (out / (stem + '.json')).write_text(json.dumps(values, indent=2) + '\n')
        with (out / (stem + '.csv')).open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(values[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(values)
