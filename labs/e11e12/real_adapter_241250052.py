"""Single-source C/Make profile used by the E3-derived E11/E12 run."""

import re
import shutil
import subprocess
from pathlib import Path

from lab import run
from pipeline import save


def _declared(mainfile):
    text = mainfile.read_text(encoding="utf-8")
    variables = dict(re.findall(r"^(\w+)\s*=\s*(.*)$", text, re.M))
    rule = re.search(r"^main\.o:\s*(.+)$", text, re.M)
    sources = re.search(r"^SOURCES\s*=\s*(.+)$", text, re.M)
    if not sources or sources.group(1).strip() != "main.c" or not rule:
        raise ValueError("UNSUPPORTED_RULE: expected SOURCES=main.c and main.o rule")
    dependencies = rule.group(1)
    for _ in range(8):
        dependencies = re.sub(
            r"\$\((\w+)\)", lambda match: variables.get(match.group(1), match.group(0)),
            dependencies,
        )
    if any(token in dependencies for token in ("$", "%", "|")):
        raise ValueError("UNSUPPORTED_DECLARATION")
    return sorted(set(dependencies.split()))


def scan_real(project, old=None):
    project = Path(project)
    declared = _declared(project / "Makefile")
    output = run(["gcc", "-MM", "-MT", "main.o", "main.c"], project)
    actual = sorted(set(output.replace("\\\n", " ").split(":", 1)[1].split()))
    findings = []
    for kind, dependencies in (
        ("MISSING", set(actual) - set(declared)),
        ("REDUNDANT", set(declared) - set(actual)),
    ):
        findings.extend(
            {"type": kind, "target": "main.o", "dependency": dependency}
            for dependency in sorted(dependencies)
        )
    previous = {
        (item["type"], item["target"], item["dependency"])
        for item in old.get("findings", [])
    } if old else set()
    current = {(item["type"], item["target"], item["dependency"]) for item in findings}
    return {
        "schema_version": "e8e10-1",
        "profile": "E3_SINGLE_SOURCE_052",
        "commit": run(["git", "rev-parse", "HEAD"], project).strip(),
        "actual": {"main.o": actual},
        "declared": {"main.o": declared},
        "findings": findings,
        "added": [list(item) for item in sorted(current - previous)],
        "resolved": [list(item) for item in sorted(previous - current)],
        "refreshed": ["main.o"],
        "reused": [],
    }


def validate_real(project, patchfile, evidence, expected_output="12"):
    project, patchfile, evidence = Path(project), Path(patchfile), Path(evidence)
    expected = int(expected_output)
    evidence.mkdir(parents=True, exist_ok=False)
    before = (project / "Makefile").read_bytes()
    sandbox = evidence / "sandbox"
    shutil.copytree(
        project, sandbox,
        ignore=shutil.ignore_patterns(".git", "*.o", "app"),
    )
    run(["git", "init", "-b", "main"], sandbox)
    run(["git", "config", "user.name", "241250052"], sandbox)
    run(["git", "config", "user.email", "241250052@stu.local"], sandbox)
    run(["git", "add", "."], sandbox)
    run(["git", "commit", "-m", "E11 real-profile validation"], sandbox)
    checks = {}
    error = None
    try:
        run(["git", "apply", "--check", str(patchfile.resolve())], sandbox)
        checks["patch_applies"] = True
        run(["git", "apply", str(patchfile.resolve())], sandbox)
        build = run(["make", "clean"], sandbox) + run(["make", "app"], sandbox)
        (evidence / "build.log").write_text(build, encoding="utf-8")
        checks["build"] = True
        checks["test"] = run(["./app"], sandbox).strip() == str(expected)
        config = sandbox / "config.h"
        changed, count = re.subn(
            r"(?m)^(#define BASE )([0-9]+)$",
            lambda match: match.group(1) + str(int(match.group(2)) + 1),
            config.read_text(encoding="utf-8"),
        )
        if count != 1:
            raise ValueError("UNSUPPORTED_CONFIG: expected one numeric BASE")
        config.write_text(changed, encoding="utf-8")
        (evidence / "incremental.log").write_text(
            run(["make", "app"], sandbox), encoding="utf-8"
        )
        checks["header_change"] = run(["./app"], sandbox).strip() == str(expected + 1)
        recheck = scan_real(sandbox)
        save(evidence / "recheck.json", recheck)
        checks["no_missing"] = not any(
            item["type"] == "MISSING" for item in recheck["findings"]
        )
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        error = str(exc)
    accepted = bool(checks) and all(checks.values()) and error is None
    if accepted:
        (project / "Makefile").write_bytes((sandbox / "Makefile").read_bytes())
    unchanged = (project / "Makefile").read_bytes() == before
    verdict = {
        "accepted": accepted,
        "checks": checks,
        "error": error,
        "source_unchanged": unchanged,
        "rollback": not accepted and unchanged,
    }
    save(evidence / "validation.json", verdict)
    return verdict
