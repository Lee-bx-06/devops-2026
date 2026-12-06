"""B09 receipt for A09's E13 exchange package (241250068 / B3).

The package is published by A09 at:
  https://github.com/Viyangle/devops-2026-a
  labs/e13e14/exchange/E13-A09-exchange-241250033-r2.tar.gz
  sha256 e64a06174bbb095f66d50d83bf9eeb8ea289a9f63170f9dca41f96063a09a696

Subcommands
-----------
verify   Check the archive/member hashes, extract to data/e13-a09, clone the
         project bundle, resolve base/target, and print the prepared requests.
run      verify first, then run B09's e11-b (consume A's live report) and
         e11-a (B09's own EChecker on A09's project) with fresh work/ dirs.
receipt  Summarise the two runs into e13/evidence/a09-receipt-<sid>.json.

Exit codes: 0 all checks passed, 1 verification or run failed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_SHA = 'e64a06174bbb095f66d50d83bf9eeb8ea289a9f63170f9dca41f96063a09a696'
ARCHIVE_DIR = 'E13-A09-exchange-241250033-r2'
DEST = ROOT / 'data' / 'e13-a09'
BASE = '0ef512bc6b3b4b4363045deb13033b2f7e28e692'
TARGET = '62770bc46cf558cbbf5858bfc327ba04b7c8da42'
REPORT_SHA = '23a0ea1cd7e081c49e839923e84d58e444f3a147261f5e4cec46f93b2ee3dd8d'
SOURCE_REPORT = {
    'job_id': 'job-f08a83417b734410b59cd9c359edb0aa',
    'trace_id': 'trace-e92709489d7b4bd5b25e708184e12415',
    'uri': 'artifact://job-f08a83417b734410b59cd9c359edb0aa/incremental-check.json',
    'sha256': '86cfb084ebb36afb8714e4500b6ddfafc4a198a10ad4339bf6c8cb88b8ee3b52',
    'bytes': 2748,
}
EXPECTED_MD = ('helper.o', 'reorder_policy.h')
MEMBERS = {
    f'{ARCHIVE_DIR}/fixed-md.json': REPORT_SHA,
    f'{ARCHIVE_DIR}/c1-a/incremental-check.json': SOURCE_REPORT['sha256'],
    f'{ARCHIVE_DIR}/candidate.Dockerfile':
        '584e5a98463d399c07a71fc8b8f3826e0369c4b773e825b3a1fb44b52b3bc521',
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fail(message: str) -> int:
    print('FAIL ' + message, file=sys.stderr)
    return 1


def verify_archive(archive: Path) -> int:
    if not archive.is_file():
        return fail(f'archive not found: {archive}')
    got = sha(archive)
    print(f'archive sha256={got}')
    if got != ARCHIVE_SHA:
        return fail(f'archive sha256 mismatch, expected {ARCHIVE_SHA}')
    with tarfile.open(archive, 'r:gz') as handle:
        for member in handle.getmembers():
            if member.isfile():
                stream = handle.extractfile(member)
                if stream is None:
                    return fail(f'unreadable member: {member.name}')
                stream.read()  # tarfile raises on truncated or corrupt members
        for name, want in MEMBERS.items():
            member = handle.extractfile(name)
            if member is None:
                return fail(f'missing member: {name}')
            data = member.read()
            got_member = hashlib.sha256(data).hexdigest()
            if got_member != want:
                return fail(f'member sha256 mismatch: {name}')
            print(f'member ok {name} {got_member} bytes={len(data)}')
    return 0


def extract(archive: Path) -> int:
    if DEST.exists():
        print(f'{DEST} already exists; preserve prior evidence')
        return 0
    with tarfile.open(archive, 'r:gz') as handle:
        handle.extractall(ROOT / 'data')
    extracted = ROOT / 'data' / ARCHIVE_DIR
    if not extracted.is_dir():
        return fail(f'unexpected archive layout, missing {extracted}')
    extracted.rename(DEST)
    print(f'extracted -> {DEST.relative_to(ROOT).as_posix()}')
    return 0


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True).strip()


def clone_bundle() -> int:
    repo = DEST / 'repo'
    if repo.exists():
        print(f'{repo.relative_to(ROOT).as_posix()} already exists')
    else:
        proc = subprocess.run(['git', 'clone', 'a09-project.bundle', 'repo'],
                              cwd=DEST, capture_output=True, text=True)
        if proc.returncode != 0:
            return fail('git clone a09-project.bundle failed: ' + proc.stderr.strip()[-400:])
    for label, revision in (('base', BASE), ('target', TARGET)):
        try:
            resolved = git(repo, 'rev-parse', '--verify', revision + '^{commit}')
        except subprocess.CalledProcessError:
            return fail(f'{label} {revision} does not resolve in the bundle')
        if resolved != revision:
            return fail(f'{label} resolved to {resolved}')
        print(f'{label}={resolved}')
    print('head=' + git(repo, 'rev-parse', 'HEAD'))
    return 0


def write_requests() -> int:
    template = json.loads((DEST / 'request-b09.json').read_text(encoding='utf-8'))
    if template.get('fixed_report_sha256') != REPORT_SHA:
        return fail('request-b09.json pins an unexpected fixed_report_sha256')
    a09_report = DEST / 'fixed-md.json'
    if sha(a09_report) != REPORT_SHA:
        return fail('fixed-md.json sha256 mismatch after extraction')
    findings = json.loads(a09_report.read_text(encoding='utf-8')).get('data', {}).get('findings', [])
    missing = {(item.get('target'), item.get('dependency'))
               for item in findings if item.get('type') == 'MISSING'}
    print('fixed-md MISSING=' + repr(sorted(missing)))
    if EXPECTED_MD not in missing:
        return fail(f'expected MISSING {EXPECTED_MD} in the fixed report')
    own = {key: template[key] for key in ('repo', 'base', 'target', 'candidate', 'expected_output')}
    own['mode'] = 'e11-a'
    out = DEST / 'request-e11-a.json'
    if out.exists():
        print(f'{out.relative_to(ROOT).as_posix()} already exists')
    else:
        out.write_text(json.dumps(own, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('requests: ' + ', '.join(p.name for p in (DEST / 'request-b09.json', out)))
    return 0


def pick_out(base: Path) -> Path:
    """Reuse a successful output directory; otherwise pick the next free name."""
    if not base.exists():
        return base
    result = base / 'result.json'
    if result.is_file():
        try:
            if json.loads(result.read_text(encoding='utf-8')).get('status') == 'SUCCEEDED':
                print('reuse existing ' + base.relative_to(ROOT).as_posix())
                return base
        except json.JSONDecodeError:
            pass
    index = 2
    while True:
        candidate = base.with_name(f'{base.name}-{index:02d}')
        if not candidate.exists():
            print(f'previous attempt kept at {base.relative_to(ROOT).as_posix()}; '
                  f'new output {candidate.relative_to(ROOT).as_posix()}')
            return candidate
        index += 1


def run_pipeline(request: Path, out: Path, python: str) -> tuple[int, dict]:
    console = out.parent / (out.name + '.console.log')
    console.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run([python, 'run_e11e12.py', 'run', '--request', str(request),
                           '--out', str(out.relative_to(ROOT))],
                          cwd=ROOT, capture_output=True, text=True)
    console.write_text(proc.stdout + proc.stderr, encoding='utf-8')
    print(f'{request.name} exit={proc.returncode} out={out.relative_to(ROOT).as_posix()} '
          f'log={console.relative_to(ROOT).as_posix()}')
    result_path = out / 'result.json'
    result = json.loads(result_path.read_text(encoding='utf-8')) if result_path.is_file() else {}
    error = result.get('error')
    if isinstance(error, dict) and error.get('code') == 'DRAFT_FAILED':
        print('DRAFT_FAILED: if the build log shows apt/network failures, replace '
              'data/e13-a09/candidate.Dockerfile with a mirror-reachable variant '
              '(A09 allows this; record the new SHA-256) and rerun.')
    return proc.returncode, result


def envelope_check(out: Path) -> dict:
    evidence = out / 'fixed-md-input.json'
    check = {'evidence_dir': out.relative_to(ROOT).as_posix(), 'envelope_present': evidence.is_file()}
    if evidence.is_file():
        envelope = json.loads(evidence.read_text(encoding='utf-8'))
        source = envelope.get('source_report')
        check['source_report'] = source
        check['source_report_matches_expected'] = source == SOURCE_REPORT
        check['commit'] = envelope.get('commit')
        check['commit_matches_target'] = envelope.get('commit') == TARGET
    return check


def summarise(last: dict, receipt: dict) -> dict:
    rows = {}
    for case, result in last.items():
        rows[case] = {
            'status': result.get('status'),
            'stages': [stage.get('name') for stage in result.get('stages', [])],
            'job_id': result.get('job_id'),
            'trace_id': result.get('trace_id'),
            'base_commit': result.get('base_commit'),
            'target_commit': result.get('target_commit'),
            'artifacts': len(result.get('artifacts', [])),
            'error': result.get('error'),
        }
    receipt['runs'] = rows
    return receipt


def cmd_verify(args: argparse.Namespace) -> int:
    code = verify_archive(Path(args.archive).resolve())
    if code:
        return code
    code = extract(Path(args.archive).resolve())
    if code:
        return code
    code = clone_bundle()
    if code:
        return code
    return write_requests()


def cmd_run(args: argparse.Namespace) -> int:
    code = cmd_verify(args)
    if code:
        return code
    last = {}
    out_b = pick_out(ROOT / 'work' / 'e13-a09-c1-b-01')
    code, last['e11-b'] = run_pipeline(DEST / 'request-b09.json', out_b, args.python)
    out_a = pick_out(ROOT / 'work' / 'e13-a09-c1-a-01')
    code_a, last['e11-a'] = run_pipeline(DEST / 'request-e11-a.json', out_a, args.python)
    check = envelope_check(out_b)
    print('envelope check: ' + json.dumps(check, ensure_ascii=False))
    candidate_sha = sha(DEST / 'candidate.Dockerfile')
    a09_candidate = '584e5a98463d399c07a71fc8b8f3826e0369c4b773e825b3a1fb44b52b3bc521'
    if candidate_sha != a09_candidate:
        print('note: candidate.Dockerfile was adapted locally; '
              f'sha256 {candidate_sha} != A09 manifest {a09_candidate}')
    receipt = {
        'schema_version': 'e13-a09-receipt-1',
        'student': args.sid,
        'executed_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'host': platform.platform(),
        'archive_sha256': ARCHIVE_SHA,
        'report_sha256': REPORT_SHA,
        'candidate_sha256_used': candidate_sha,
        'a09_candidate_sha256': a09_candidate,
        'a09_source_report': SOURCE_REPORT,
        'envelope_check': check,
    }
    receipt = summarise(last, receipt)
    out = ROOT / 'e13' / 'evidence' / f'a09-receipt-{args.sid}.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('receipt=' + out.relative_to(ROOT).as_posix())
    ok = (code == 0 and code_a == 0 and check.get('source_report_matches_expected') is True
          and check.get('commit_matches_target') is True)
    return 0 if ok else 1


def cmd_receipt(args: argparse.Namespace) -> int:
    path = ROOT / 'e13' / 'evidence' / f'a09-receipt-{args.sid}.json'
    if not path.is_file():
        return fail(f'receipt not found: {path}')
    data = json.loads(path.read_text(encoding='utf-8'))
    print('| 用例 | 状态 | 阶段 | job_id | trace_id | 产物 |')
    print('| --- | --- | --- | --- | --- | --- |')
    for case, row in data.get('runs', {}).items():
        print(f"| {case} | {row['status']} | {'->'.join(row['stages'])} | `{row['job_id']}` | "
              f"`{row['trace_id']}` | {row['artifacts']} |")
    check = data.get('envelope_check', {})
    print('source_report_matches_expected=' + str(check.get('source_report_matches_expected')))
    print('commit_matches_target=' + str(check.get('commit_matches_target')))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    for name, func, text in (('verify', cmd_verify, 'verify archive and prepare data/e13-a09'),
                             ('run', cmd_run, 'verify, then run e11-b and e11-a')):
        item = sub.add_parser(name, help=text)
        item.add_argument('--archive', required=True, help='E13-A09-exchange-241250033-r2.tar.gz')
        item.add_argument('--python', default='python3')
        item.add_argument('--sid', default='241250068')
        item.set_defaults(func=func)
    item = sub.add_parser('receipt', help='print the recorded receipt table')
    item.add_argument('--sid', default='241250068')
    item.set_defaults(func=cmd_receipt)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == '__main__':
    raise SystemExit(main())
