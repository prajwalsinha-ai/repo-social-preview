"""Tests for repo-social-preview. Offline, no GitHub calls."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

from preview import main
from render import THEMES, render
from repo_copy import copy_from_readme, from_local_dir

REPO = os.path.dirname(os.path.abspath(__file__))

README = """# agent-eval-suite

Evaluation harness for AI agents. Golden datasets, rule and LLM
judges, trajectory scoring, and a CI gate.

## Usage
"""


def test_copy_from_readme():
    title, tagline = copy_from_readme(README)
    assert title == "agent-eval-suite"
    assert tagline.startswith("Evaluation harness for AI agents")


def test_copy_skips_badges_and_code():
    readme = "# tool\n\n![badge](x.svg)\n\n```\ncode\n```\n\nReal sentence here.\n"
    title, tagline = copy_from_readme(readme)
    assert title == "tool"
    assert tagline == "Real sentence here."


def test_from_local_dir():
    info = from_local_dir(REPO)
    assert info["language"] == "Python"


def test_render_size_and_themes(tmp_path):
    info = {"title": "agent-eval-suite",
            "tagline": "Evaluation harness for AI agents: golden "
                       "datasets, LLM judges, trajectory scoring, "
                       "and a CI gate that blocks regressions.",
            "owner": "prajwalsinha-ai", "language": "Python",
            "stars": 11, "licence": "MIT"}
    for theme in THEMES:
        out = str(tmp_path / (theme + ".png"))
        render(info, theme, out)
        with Image.open(out) as img:
            assert img.size == (1280, 640)


def test_render_long_title_fits(tmp_path):
    info = {"title": "a-very-long-repository-name-that-keeps-going",
            "tagline": "x " * 60, "owner": "", "language": "",
            "stars": None, "licence": ""}
    out = str(tmp_path / "long.png")
    render(info, "dark", out)
    assert os.path.getsize(out) > 0


def test_cli_variants(tmp_path, capsys):
    out = str(tmp_path / "card.png")
    assert main(["--title", "my-tool", "--tagline", "Does one thing",
                 "--variants", "--out", out]) == 0
    for theme in THEMES:
        assert os.path.exists(str(tmp_path / ("card-%s.png" % theme)))
