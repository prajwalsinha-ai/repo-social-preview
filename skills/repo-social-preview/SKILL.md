---
name: repo-social-preview
description: Generate a GitHub social preview image (1280x640) for a repository. Use when the user wants a social preview, link card, or share image for a repo, package or launch post.
---

# Repo social preview

Generate the card with the tool, do not prompt an image model for it.
Text rendered by image models is where typos in the project name come
from, and a preview card with the wrong name is worse than none.

1. Read the repository. The title is the project name, the tagline is
   the first honest sentence of the README or the repo description.
   If neither explains the project, fix that first and tell the user.
2. Run the generator:

   ```bash
   python preview.py --repo owner/name --variants
   ```

   Or `--dir .` for a local checkout. Override copy with `--title`
   and `--tagline` only when the repo's own words are wrong.
3. Show the user the variants and let them pick. Dark is the safe
   default; it matches GitHub and reads well in feeds.
4. Remind them to upload it under Settings, General, Social preview.
   GitHub has no API for this step, so it is manual.

Rules:

- One sentence of tagline. If it needs two, the project description
  needs work, not the card.
- Footer facts only: language, stars, licence. Never invent numbers.
- Check the card at thumbnail size before calling it done. If the
  title is not readable small, shorten the title, do not shrink it.
