"""Student regression cases for the E3-derived single-source profile."""

import shutil
import tempfile
import unittest
from pathlib import Path

from lab import patch, run
from pipeline import ROOT
from real_adapter_241250052 import scan_real, validate_real


class StudentRealProfile(unittest.TestCase):
    def test_missing_feature_header_is_repaired_and_accepted(self):
        source = ROOT / "e3/fixtures/commits/C1"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            project = root / "project"
            shutil.copytree(source, project)
            run(["git", "init", "-b", "main"], project)
            run(["git", "config", "user.name", "241250052"], project)
            run(["git", "config", "user.email", "241250052@stu.local"], project)
            run(["git", "add", "."], project)
            run(["git", "commit", "-m", "E3 C1 source snapshot"], project)
            report = scan_real(project)
            self.assertIn(
                {"type": "MISSING", "target": "main.o", "dependency": "feature.h"},
                report["findings"],
            )
            diff, edits = patch(project, report)
            self.assertTrue(
                any(edit["dependency"] == "feature.h" for edit in edits)
            )
            patchfile = root / "candidate.patch"
            patchfile.write_text(diff, encoding="utf-8")
            verdict = validate_real(project, patchfile, root / "validation", "12")
            self.assertTrue(verdict["accepted"], verdict)
            self.assertTrue(verdict["checks"]["header_change"])
            self.assertFalse(
                any(item["type"] == "MISSING" for item in scan_real(project)["findings"])
            )


if __name__ == "__main__":
    unittest.main()
