"""Read a repository and pull out the copy for its preview card.

The card needs three things: a title, one honest sentence about what
the project does, and a footer of facts. All three already exist in
most repos. The title is the first heading, the sentence is the first
real paragraph, the facts come from the GitHub API or the local tree.
No model writes marketing copy here; if the README cannot explain the
project in one sentence, the card should not pretend otherwise.
"""

import json
import os
import re
import urllib.request


def clean_markdown(text):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)      # images
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # links
    text = re.sub(r"[*_`>#]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def copy_from_readme(readme):
    """Return (title, tagline) from README markdown."""
    title = ""
    tagline = ""
    in_code = False
    for line in readme.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not stripped:
            continue
        if stripped.startswith("# ") and not title:
            title = clean_markdown(stripped[2:])
            continue
        if stripped.startswith(("#", "|", "-", "*", ">", "<", "!")):
            continue
        if not tagline:
            tagline = clean_markdown(stripped)
            if len(tagline) > 140:
                # First sentence is usually the honest one.
                first = re.split(r"(?<=[.!?])\s+", tagline)[0]
                tagline = first if len(first) >= 30 else tagline[:137] + "..."
            break
    return title, tagline


def from_local_dir(path):
    """Copy and facts from a local checkout."""
    title, tagline = "", ""
    for name in ("README.md", "readme.md", "README.rst"):
        readme_path = os.path.join(path, name)
        if os.path.exists(readme_path):
            with open(readme_path, encoding="utf-8",
                      errors="ignore") as f:
                title, tagline = copy_from_readme(f.read())
            break
    if not title:
        title = os.path.basename(os.path.abspath(path))
    language = _main_language(path)
    return {"title": title, "tagline": tagline, "owner": "",
            "language": language, "stars": None, "licence": ""}


def _main_language(path):
    counts = {}
    exts = {".py": "Python", ".js": "JavaScript", ".ts": "TypeScript",
            ".rs": "Rust", ".go": "Go", ".java": "Java",
            ".md": "Markdown", ".sh": "Shell", ".html": "HTML",
            ".css": "CSS", ".rb": "Ruby", ".c": "C", ".cpp": "C++"}
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs
                   if d not in (".git", "__pycache__", "node_modules")]
        for name in files:
            lang = exts.get(os.path.splitext(name)[1])
            if lang:
                counts[lang] = counts.get(lang, 0) + 1
    if not counts:
        return ""
    return max(counts, key=counts.get)


def from_github(owner_repo, token=None):
    """Copy and facts from the GitHub API. Token optional, raises the
    rate limit and is required for private repos."""
    req = urllib.request.Request(
        "https://api.github.com/repos/" + owner_repo)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "repo-social-preview")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as resp:
        repo = json.load(resp)
    tagline = repo.get("description") or ""
    return {
        "title": repo["name"],
        "tagline": tagline,
        "owner": repo["owner"]["login"],
        "language": repo.get("language") or "",
        "stars": repo.get("stargazers_count"),
        "licence": (repo.get("license") or {}).get("spdx_id") or "",
    }
