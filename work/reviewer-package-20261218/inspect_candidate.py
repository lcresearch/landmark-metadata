"""Count disclosures in the frozen T12 archive without printing any matched value.

Run from a trusted checkout. The committed digest selects one private candidate.
This inventory makes no privacy, licensing or distribution decision.
"""
import argparse
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import re
import tarfile
from zipfile import ZipFile

import verify_bundle as bundle


HERE = Path(__file__).resolve().parent
PATTERNS = {
    'local_path_prefix': r'/(?:workspace|home|Users|tmp|root|data/user|data/data|sdcard)/',
    'email_like': r'[A-Z0-9+_.-]+@[A-Z0-9_.-]+\.[A-Z]{2,}',
    'url_with_query': r'https?://[^\s"<>)]*\?',
    'credential_marker': (r'x-(?:amz|goog)-(?:credential|signature)|[?&](?:token|password|key)='
                          r'|BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_|github_pat_|AKIA[0-9A-Z]{16}'
                          r'|Bearer\s+[A-Z0-9._-]+'),
}


def load_candidate(path):
    receipt = bundle.loads((HERE / 'VALIDATION.json').read_bytes())
    with path.open('rb') as stream:
        data = stream.read(receipt['candidate']['bytes'] + 1)
    pin = (HERE / 'CANDIDATE.sha256').read_text().split()[0]
    bundle.require(bundle.digest(data) == pin == receipt['candidate']['sha256'],
                   'Expected the frozen T12 candidate')
    with ZipFile(BytesIO(data)) as archive:
        payloads = {name: archive.read(name) for name in archive.namelist()}
    manifest, streams = bundle.validate_payloads(payloads)
    return payloads, manifest, streams


def text_counts(texts):
    return {name: sum(len(re.findall(pattern, text, re.IGNORECASE)) for text in texts)
            for name, pattern in PATTERNS.items()}


def inventory(payloads, streams):
    outer = [data.decode() for name, data in payloads.items()
             if not name.endswith(('.tar', '.rgb'))]
    inner = [data.decode() for files in streams.values()
             for name, data in files.items() if name.endswith('.json')]
    headers = []
    for name, data in payloads.items():
        if name.endswith('.tar'):
            with tarfile.open(fileobj=BytesIO(data), mode='r:') as archive:
                headers.extend(archive.getmembers())

    reference = Counter(payloads['data/reference.txt'].decode().splitlines()[1:])
    platforms, records, lists, matches, entries, stacks = set(), 0, 0, 0, 0, 0
    for (arm, _), files in streams.items():
        result = bundle.loads(files['result.json'])
        records += 1
        platforms.add(result['platform'])
        stacks += sum('stack_trace' in item for item in [result, *result.get('observations', [])])
        for name, data in files.items():
            if not name.endswith('-decoded.json'):
                continue
            rows = bundle.loads(data)
            if arm == 'task':
                rows = rows[0]['categories']
            lists += 1
            entries += len(rows)
            matches += Counter(row['label'] for row in rows) == reference
    return dict(zip_members=len(payloads), tar_headers=len(headers),
                regular_tar_files=sum(h.isfile() for h in headers),
                owner_pairs=len({(h.uid, h.gid, h.uname, h.gname) for h in headers}),
                distinct_tar_mtimes=len({h.mtime for h in headers}),
                platform_records=records, distinct_platforms=len(platforms),
                stack_traces=stacks, decoded_lists=lists, label_fields=entries,
                reference_distinct_after_background=len(reference),
                lists_matching_reference_multiset=matches,
                outer_texts=len(outer), device_json_files=len(inner),
                outer_matches=text_counts(outer), device_matches=text_counts(inner))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', type=Path)
    payloads, _, streams = load_candidate(parser.parse_args().candidate)
    print(json.dumps(inventory(payloads, streams), indent=2))


if __name__ == '__main__':
    main()
