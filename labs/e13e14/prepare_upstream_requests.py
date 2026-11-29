"""Pin the three supplied E13 projects to their packaged Git commits."""

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASES = ('H1-jsmn', 'H2-inih', 'H3-tiny-aes')


def main():
    root = ROOT / 'data/e13-upstream-student'
    manifest = []
    for name in CASES:
        folder = root / name
        repo = folder / 'repo'
        candidate = folder / 'candidate.Dockerfile'
        commits = subprocess.check_output(
            ['git', '-C', str(repo), 'rev-list', '--max-count=2', 'HEAD'], text=True
        ).splitlines()
        if len(commits) != 2 or not candidate.is_file():
            raise ValueError(f'Incomplete packaged E13 project: {name}')
        target, base = commits
        request_path = folder / 'request-e12.json'
        if request_path.exists():
            raise ValueError(f'Preserve existing request: {request_path}')
        request = {
            'mode': 'e12', 'repo': f'/course/data/e13-upstream-student/{name}/repo',
            'base': base, 'target': target,
            'candidate': f'/course/data/e13-upstream-student/{name}/candidate.Dockerfile',
            'expected_output': '1', 'build_timeout': 600,
        }
        request_path.write_text(json.dumps(request, indent=2) + '\n', encoding='utf-8')
        manifest.append({
            'case': name, 'base_commit': base, 'target_commit': target,
            'candidate_sha256': hashlib.sha256(candidate.read_bytes()).hexdigest(),
            'source_file': f'data/e13-upstream-student/{name}/repo/UPSTREAM.md',
        })
    (root / 'requests-manifest.json').write_text(
        json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
