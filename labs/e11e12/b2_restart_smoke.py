"""B2 HTTP restart check using this repository's own disposable API container."""

import argparse
import json
import subprocess
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def get(url):
    with urllib.request.urlopen(url, timeout=5) as response:
        return json.load(response)


def post(url, body):
    request = urllib.request.Request(
        url, json.dumps(body).encode(), {'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.load(response)


def container_on(port):
    result = subprocess.check_output(
        ['docker', 'ps', '-q', '--filter', f'publish={port}'], text=True
    ).splitlines()
    if len(result) > 1:
        raise RuntimeError(f'Multiple containers publish port {port}; refusing to stop any')
    return result[0] if result else None


def wait_until(predicate, seconds=45):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            value = predicate()
            if value:
                return value
        except (OSError, urllib.error.URLError):
            pass
        time.sleep(0.05)
    raise TimeoutError('API did not reach the expected state')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--port', type=int, default=18086)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or container_on(args.port):
        parser.error('Use a free, non-privileged port')
    out = args.out.resolve()
    if not out.is_relative_to((ROOT / 'work').resolve()) or out.exists():
        parser.error('Use a new directory below work/')
    out.mkdir(parents=True)
    url = f'http://127.0.0.1:{args.port}'
    request = json.loads(args.request.read_text(encoding='utf-8'))
    if request.get('mode') != 'e12':
        parser.error('Use a valid E12 request')
    run_id = uuid.uuid4().hex
    server_log = (out / 'server.log').open('w', encoding='utf-8')
    process = None
    owned = set()

    def start():
        nonlocal process
        process = subprocess.Popen(
            ['python3', 'run_e11e12.py', 'serve', '--port', str(args.port)],
            cwd=ROOT, stdout=server_log, stderr=subprocess.STDOUT,
        )
        wait_until(lambda: get(url + '/health').get('status') == 'ok')
        cid = wait_until(lambda: container_on(args.port))
        owned.add(cid)
        return cid

    def stop(cid):
        if cid not in owned:
            raise RuntimeError('Refusing to stop an unowned container')
        subprocess.run(['docker', 'kill', cid], check=True, capture_output=True)
        process.wait(timeout=20)

    try:
        first_cid = start()
        with (out / 'idempotency-console.log').open('w', encoding='utf-8') as api_log:
            subprocess.run([
                'python3', 'labs/e11e12/b2_api_smoke.py', '--request', str(args.request),
                '--out', str(out / 'idempotency'), '--url', url,
            ], cwd=ROOT, check=True, stdout=api_log, stderr=subprocess.STDOUT)
        completed = post(url + '/v1/jobs', {
            'idempotency_key': 'b2-completed-' + run_id, 'input': request,
        })
        completed_before = wait_until(
            lambda: (lambda state: state if state['status'] in ('SUCCEEDED', 'FAILED') else None)(
                get(url + '/v1/jobs/' + completed['job_id'])
            ), seconds=600,
        )
        if completed_before['status'] != 'SUCCEEDED':
            raise RuntimeError(f'Completed job failed: {completed_before}')
        running = post(url + '/v1/jobs', {
            'idempotency_key': 'b2-running-' + run_id, 'input': request,
        })
        running_before = wait_until(
            lambda: (lambda state: state if state['status'] == 'RUNNING' else None)(
                get(url + '/v1/jobs/' + running['job_id'])
            ), seconds=10,
        )
        stop(first_cid)
        second_cid = start()
        completed_after = get(url + '/v1/jobs/' + completed['job_id'])
        running_after = get(url + '/v1/jobs/' + running['job_id'])
        record = {
            'completed_job': {'before': completed_before, 'after': completed_after},
            'running_job': {'before': running_before, 'after': running_after},
            'server_container_ids': [first_cid, second_cid],
            'restart_verified': (
                completed_after['status'] == 'SUCCEEDED'
                and completed_after.get('trace_id') == completed_before.get('trace_id')
                and running_after['status'] == 'FAILED'
                and running_after.get('error', {}).get('code') == 'SERVER_RESTARTED'
            ),
        }
        (out / 'result.json').write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
        )
        print(json.dumps({
            'completed_after': completed_after['status'],
            'running_after': running_after['status'],
            'running_error': running_after.get('error', {}).get('code'),
            'restart_verified': record['restart_verified'],
        }))
        if not record['restart_verified']:
            raise RuntimeError('Restart states do not match the contract')
    finally:
        cid = container_on(args.port)
        if cid in owned:
            subprocess.run(['docker', 'kill', cid], capture_output=True)
        if process is not None:
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        server_log.close()


if __name__ == '__main__':
    main()
