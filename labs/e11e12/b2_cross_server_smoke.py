"""Submit an A-side E11-A job over SSH forwarding and prepare verified B input."""

import argparse
import hashlib
import json
import time
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def container_path(path):
    resolved = path.resolve()
    if not resolved.is_relative_to(ROOT):
        raise ValueError('Cross-server B path must stay inside this repository')
    return '/course/' + resolved.relative_to(ROOT).as_posix()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def get(url):
    with urllib.request.urlopen(url, timeout=15) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--a-url', required=True)
    parser.add_argument('--a-request', required=True, type=Path)
    parser.add_argument('--b-project', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--data-out', required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists() or args.data_out.exists():
        parser.error('Use fresh output directories to preserve earlier evidence')
    request = json.loads(args.a_request.read_text(encoding='utf-8'))
    if request.get('mode') != 'e11-a':
        parser.error('A request must be E11-A')
    endpoint = args.a_url.rstrip('/')
    args.out.mkdir(parents=True)
    args.data_out.mkdir(parents=True)
    save(args.out / 'a-request.json', request)
    envelope = {
        'idempotency_key': 'b2-cross-241250053-' + uuid.uuid4().hex,
        'input': request,
    }
    post = urllib.request.Request(
        endpoint + '/v1/jobs', json.dumps(envelope).encode(),
        {'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(post, timeout=15) as response:
        if response.status != 202:
            raise RuntimeError(f'A POST returned HTTP {response.status}')
        submitted = json.load(response)
    save(args.out / 'a-post-response.json', submitted)
    job_id = submitted['job_id']
    deadline = time.monotonic() + 300
    while time.monotonic() < deadline:
        state = get(f'{endpoint}/v1/jobs/{job_id}')
        if state['status'] in ('SUCCEEDED', 'FAILED', 'TIMED_OUT'):
            break
        time.sleep(1)
    else:
        raise TimeoutError('A job did not finish in five minutes')
    save(args.out / 'a-job-state.json', state)
    if state['status'] != 'SUCCEEDED':
        raise RuntimeError(f'A job failed: {state}')
    result = get(f'{endpoint}/v1/jobs/{job_id}/artifacts')
    save(args.out / 'a-result.json', result)
    if result['target_commit'] != request['target']:
        raise ValueError('A result target commit differs from its request')
    stage = next(x for x in result['stages'] if x['name'] == 'incremental-check')
    artifact = stage['artifact']
    if artifact['uri'] != f'artifact://{job_id}/incremental-check.json':
        raise ValueError('Unexpected A incremental-report artifact URI')
    with urllib.request.urlopen(
        f'{endpoint}/v1/jobs/{job_id}/files/incremental-check.json', timeout=15
    ) as response:
        raw = response.read()
        header_hash = response.headers['X-Content-SHA256']
    digest = hashlib.sha256(raw).hexdigest()
    if digest != artifact['sha256'] or digest != header_hash or len(raw) != artifact['bytes']:
        raise ValueError('A report byte/hash mismatch during cross-server transfer')
    (args.out / 'a-incremental-check.json').write_bytes(raw)
    report = json.loads(raw)
    if (report['kind'], report['status'], report['commit'], report['job_id'], report['trace_id']) != (
        'incremental-check', 'SUCCEEDED', request['target'], job_id, result['trace_id']
    ):
        raise ValueError('A report envelope or job identity mismatch')
    fixed = {
        'schema_version': 'e11e12-1', 'kind': 'fixed-md', 'status': 'SUCCEEDED',
        'commit': request['target'], 'data': report['data'],
        'source_report': {'job_id': job_id, 'trace_id': result['trace_id'], 'sha256': digest},
    }
    fixed_path = args.data_out / 'fixed-md.json'
    save(fixed_path, fixed)
    source = args.b_project.resolve()
    b_request = {
        'mode': 'e11-b', 'repo': container_path(source / 'repo'),
        'base': request['base'], 'target': request['target'],
        'candidate': container_path(source / 'candidate.Dockerfile'),
        'fixed_report': container_path(fixed_path),
        'expected_output': request.get('expected_output', '1'),
        'build_timeout': 600,
    }
    save(args.data_out / 'e11-b.json', b_request)
    save(args.out / 'transfer-check.json', {
        'a_job_id': job_id, 'a_trace_id': result['trace_id'],
        'a_report_sha256': digest, 'a_target_commit': result['target_commit'],
        'b_request': str(args.data_out / 'e11-b.json'),
    })
    print(json.dumps({'status': 'A_REPORT_VERIFIED', 'job_id': job_id,
                      'trace_id': result['trace_id'], 'sha256': digest}))


if __name__ == '__main__':
    main()
