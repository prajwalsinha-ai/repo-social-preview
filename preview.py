"""Command line for repo-social-preview.

  python preview.py --repo prajwalsinha-ai/agent-eval-suite
  python preview.py --dir .
  python preview.py --title "my-tool" --tagline "Does one thing well"
  python preview.py --repo owner/name --variants

GitHub wants 1280x640. Upload the PNG under Settings, General,
Social preview. The tool cannot upload it for you; GitHub has no API
for that, which is exactly why people skip it.
"""

import argparse
import os
import sys

from render import THEMES, render
from repo_copy import from_github, from_local_dir


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate a GitHub social preview card from a repo")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--repo", help="owner/name on GitHub")
    source.add_argument("--dir", help="local checkout directory")
    parser.add_argument("--title", help="override the title")
    parser.add_argument("--tagline", help="override the tagline")
    parser.add_argument("--owner", help="override the owner line")
    parser.add_argument("--theme", choices=list(THEMES), default="dark")
    parser.add_argument("--variants", action="store_true",
                        help="render every theme, pick the best")
    parser.add_argument("--out", default="social-preview.png")
    args = parser.parse_args(argv)

    try:
        if args.repo:
            info = from_github(args.repo, os.environ.get("GITHUB_TOKEN"))
        elif args.dir:
            info = from_local_dir(args.dir)
        else:
            info = {"title": "", "tagline": "", "owner": "",
                    "language": "", "stars": None, "licence": ""}
    except Exception as e:
        print("error: could not read repository: %s" % e, file=sys.stderr)
        return 2

    if args.title:
        info["title"] = args.title
    if args.tagline:
        info["tagline"] = args.tagline
    if args.owner:
        info["owner"] = args.owner
    if not info["title"]:
        parser.error("no title found; pass --title, --repo or --dir")

    if args.variants:
        base, ext = os.path.splitext(args.out)
        for theme in THEMES:
            path = "%s-%s%s" % (base, theme, ext or ".png")
            render(info, theme, path)
            print(path)
    else:
        render(info, args.theme, args.out)
        print(args.out)
    print("Upload it under Settings > General > Social preview.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
