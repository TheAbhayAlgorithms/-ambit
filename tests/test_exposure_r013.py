"""Unit tests for R013 (whole-environment dump detection)."""

from __future__ import annotations

from pathlib import Path

from ambit.core import walk_project
from ambit.exposure.env_dump import check_r013_env_dumps


def test_r013_detects_env_dumps_across_languages(tmp_path: Path) -> None:
    """Verify R013 flags env dumps in Python, JS, Go, Ruby, PHP, and Shell."""
    project = tmp_path / "dump_app"
    project.mkdir()
    (project / "a.py").write_text("import os\nprint(os.environ)\n", encoding="utf-8")
    (project / "b.js").write_text("console.log(process.env);\n", encoding="utf-8")
    (project / "c.go").write_text("package main\nfunc f(){ _ = os.Environ() }\n", encoding="utf-8")
    (project / "d.rb").write_text("puts ENV.to_h\n", encoding="utf-8")
    (project / "e.php").write_text("<?php var_dump($_ENV);\n", encoding="utf-8")
    (project / "f.sh").write_text("#!/bin/sh\nprintenv\n", encoding="utf-8")

    walk = walk_project(project)
    findings = check_r013_env_dumps(walk.files)
    flagged_files = {f.file_path for f in findings}
    assert flagged_files == {"a.py", "b.js", "c.go", "d.rb", "e.php", "f.sh"}
