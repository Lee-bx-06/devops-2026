"""Pin a verified A handoff envelope to a B request by byte hash."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--template', required=True, type=Path)
    parser.add_argument('--handoff', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('Output exists; preserve the earlier request')
    report = args.handoff.resolve()
    if not report.is_relative_to((ROOT / 'data').resolve()):
        parser.error('Handoff must be inside data/')
    request = json.loads(args.template.read_text(encoding='utf-8'))
    envelope = json.loads(report.read_text(encoding='utf-8'))
    if request.get('mode') != 'e11-b' or request.get('target') != envelope.get('commit'):
        parser.error('B request and A report target commit differ')
    request['fixed_report'] = '/course/' + report.relative_to(ROOT).as_posix()
    request['fixed_report_sha256'] = hashlib.sha256(report.read_bytes()).hexdigest()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(request, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('B_REQUEST_READY', request['fixed_report_sha256'])


if __name__ == '__main__':
    main()
