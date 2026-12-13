# repo-social-preview

When you share a GitHub repository on X, LinkedIn or Slack, the link unfurls into a card. If you never set a social preview image, that card is a grey default with your avatar, and most people scroll past it. Setting one takes a 1280x640 image and a trip to Settings, which is exactly the kind of small job that never gets done.

This tool does the image part in one command. It reads the repository, takes the title and the first honest sentence from the README, and renders a clean card with the project name large, the sentence under it, and a footer with the language, star count and licence. No image model is involved. That is deliberate: image models are where misspelled project names on preview cards come from, and a card with the wrong name is worse than the grey default.

![Example card](examples/agent-eval-suite.png)

## Usage

From a GitHub repository:

```bash
pip install pillow
python preview.py --repo prajwalsinha-ai/agent-eval-suite
```

From a local checkout, which reads the README and works out the main language from the file tree:

```bash
python preview.py --dir .
```

By hand, when you want exact wording:

```bash
python preview.py --title my-tool --owner yourname \
  --tagline "Does one thing, properly."
```

Then upload the PNG under Settings, General, Social preview in the repository. GitHub has no API for that step, so nobody can automate it for you. Anyone who claims otherwise is selling something.

## Themes

Four themes: dark, light, midnight and paper. Dark is the default because it matches GitHub and holds up in dark-mode feeds. Render all four and pick:

```bash
python preview.py --repo owner/name --variants
```

## How the copy is chosen

The title is the repository name or the first README heading. The tagline is the repository description, or the first real paragraph of the README with badges, code blocks and markdown stripped out. Long paragraphs get cut to the first sentence, because that is usually the honest one.

If the result reads badly, the problem is almost never the card. It means the README does not explain the project in one sentence yet. Fix that and the card fixes itself. You can override with --title and --tagline when you need to, but treat needing to as a signal.

## Use it as an agent skill

The same workflow ships as a skill for Claude Code:

```bash
/plugin marketplace add prajwalsinha-ai/repo-social-preview
/plugin install repo-social-preview@repo-social-preview
```

Then ask your agent for a social preview and it will run the generator, show you the variants, and remind you about the upload step. The skill explicitly tells the agent not to prompt an image model for the card.

## Files

- preview.py: the command line
- repo_copy.py: reads a local checkout or the GitHub API and extracts title, tagline and facts
- render.py: draws the 1280x640 PNG with Pillow, themes and text fitting
- skills/repo-social-preview: the agent skill

## Limits

Typography only. There is no illustration, logo placement or screenshot support, because a readable name and one true sentence beat decoration at thumbnail size. Fonts come from your system; DejaVu and Liberation are found automatically on Linux, Arial on Windows and macOS. The GitHub API path is rate-limited without a token; set GITHUB_TOKEN if you generate cards for many repositories, and private repositories need one.

## Tests

```bash
python -m pytest test_preview.py -v
```

Six tests: copy extraction, badge and code skipping, language detection, all four themes rendering at exactly 1280x640, long titles fitting, and variant generation.
