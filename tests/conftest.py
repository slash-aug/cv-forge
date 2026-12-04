import os
from pathlib import Path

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


@pytest.fixture
def expected_fonts():
    """Only a Windows engine can open C:/Windows/Fonts; every other setup gets Lato."""
    def pick(engine: str) -> set[str]:
        if engine.lower().endswith(".exe") and Path("/mnt/c/Windows/Fonts/arial.ttf").exists():
            return {"ArialMT", "Arial-BoldMT", "Arial-ItalicMT", "Arial-BoldItalicMT"}
        return {"Lato-Regular", "Lato-Bold", "Lato-Italic", "Lato-BoldItalic"}
    return pick


@pytest.fixture
def pdf_fonts():
    """Font names a PDF uses, without the subset prefix."""
    def read(pdf) -> set[str]:
        from pypdf import PdfReader

        return {str(font.get_object()["/BaseFont"]).split("+")[-1]
                for page in PdfReader(pdf).pages
                for font in (page["/Resources"].get("/Font") or {}).values()}
    return read
