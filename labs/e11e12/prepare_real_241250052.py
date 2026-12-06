"""Build a real-data E11/E12 fixture from the team's published E3 snapshots."""

import shutil
from pathlib import Path

from lab import commit, run
from pipeline import ROOT, save
from real_adapter_241250052 import scan_real


def main():
    root = ROOT / "data/e3-real-241250052"
    if root.exists():
        raise SystemExit("data/e3-real-241250052 already exists; preserve prior evidence")
    source = ROOT / "e3/fixtures/commits"
    for revision in ("C0", "C1"):
        if not (source / revision / "Makefile").is_file():
            raise SystemExit(f"Missing team E3 source snapshot {revision}")
    project = root / "repo"
    project.mkdir(parents=True)
    for path in (source / "C0").iterdir():
        if path.is_file():
            shutil.copy2(path, project / path.name)
    broken = (
        "FROM python:3.13-slim\n"
        "WORKDIR /work\n"
        "COPY main.c config.h feature.h Makefile ./\n"
        "RUN make app\n"
        "CMD [\"./app\"]\n"
    )
    (project / "Dockerfile.broken").write_text(broken, encoding="utf-8")
    (project / ".gitignore").write_text("*.o\napp\n", encoding="utf-8")
    run(["git", "init", "-b", "main"], project)
    run(["git", "config", "user.name", "241250052"], project)
    run(["git", "config", "user.email", "241250052@stu.local"], project)
    base = commit(project, "Import published E3 C0 source snapshot")
    for path in (source / "C1").iterdir():
        if path.is_file() and path.name != "Dockerfile.broken":
            shutil.copy2(path, project / path.name)
    target = commit(project, "Import published E3 C1 feature-header change")
    candidate = broken.replace(
        "FROM python:3.13-slim",
        "FROM python:3.13-slim@sha256:70729b46c69b4f1e97c4822c1af3df53a1476cf5ddc6c087c0c10bc3a5678c2f",
    ).replace(
        "RUN make app",
        'RUN sed -i "s|deb.debian.org|mirrors.tuna.tsinghua.edu.cn|g" '
        "/etc/apt/sources.list.d/debian.sources && "
        "apt-get -o Acquire::ForceIPv4=true -o Acquire::Retries=3 update && "
        "apt-get -o Acquire::ForceIPv4=true -o Acquire::Retries=3 install -y "
        "--no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*\n"
        "RUN make app",
    )
    (root / "candidate.Dockerfile").write_text(candidate, encoding="utf-8")
    fixed = scan_real(project)
    save(
        root / "fixed-md.json",
        {
            "schema_version": "e11e12-1",
            "kind": "fixed-md",
            "status": "SUCCEEDED",
            "commit": target,
            "data": fixed,
        },
    )
    for mode in ("e11-b", "e12"):
        save(
            root / f"{mode}.json",
            {
                "mode": mode,
                "profile": "E3_SINGLE_SOURCE_052",
                "repo": str(project),
                "base": base,
                "target": target,
                "candidate": str(root / "candidate.Dockerfile"),
                "fixed_report": str(root / "fixed-md.json"),
                "expected_output": "12",
                "probe": {"file": "config.h", "text": "#define BASE 11\n", "expected": "13"},
                "build_timeout": 600,
            },
        )
    save(
        root / "dataset.json",
        {
            "source_repo": "https://github.com/Lee-bx-06/devops-2026",
            "source_commit": "de31c63b96d969d5c71da1d172b0786d9b8a351a",
            "source_paths": [
                "e3/fixtures/commits/C0",
                "e3/fixtures/commits/C1",
            ],
            "adaptation": "Published C/Make snapshots reconstructed as local Git commits; source lines unchanged",
            "base_commit": base,
            "target_commit": target,
            "candidate_source": "Recorded dependency-install pattern replayed for the single-source project",
            "expected_output": "12",
        },
    )
    print(root)


if __name__ == "__main__":
    main()
