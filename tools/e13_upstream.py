"""E13 helpers: three teacher-released projects and partner (A/B swap) requests.

Subcommands
-----------
prepare       Extract e13-upstream-student.zip into data/, then write one
              request-e12.json per project from the last two Git commits
              (target=HEAD, base=HEAD~1) and print the C0/C1 SHAs.
run           Run each project through run_e11e12.py with a fresh work/ dir,
              keep the console log, and summarise status per project.
summary       Print the summary table from the recorded summary JSON.
make-request  Build a mode e11-a/e11-b/e12 request for a partner project
              (A09 swap) with /course paths, full-SHA validation and an
              optional fixed_report/fixed_report_sha256 pair.

Exit codes: 0 success, 1 at least one project failed (run) or usage error.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DEST = 'data/e13-upstream-student'
CASES = ('H1-jsmn', 'H2-inih', 'H3-tiny-aes')
SHA40 = re.compile(r'[0-9a-f]{40}')


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True).strip()


def container_path(path: Path) -> str:
    """Map a repository path to the /course path used inside the lab container."""
    resolved = path.resolve()
    try:
        relative = resolved.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise SystemExit(f'path must live inside the repository: {path}') from exc
    return '/course/' + relative.as_posix()


def last_two_commits(repo: Path) -> tuple[str, str]:
    lines = git(repo, 'rev-list', '--max-count=2', 'HEAD').splitlines()
    if len(lines) != 2 or not all(SHA40.fullmatch(x) for x in lines):
        raise SystemExit(f'expected two commits in {repo}')
    return lines[0], lines[1]  # target, base


def upstream_source(repo: Path) -> str:
    doc = repo / 'UPSTREAM.md'
    if not doc.is_file():
        return ''
    first = [line.strip() for line in doc.read_text(encoding='utf-8').splitlines() if line.strip()]
    return ' | '.join(first[:2])


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def cmd_prepare(args: argparse.Namespace) -> int:
    archive = Path(args.zip).resolve()
    dest = (ROOT / args.dest).resolve()
    if not archive.is_file():
        print(f'archive not found: {archive}', file=sys.stderr)
        return 1
    if dest.exists():
        print(f'{dest} already exists; preserve prior evidence and inspect it first', file=sys.stderr)
        return 1
    with zipfile.ZipFile(archive) as z:
        bad = z.testzip()
        if bad is not None:
            print(f'corrupt archive member: {bad}', file=sys.stderr)
            return 1
        z.extractall(dest.parent)
    if not dest.is_dir():
        print(f'unexpected archive layout, missing {dest}', file=sys.stderr)
        return 1

    rows = []
    for name in CASES:
        folder = dest / name
        repo = folder / 'repo'
        if not (repo / '.git').exists():
            print(f'missing Git repository: {repo}', file=sys.stderr)
            return 1
        target, base = last_two_commits(repo)
        request = {
            'mode': 'e12',
            'repo': container_path(repo),
            'base': base,
            'target': target,
            'candidate': container_path(folder / 'candidate.Dockerfile'),
            'expected_output': '1',
            'build_timeout': 600,
        }
        out = folder / 'request-e12.json'
        if out.exists():
            print(f'request already exists: {out}', file=sys.stderr)
            return 1
        write_json(out, request)
        rows.append({
            'case': name,
            'base': base,
            'target': target,
            'request': str(out.relative_to(ROOT).as_posix()),
            'upstream': upstream_source(repo),
        })

    summary = {'schema_version': 'e13-upstream-1', 'projects': rows}
    write_json(dest / 'prepared.json', summary)
    print('| 用例 | base (C0) | target (C1) | 上游来源 |')
    print('| --- | --- | --- | --- |')
    for row in rows:
        print(f"| {row['case']} | `{row['base']}` | `{row['target']}` | {row['upstream']} |")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    dest = (ROOT / args.dest).resolve()
    work = ROOT / 'work'
    sys_sha = git(ROOT, 'rev-parse', 'HEAD')
    rows = []
    failed = 0
    for name in args.cases:
        folder = dest / name
        request = folder / 'request-e12.json'
        out = work / f'e13-{name}-01'
        if not request.is_file():
            print(f'missing request, run prepare first: {request}', file=sys.stderr)
            return 1
        if out.exists():
            print(f'skip {name}: {out} already exists (preserve it)')
            existing = read_result(out)
            rows.append(summarise(name, request, out, existing, skipped=True))
            continue
        console = work / f'e13-{name}-01.console.log'
        console.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(
            [args.python, 'run_e11e12.py', 'run', '--request', str(request),
             '--out', str(out.relative_to(ROOT))],
            cwd=ROOT, capture_output=True, text=True)
        console.write_text(proc.stdout + proc.stderr, encoding='utf-8')
        print(f'{name} exit={proc.returncode} log={console.relative_to(ROOT).as_posix()}')
        result = read_result(out)
        row = summarise(name, request, out, result, returncode=proc.returncode)
        rows.append(row)
        if result.get('status') != 'SUCCEEDED':
            failed += 1

    summary = {'schema_version': 'e13-upstream-1', 'source_commit': sys_sha,
               'projects': rows}
    evidence = ROOT / 'e13' / 'evidence'
    target = evidence / f'h-projects-{args.sid}.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    write_json(target, summary)
    print(f'summary={target.relative_to(ROOT).as_posix()}')
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return 0 if failed == 0 else 1


def read_result(out: Path) -> dict:
    path = out / 'result.json'
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except json.JSONDecodeError:
        return {'status': 'UNREADABLE', 'error': 'result.json is not valid JSON'}


def summarise(name: str, request: Path, out: Path, result: dict,
              returncode: int | None = None, skipped: bool = False) -> dict:
    req = json.loads(request.read_text(encoding='utf-8'))
    row = {
        'case': name,
        'base': req.get('base'),
        'target': req.get('target'),
        'evidence': str(out.relative_to(ROOT).as_posix()),
        'status': result.get('status'),
        'stages': [stage.get('name') for stage in result.get('stages', [])],
        'job_id': result.get('job_id'),
        'trace_id': result.get('trace_id'),
        'artifacts': len(result.get('artifacts', [])),
        'error': result.get('error'),
    }
    if returncode is not None:
        row['exit_code'] = returncode
    if skipped:
        row['skipped'] = True
    return row


def cmd_summary(args: argparse.Namespace) -> int:
    evidence = (ROOT / args.summary_file).resolve()
    if not evidence.is_file():
        print(f'summary not found: {evidence}', file=sys.stderr)
        return 1
    data = json.loads(evidence.read_text(encoding='utf-8'))
    print('| 用例 | base | target | 状态 | 阶段 | 产物 | 证据 |')
    print('| --- | --- | --- | --- | --- | --- | --- |')
    for row in data.get('projects', []):
        stages = '->'.join(row.get('stages') or [])
        print(f"| {row['case']} | `{row['base']}` | `{row['target']}` | {row['status']} | "
              f"{stages} | {row['artifacts']} | {row['evidence']} |")
    return 0


def cmd_make_request(args: argparse.Namespace) -> int:
    repo = (ROOT / args.repo).resolve()
    candidate = (ROOT / args.candidate).resolve()
    if not (repo / '.git').exists():
        print(f'not a Git repository: {repo}', file=sys.stderr)
        return 1
    if not candidate.is_file():
        print(f'candidate Dockerfile not found: {candidate}', file=sys.stderr)
        return 1
    for label, sha in (('base', args.base), ('target', args.target)):
        if not SHA40.fullmatch(sha or ''):
            print(f'{label} must be a full lowercase 40-hex commit SHA', file=sys.stderr)
            return 1
        probe = subprocess.run(['git', '-C', str(repo), 'cat-file', '-e', f'{sha}^{{commit}}'],
                               capture_output=True, text=True)
        if probe.returncode != 0:
            print(f'{label} {sha} does not resolve in {repo}', file=sys.stderr)
            return 1
    request = {
        'mode': args.mode,
        'repo': container_path(repo),
        'base': args.base,
        'target': args.target,
        'candidate': container_path(candidate),
        'expected_output': args.expected_output,
        'build_timeout': args.build_timeout,
    }
    if args.profile:
        request['profile'] = args.profile
    if args.subdir_base or args.subdir_target:
        request['subdir'] = {'base': args.subdir_base, 'target': args.subdir_target}
    if args.fixed_report:
        report = (ROOT / args.fixed_report).resolve()
        if not report.is_file():
            print(f'fixed report not found: {report}', file=sys.stderr)
            return 1
        request['fixed_report'] = container_path(report)
        if args.fixed_report_sha256:
            request['fixed_report_sha256'] = args.fixed_report_sha256
    out = (ROOT / args.out).resolve()
    if out.exists():
        print(f'output already exists: {out}', file=sys.stderr)
        return 1
    write_json(out, request)
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(request, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)

    p = sub.add_parser('prepare', help='extract the archive and write per-project requests')
    p.add_argument('--zip', required=True, help='e13-upstream-student.zip')
    p.add_argument('--dest', default=DEFAULT_DEST)
    p.set_defaults(func=cmd_prepare)

    p = sub.add_parser('run', help='run each project through run_e11e12.py')
    p.add_argument('--dest', default=DEFAULT_DEST)
    p.add_argument('--cases', nargs='+', default=list(CASES), choices=CASES)
    p.add_argument('--python', default='python3')
    p.add_argument('--sid', default='241250068')
    p.set_defaults(func=cmd_run)

    p = sub.add_parser('summary', help='print the recorded summary table')
    p.add_argument('--summary-file', default='e13/evidence/h-projects-241250068.json')
    p.set_defaults(func=cmd_summary)

    p = sub.add_parser('make-request', help='build a partner-project request JSON')
    p.add_argument('--repo', required=True, help='partner project inside the repository')
    p.add_argument('--base', required=True)
    p.add_argument('--target', required=True)
    p.add_argument('--candidate', required=True)
    p.add_argument('--mode', default='e12', choices=['e11-a', 'e11-b', 'e12'])
    p.add_argument('--expected-output', default='1')
    p.add_argument('--build-timeout', type=int, default=600)
    p.add_argument('--profile', default=None)
    p.add_argument('--subdir-base', default='')
    p.add_argument('--subdir-target', default='')
    p.add_argument('--fixed-report', default=None)
    p.add_argument('--fixed-report-sha256', default=None)
    p.add_argument('--out', required=True)
    p.set_defaults(func=cmd_make_request)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == '__main__':
    raise SystemExit(main())
