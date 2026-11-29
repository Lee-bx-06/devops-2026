"""Create B2's own C2 change from the team's published E3 C1 source.

This is a separate, reproducible project history for cross-team testing. The
E3 source and the E11 sample are left untouched.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'labs/e11e12'), str(ROOT / 'labs/e8e10')]
from b2_real import scan_real


def git(project, *args):
    return subprocess.check_output(['git', '-C', str(project), *args], text=True).strip()


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    source = ROOT / 'data/b2-real-project'
    destination = ROOT / 'data/b2-e13-project'
    if destination.exists():
        raise SystemExit('B2 E13 project already exists; preserve the previous evidence')
    if not (source / 'repo/.git').exists():
        raise SystemExit('First run: python3 run_e11e12.py prepare-real')
    destination.mkdir(parents=True)
    project = destination / 'repo'
    subprocess.run(['git', 'clone', '--no-hardlinks', str(source / 'repo'), str(project)], check=True)
    git(project, 'config', 'user.name', '241250053')
    git(project, 'config', 'user.email', 'fixture@localhost')
    base = git(project, 'rev-parse', 'HEAD')
    main_c = project / 'main.c'
    original = main_c.read_text(encoding='utf-8')
    needle = 'BASE + FEATURE + MODE'
    if original.count(needle) != 1:
        raise ValueError('Unexpected team E3 C1 source; refusing to rewrite it')
    main_c.write_text('#include "b2_delta.h"\n' + original.replace(
        needle, 'BASE + FEATURE + B2_DELTA + MODE'), encoding='utf-8')
    (project / 'b2_delta.h').write_text('#define B2_DELTA 1\n', encoding='utf-8')
    broken = project / 'Dockerfile.broken'
    old_dockerfile = broken.read_text(encoding='utf-8')
    if old_dockerfile.count('feature.h Makefile') != 1:
        raise ValueError('Unexpected Dockerfile.broken COPY instruction')
    broken.write_text(old_dockerfile.replace('feature.h Makefile',
                                            'feature.h b2_delta.h Makefile'), encoding='utf-8')
    git(project, 'add', 'main.c', 'b2_delta.h', 'Dockerfile.broken')
    git(project, 'commit', '-m', 'B2 C2: add local delta header without Make dependency')
    target = git(project, 'rev-parse', 'HEAD')
    source_candidate = (source / 'candidate.Dockerfile').read_text(encoding='utf-8')
    if source_candidate.count('feature.h Makefile') != 1:
        raise ValueError('Unexpected candidate COPY instruction')
    (destination / 'candidate.Dockerfile').write_text(source_candidate.replace(
        'feature.h Makefile', 'feature.h b2_delta.h Makefile'), encoding='utf-8')
    report = scan_real(project)
    save(destination / 'fixed-md.json', {
        'schema_version': 'e11e12-1', 'kind': 'fixed-md', 'status': 'SUCCEEDED',
        'commit': target, 'data': report,
    })
    for mode in ('e11-a', 'e11-b', 'e12'):
        save(destination / (mode + '.json'), {
            'mode': mode, 'profile': 'E3_SINGLE_SOURCE',
            'repo': '/course/data/b2-e13-project/repo',
            'base': base, 'target': target,
            'candidate': '/course/data/b2-e13-project/candidate.Dockerfile',
            'fixed_report': '/course/data/b2-e13-project/fixed-md.json',
            'expected_output': '13', 'build_timeout': 600,
        })
    save(destination / 'dataset.json', {
        'source_repo': 'https://github.com/Lee-bx-06/devops-2026',
        'source_commit': 'de31c63b96d969d5c71da1d172b0786d9b8a351a',
        'source_path': 'e3/fixtures/commits/C1',
        'base_commit': base, 'target_commit': target,
        'b2_change': 'Added b2_delta.h and a new local include/value in main.c; deliberately left Make dependency absent',
        'expected_output': '13',
    })
    print('B2_E13_PROJECT', base, target)


if __name__ == '__main__':
    main()
