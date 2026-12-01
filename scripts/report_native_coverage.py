"""Report actual self-contained case shards, excluding duplicate matched rows."""
from collections import Counter,defaultdict
from pathlib import Path
import argparse
import csv
import hashlib
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from router_policy_dataset import load_catalogue


def report(path):
    path=Path(path)
    columns=['source','task_family','phase','evaluation_split','case_track','grader_ready',
             'execution_qualification','native_execution_eligible','message_count','tool_result_count',
             'tool_call_count','native_task_identity','split_component_id']
    rows=load_catalogue(path,columns=columns).to_pylist()
    sources=defaultdict(Counter);details=Counter();tasks=defaultdict(set);components=defaultdict(set)
    for row in rows:
        c=sources[row['source']];c['cases']+=1;c['tool_result_messages']+=row['tool_result_count']
        c['cases_with_tool_results']+=row['tool_result_count']>0;c['multi_message_cases']+=row['message_count']>1
        c['request_structurally_eligible']+=row['native_execution_eligible'];c['legacy_grader_ready']+=row['grader_ready']
        c['native_protocol_scored_ready']+=row['execution_qualification']=='qualified_native_messages'
        c[row['evaluation_split']]+=1
        tasks[row['source']].add(row['native_task_identity']);components[row['source']].add(row['split_component_id'])
        details[(row['source'],row['task_family'],row['phase'],row['evaluation_split'],row['case_track'])]+=1
    source_rows=[dict(source=k,**dict(v),distinct_native_tasks=len(tasks[k]),split_components=len(components[k]))
                 for k,v in sorted(sources.items())]
    result=dict(cases=len(rows),parent_cases=sum(r['case_track']!='raw_trace' for r in rows),
        ungraded_trace_cases=sum(r['case_track']=='raw_trace' for r in rows),
        messages=sum(r['message_count'] for r in rows),tool_result_messages=sum(r['tool_result_count'] for r in rows),
        multi_message_cases=sum(r['message_count']>1 for r in rows),
        cases_with_tool_results=sum(r['tool_result_count']>0 for r in rows),by_source=source_rows,
        by_source_family_phase_split=[dict(source=k[0],task_family=k[1],phase=k[2],split=k[3],track=k[4],cases=v)
                                    for k,v in sorted(details.items())],model_response_generation=False)
    (path/'coverage.json').write_text(json.dumps(result,indent=2)+'\n')
    fields=['source','cases','distinct_native_tasks','split_components','development','probe_support','locked_test',
            'multi_message_cases','cases_with_tool_results','tool_result_messages','request_structurally_eligible',
            'legacy_grader_ready','native_protocol_scored_ready']
    with (path/'source-coverage.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for row in source_rows:writer.writerow({k:row.get(k,0) for k in fields})
    manifest=json.loads((path/'manifest.json').read_text())
    for name in ('coverage.json','source-coverage.csv'):
        manifest['files_sha256'][name]=hashlib.sha256((path/name).read_bytes()).hexdigest()
    (path/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    args=parser.parse_args()
    value=report(args.catalogue)
    print(json.dumps({k:v for k,v in value.items() if not k.startswith('by_')}))
