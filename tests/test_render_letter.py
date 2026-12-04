from datetime import date
from pathlib import Path

import pytest

from cvforge.profile.model import ProfileError, load_master
from cvforge.render.letter import ASSETS_DIR, format_letter_date, render_letter
from cvforge.tailor.audit import load_tailored

PERSONA = Path(__file__).resolve().parent.parent / "examples" / "persona"
M = load_master(PERSONA / "master.yaml")
T = load_tailored(PERSONA / "tailored.yaml")
TODAY = date(2026, 10, 21)


def test_letter_structure_and_escaping():
    out = render_letter(T, M, today=TODAY)
    assert r"\documentclass[]{cover}" in out
    assert "Dear Hiring Team," in out
    for p in T["letter"]["paragraphs"]:
        p = p if isinstance(p, str) else p["text"]
        assert p.replace("%", r"\%") in out
    assert r"40\% " in out


def test_letter_header_closing_and_date():
    out = render_letter(T, M, today=TODAY)
    assert "Ana Exemplo" in out
    assert r"\href{mailto:ana.exemplo@example.com}" in out
    assert "linkedin.com/in/ana-exemplo" in out
    assert "github.com" not in out
    assert r"\mbox{" in out
    assert "21 October 2026" in out
    assert r"\closing{Kind regards,}" in out
    assert r"\signature{Ana Exemplo}" in out


@pytest.mark.parametrize("lang", ["pt-BR", "pt-PT"])
def test_letter_date_portuguese(lang):
    out = render_letter({**T, "lang": lang}, M, today=TODAY)
    assert "21 de outubro de 2026" in out


def test_letter_default_date_is_today():
    assert format_letter_date(date.today(), "en") in render_letter(T, M)


def test_letter_has_no_danish():
    assert "venlig" not in render_letter(T, M, today=TODAY).lower()


def test_letter_special_chars_escaped():
    t = {**T, "letter": {**T["letter"], "paragraphs": ["Integração & testes #1 a_b"]}}
    assert r"Integração \& testes \#1 a\_b" in render_letter(t, M, today=TODAY)


def test_letter_href_target_keeps_tilde():
    master = {**M, "basics": {**M["basics"], "profiles": [
        {"network": "LinkedIn", "url": "https://linkedin.com/in/~ana"}]}}
    assert r"\href{https://linkedin.com/in/~ana}" in render_letter(T, master, today=TODAY)


def test_letter_header_keeps_only_phone_email_and_linkedin():
    master = {**M, "basics": {**M["basics"], "profiles": [
        {"network": "LinkedIn", "url": "https://linkedin.com/in/ana"},
        {"network": "Shop", "url": "https://shop.example.com", "line": 2}]}}
    out = render_letter(T, master, today=TODAY)
    assert "linkedin.com/in/ana" in out and "ana.exemplo@example.com" in out
    assert "shop.example.com" not in out


def test_letter_missing_raises():
    t = {k: v for k, v in T.items() if k != "letter"}
    with pytest.raises(ProfileError, match="tailored has no letter"):
        render_letter(t, M)


def test_assets_present():
    assert (ASSETS_DIR / "cover.cls").read_text().startswith("% Ported from ai-job-search (MIT)")
    assert (ASSETS_DIR / "OpenFonts" / "fonts" / "raleway" / "Raleway-Medium.otf").exists()
    assert (ASSETS_DIR / "OpenFonts" / "fonts" / "lato" / "Lato-Lig.ttf").exists()


def test_unknown_locale_raises():
    with pytest.raises(ProfileError, match="fr"):
        render_letter({**T, "lang": "fr"}, M, today=TODAY)


@pytest.mark.parametrize("font", ["lato", "raleway"])
def test_ofl_licence_shipped(font):
    text = (ASSETS_DIR / "OpenFonts" / "fonts" / font / "OFL.txt").read_text()
    assert "SIL OPEN FONT LICENSE Version 1.1" in text


def test_dict_paragraph_renders():
    paragraph = {"text": "Grew sales by 40%.", "refs": ["h-load-time"]}
    t = {**T, "letter": {**T["letter"], "paragraphs": [paragraph]}}
    out = render_letter(t, M, today=TODAY)
    assert r"Grew sales by 40\%." in out
    assert "refs" not in out


CV_FONTS = {"Lato-Reg.ttf", "Lato-Bol.ttf", "Lato-RegIta.ttf", "Lato-BolIta.ttf"}


def test_cover_class_uses_only_the_cv_fonts():
    import re

    assert "Raleway" not in (ASSETS_DIR / "cover.cls").read_text()
    used = set(re.findall(r"Lato-[A-Za-z]+", (ASSETS_DIR / "cvfonts.sty").read_text()))
    assert used and {f"{u}.ttf" for u in used} <= CV_FONTS, used


def test_cover_class_shares_the_cv_font_choice():
    cls = (ASSETS_DIR / "cover.cls").read_text()
    assert r"\RequirePackage{cvfonts}" in cls
    # Commands use the two families chosen at the top, never a file of their own.
    assert r"\fontspec[" not in cls


def test_letter_paragraphs_are_justified_without_hyphenation():
    cls = (ASSETS_DIR / "cover.cls").read_text()
    body = next(line for line in cls.splitlines() if line.startswith(r"\newcommand{\lettercontent}"))
    assert r"\justifying" in body and r"\raggedright" not in body
    assert r"\hyphenpenalty=10000" in cls
    assert r"\setlength{\JustifyingParindent}{0pt}" in cls  # no first-line indent, like the CV


@pytest.mark.latex
def test_compiled_letter_matches_cv_fonts_and_keeps_words_whole(cfg, expected_fonts, pdf_fonts):
    from pypdf import PdfReader

    from cvforge.build import compile_tex

    if not cfg.xelatex:
        pytest.skip("no xelatex engine")
    long = ("Integrated payment gateways, concurrency-safe wallets, webhooks and TypeORM transactions "
            "across PostgreSQL databases with comprehensive automated testing infrastructure. ") * 6
    t = {**T, "letter": {**T["letter"], "paragraphs": [long]}}
    pdf = compile_tex(render_letter(t, M, today=TODAY), engine=cfg.xelatex,
                      build_dir=cfg.build_dir / "test", jobname="letter_fonts", assets=ASSETS_DIR)
    names = pdf_fonts(pdf)
    assert names and names <= expected_fonts(cfg.xelatex), names
    text = PdfReader(pdf).pages[0].extract_text()
    assert not any(line.rstrip().endswith("-") for line in text.splitlines()), text


def test_letter_spacing_is_even_and_single_spaced_after_periods():
    cls = (ASSETS_DIR / "cover.cls").read_text()

    def command(name):
        return next(line for line in cls.splitlines() if line.startswith(rf"\newcommand{{\{name}}}"))

    # Blocks end with \par plus one fixed gap, never stacked empty lines.
    for name in ("companyname", "lettercontent", "closing"):
        body = command(name)
        assert r"\mbox{}\\" not in body, name
        assert r"\par\vspace{" in body, name
    assert r"\frenchspacing" in cls  # one space after a period, like the CV


def _ie_master(self_apply=True):
    import copy

    master = copy.deepcopy(M)
    master["x-preferences"]["relocation"] = True
    master["x-preferences"]["workRights"] = {
        "PT": {"status": "mobility"},
        "IE": {"status": "needs-permit", "degreeRecognised": "unknown", "soc": ["2136"],
               "selfApply": self_apply}}
    return master


IE_BLOCK = {"route": "csep-if-degree", "soc": "2136", "on_csol": True, "salary_eur_year": 55000.0,
            "permit_record": None, "lmnt": False, "sponsorship_silent": False}
SELF = " If it helps, I can apply for the permit myself."


def test_no_region_letter_context_identical_to_today():
    from cvforge.render.letter import letter_context

    assert letter_context(T, M, TODAY, None) == letter_context(T, M, TODAY)


def test_letter_permit_note_with_self_apply():
    from cvforge.render.irish import ireland_region
    from cvforge.render.letter import letter_context

    master = _ie_master()
    note = "Requires employment permit (Critical Skills occupation)."
    ctx = letter_context(T, master, TODAY, ireland_region(master, city="Cork", ireland=IE_BLOCK))
    assert ctx["letter"]["paragraphs"][-1] == note + SELF
    assert len(ctx["letter"]["paragraphs"]) == len(T["letter"]["paragraphs"]) + 1
    # a permit record and an explicit sponsorship statement drop the self-apply sentence
    recorded = {**IE_BLOCK, "permit_record": [2025, 3]}
    ctx = letter_context(T, master, TODAY, ireland_region(master, city=None, ireland=recorded))
    assert ctx["letter"]["paragraphs"][-1] == note
    # ...unless sponsorship is silent
    silent = {**recorded, "sponsorship_silent": True}
    ctx = letter_context(T, master, TODAY, ireland_region(master, city=None, ireland=silent))
    assert ctx["letter"]["paragraphs"][-1] == note + SELF
    # no selfApply: never the sentence
    master = _ie_master(self_apply=False)
    ctx = letter_context(T, master, TODAY, ireland_region(master, city=None, ireland=IE_BLOCK))
    assert ctx["letter"]["paragraphs"][-1] == note


def test_letter_ie_spelling_on_paragraphs():
    from cvforge.render.irish import ireland_region
    from cvforge.render.letter import letter_context

    master = _ie_master()
    t = {**T, "letter": {**T["letter"], "paragraphs": ["I organized the color center."]}}
    ctx = letter_context(t, master, TODAY, ireland_region(master, city=None, ireland=IE_BLOCK))
    assert ctx["letter"]["paragraphs"][0] == "I organised the colour centre."
    assert render_letter(t, M, today=TODAY).count("organized") == 1


def test_letter_class_is_a4():
    cls = (ASSETS_DIR / "cover.cls").read_text(encoding="utf-8")
    assert r"\LoadClass[a4paper]{article}" in cls
    assert r"\usepackage[a4paper, hmargin=2.3cm, vmargin=2.3cm]{geometry}" in cls
