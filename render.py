"""Render the card. 1280x640, the size GitHub asks for.

Layout is deliberately plain: a small owner line, the project name
large enough to read as a thumbnail, one sentence under it, and a
footer of facts. Social previews are seen small, in a feed, for about
a second. Anything cleverer than this stops being readable.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 640
MARGIN = 80

THEMES = {
    "dark": {"bg": (13, 17, 23), "title": (255, 255, 255),
             "body": (201, 209, 217), "muted": (139, 148, 158),
             "accent": (88, 166, 255)},
    "light": {"bg": (255, 255, 255), "title": (31, 35, 40),
              "body": (66, 74, 83), "muted": (110, 119, 129),
              "accent": (9, 105, 218)},
    "midnight": {"bg": (10, 14, 39), "title": (255, 255, 255),
                 "body": (199, 210, 254), "muted": (148, 163, 196),
                 "accent": (129, 140, 248)},
    "paper": {"bg": (250, 246, 238), "title": (41, 37, 36),
              "body": (87, 83, 78), "muted": (140, 132, 120),
              "accent": (194, 65, 12)},
}

LANGUAGE_COLOURS = {
    "Python": (53, 114, 165), "JavaScript": (241, 224, 90),
    "TypeScript": (49, 120, 198), "Rust": (222, 165, 132),
    "Go": (0, 173, 216), "Java": (176, 114, 25),
    "HTML": (227, 76, 38), "CSS": (86, 61, 124),
    "Shell": (137, 224, 81), "Markdown": (8, 63, 161),
    "Ruby": (112, 21, 22), "C": (85, 85, 85), "C++": (243, 75, 125),
}

_FONT_DIRS = ["/usr/share/fonts/truetype/dejavu",
              "/usr/share/fonts/truetype/liberation",
              "/System/Library/Fonts", "C:\\Windows\\Fonts"]


def _font(bold, size):
    names = (["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
              "Arial Bold.ttf"] if bold else
             ["DejaVuSans.ttf", "LiberationSans-Regular.ttf",
              "Arial.ttf"])
    for directory in _FONT_DIRS:
        for name in names:
            path = os.path.join(directory, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _fit(draw, text, bold, start_size, max_width, max_lines):
    """Largest font size at which text wraps inside the box."""
    size = start_size
    while size > 24:
        font = _font(bold, size)
        lines = _wrap(draw, text, font, max_width)
        if len(lines) <= max_lines:
            return font, lines
        size -= 6
    font = _font(bold, size)
    return font, _wrap(draw, text, font, max_width)[:max_lines]


def _wrap(draw, text, font, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def render(info, theme="dark", out="social-preview.png"):
    """info: title, tagline, owner, language, stars, licence."""
    colours = THEMES[theme]
    img = Image.new("RGB", (WIDTH, HEIGHT), colours["bg"])
    draw = ImageDraw.Draw(img)
    max_width = WIDTH - 2 * MARGIN

    # Accent bar down the left edge.
    draw.rectangle([0, 0, 14, HEIGHT], fill=colours["accent"])

    y = 84
    if info.get("owner"):
        draw.text((MARGIN, y), info["owner"].upper(),
                  font=_font(True, 30), fill=colours["accent"])
        y += 58

    title_font, title_lines = _fit(draw, info["title"], True, 92,
                                   max_width, 2)
    for line in title_lines:
        draw.text((MARGIN, y), line, font=title_font,
                  fill=colours["title"])
        y += int(title_font.size * 1.12)

    if info.get("tagline"):
        y += 26
        body_font, body_lines = _fit(draw, info["tagline"], False, 40,
                                     max_width - 60, 3)
        for line in body_lines:
            draw.text((MARGIN, y), line, font=body_font,
                      fill=colours["body"])
            y += int(body_font.size * 1.3)

    # Footer: language, stars, licence. Facts only, nothing invented.
    footer = []
    if info.get("language"):
        footer.append(info["language"])
    if info.get("stars") is not None:
        footer.append("%s stars" % info["stars"])
    if info.get("licence"):
        footer.append(info["licence"])
    if footer:
        fy = HEIGHT - 84
        draw.line([MARGIN, fy - 26, WIDTH - MARGIN, fy - 26],
                  fill=colours["muted"], width=1)
        x = MARGIN
        if info.get("language"):
            dot = LANGUAGE_COLOURS.get(info["language"],
                                       colours["accent"])
            draw.ellipse([x, fy + 8, x + 20, fy + 28], fill=dot)
            x += 34
        draw.text((x, fy), "   ·   ".join(footer),
                  font=_font(False, 30), fill=colours["muted"])

    img.save(out, "PNG")
    return out
