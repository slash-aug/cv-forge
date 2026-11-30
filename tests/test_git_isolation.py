"""Git hooks can export GIT_DIR; tests that run git must not inherit it."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_guard_tests_leave_the_hooked_repo_alone(tmp_path):
    # Filtered here too, so the decoy setup stays safe if the conftest fixture breaks.
    clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    decoy = tmp_path / "decoy"
    subprocess.run(["git", "init", "-q", str(decoy)], env=clean, check=True)
    git_dir = decoy / ".git"
    config = (git_dir / "config").read_text()

    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         f"--basetemp={tmp_path / 'inner'}", "tests/test_guard.py"],
        cwd=ROOT, env={**clean, "GIT_DIR": str(git_dir)}, capture_output=True, text=True,
        check=False,
    )

    refs = subprocess.run(["git", "--git-dir", str(git_dir), "for-each-ref"],
                          env=clean, capture_output=True, text=True, check=True).stdout
    assert refs == "", "the guard tests committed to the repo in GIT_DIR"
    assert (git_dir / "config").read_text() == config
    assert not (git_dir / "index").exists()
    assert run.returncode == 0, run.stdout
