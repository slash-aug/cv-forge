import os

import pytest

from cvforge.config import load_config


@pytest.fixture(autouse=True)
def _no_inherited_git_env(monkeypatch):
    """A git hook can export GIT_DIR, which would point a test's git calls at the real repo."""
    for name in [n for n in os.environ if n.startswith("GIT_")]:
        monkeypatch.delenv(name)


@pytest.fixture(scope="session")
def cfg():
    c = load_config()
    if not (c.lualatex or c.xelatex):
        pytest.skip("no LaTeX engine found")
    return c


@pytest.fixture
def discover_master():
    return {"skills": [{"id": "sk-web", "name": "Web",
                        "keywords": ["React", "TypeScript", "Node.js", "Next.js", "PostgreSQL",
                                     "React Native"]}],
            "x-preferences": {"markets": ["IE", "BR"],
                              "workRights": {"IE": {"status": "needs-permit",
                                                    "degreeRecognised": "unknown",
                                                    "soc": ["2136", "2137"]},
                                             "BR": {"status": "citizen"}}}}
