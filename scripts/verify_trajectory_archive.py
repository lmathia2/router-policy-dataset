"""Read every typed archive shard back and verify hashes, roles and split parity."""
from collections import Counter
from pathlib import Path
import argparse
import json
import time
import pyarrow.parquet as pq
import convert_trajectory_archive as c


def verify(archive,split_map):
    archive=Path(archive);report=json.loads((archive/'manifest.json').read_text())
    mapping=json.loads(Path(split_map).read_text())
    assert c.sha(c.enc(mapping))==report['split_mapping_sha256']
    seen={};alias_assignments={};rows=0;total_messages=0;roles=Counter();eligible=0;started=time.monotonic()
    for shard in report['files']:
        path=archive/shard['file']
        assert c.filehash(path)==shard['sha256']
        assert pq.read_schema(path).field('messages').type==c.MESSAGE_TYPE
        count=0
        columns=['trajectory_id','native_task_identity','lineage_anchors_json','evaluation_split','split_component_id',
                 'messages','canonical_messages_sha256','grader_ready','evaluation_eligible',
                 'eligible_for_scored_evaluation','request_eligible']
        for batch in pq.ParquetFile(path).iter_batches(columns=columns,batch_size=8):
            for row in batch.to_pylist():
                assert c.sha(c.enc(row['messages']))==row['canonical_messages_sha256']
                assert not row['grader_ready'] and not row['evaluation_eligible']
                assert not row['eligible_for_scored_evaluation']
                identity=row['native_task_identity']
                assignment=(row['evaluation_split'],row['split_component_id'])
                assert identity not in seen or seen[identity]==assignment
                seen[identity]=assignment
                for alias in [identity]+json.loads(row['lineage_anchors_json']):
                    assert alias not in alias_assignments or alias_assignments[alias]==assignment
                    alias_assignments[alias]=assignment
                if identity in mapping:
                    expected=mapping[identity]
                    assert assignment==(expected['evaluation_split'],expected['split_component_id'])
                else:
                    assert assignment==tuple(c.assignment(row,mapping)[k] for k in ('evaluation_split','split_component_id'))
                roles.update(message['role'] for message in row['messages'])
                total_messages+=len(row['messages']);eligible+=row['request_eligible']
                count+=1;rows+=1
        assert count==shard['rows']
    assert rows==report['rows'] and dict(roles)==report['roles']
    result=dict(status='full_typed_archive_readback_passed',rows=rows,native_tasks=len(seen),
        messages=total_messages,roles=dict(roles),structurally_buildable_requests=eligible,
        evaluation_eligible_rows=0,source_files_verified=len(report['files']),
        cross_split_native_tasks=0,cross_split_lineage_aliases=0,active_archive_assignment_mismatches=0,
        typed_message_hash_mismatches=0,response_generation=False,
        source_manifest_sha256=c.filehash(archive/'manifest.json'),
        verifier_sha256=c.filehash(__file__),elapsed_seconds=round(time.monotonic()-started,3))
    (archive/'readback-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,required=True)
    parser.add_argument('--split-map',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(verify(args.archive,args.split_map),indent=2))
