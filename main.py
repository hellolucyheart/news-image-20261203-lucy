"""News Image — 3 December 2026.

Draws a one-page newspaper front, "The World in One Day", summing up
Thursday 3 December 2026's world news, and writes it to
/output/entry.png (1024x1024, under 1 MiB, deterministic).

The program runs with no network in a plain Python 3.13 container:
Pillow is not installed there, so the entry vendors Pillow as a single
.whl file (binary, never unpacked in the repo) and extracts it to a
temporary directory at runtime before importing it. The DejaVu fonts
are vendored the same way. All drawing is standard library + Pillow.
"""

import os
import sys
import tempfile
import zipfile

WHEEL = "pillow-13.0.0-cp313-cp313-manylinux_2_27_x86_64.whl"


def _load_pillow():
    """Make PIL importable: vendored wheel first, system Pillow as fallback."""
    try:
        import PIL  # noqa: F401
        return
    except ImportError:
        pass
    here = os.path.dirname(os.path.abspath(__file__))
    wheel = os.path.join(here, "vendor", WHEEL)
    if os.path.exists(wheel):
        tmp = tempfile.mkdtemp(prefix="pillow-wheel-")
        with zipfile.ZipFile(wheel) as zf:
            zf.extractall(tmp)
        sys.path.insert(0, tmp)
    import PIL  # noqa: F401  (raises here if neither wheel nor system has it)


_load_pillow()

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (26, 26, 26)
RED = (176, 42, 30)
NAVY = (31, 51, 80)
GOLD = (185, 138, 31)
GREY = (90, 90, 90)
PANEL = (255, 253, 246)
RULE = (26, 26, 26)

DATE_LINE = "THURSDAY  \u00b7  3 DECEMBER 2026"
LEAD_HEAD = "BUFFETT DIES AT 96"
LEAD_DECK = (
    "Berkshire Hathaway chairman Warren Buffett, the legendary investor, "
    "dies aged 96. Tributes pour in from world leaders and markets."
)

PANELS = [
    ("ASIA", "Kim in Beijing",
     "North Korea's Kim Jong Un makes his first state visit to China "
     "in 15 years; Xi pledges closer economic and diplomatic ties."),
    ("INDIA", "Delimitation Bill passes",
     "Lok Sabha votes 363\u2013166 for 850 seats and a 33% women's quota "
     "in a landmark parliamentary shake-up."),
    ("AFRICA", "Boat tragedy off Mauritania",
     "Hundreds feared dead after a migrant boat capsizes; at least 50 "
     "confirmed dead and dozens missing."),
    ("MARKETS", "Brent tops $96",
     "Oil climbs as Hormuz shipping fears grow; the yen breaks 160 to "
     "the dollar and Tokyo warns of bold action."),
    ("TECH", "Nvidia chief on the Hill",
     "Jensen Huang faces Congress over how the firm's coveted AI chips "
     "ended up in the hands of Chinese firms."),
    ("EUROPE", "Germany's \u20ac6.7bn space shield",
     "Berlin plans a space-defence package for its armed forces, "
     "to go before parliament in the coming weeks."),
]

TICKER = (
    "ALSO TODAY:  Israel demolishes six settler outposts in a rare West Bank "
    "crackdown  \u00b7  UN finds reasonable grounds Israel may have committed war "
    "crimes in Lebanon  \u00b7  Epstein files bill heads to Trump's desk  \u00b7  "
    "Trump seeks a $1.5tn defence budget  \u00b7  Oxford names 'slopaganda' Word "
    "of the Year  \u00b7  Michael Caine dies at 93  \u00b7  India\u2013NZ Test drawn  "
    "\u00b7  Gukesh draws Game 7, Sindarov leads chess by two  \u00b7  Los Angeles "
    "warned of life-threatening flash floods"
)

FOOTER = "Sources: Reuters, BBC, AP, The Hindu, NDTV  \u2014  3 December 2026"


def _font(name, size):
    here = os.path.dirname(os.path.abspath(__file__))
    for path in (
        os.path.join(here, "fonts", name),
        f"/usr/share/fonts/truetype/dejavu/{name}",
    ):
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default(size)


def wrap(draw, text, font, max_w):
    """Greedy word wrap measured with the real font; never overflows."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, text, font, fill, cx=W // 2):
    draw.text((cx, y), text, font=font, fill=fill, anchor="ma")


def draw_icon(draw, kind, x, y, s, color):
    """Small geometric motif per panel, drawn from primitives."""
    if kind == "asia":
        draw.ellipse([x, y, x + s, y + s], outline=color, width=4)
        draw.arc([x + 4, y + s // 3, x + s - 4, y + s], 200, 340, fill=color, width=3)
        draw.line([x + 4, y + s // 2, x + s - 4, y + s // 2], fill=color, width=3)
    elif kind == "india":
        draw.rectangle([x, y + s // 2, x + s, y + s // 2 + 5], fill=color)
        for i in range(4):
            cx = x + 6 + i * (s - 12) // 3
            draw.rectangle([cx, y + 8, cx + 5, y + s // 2], fill=color)
        draw.polygon([(x, y + 8), (x + s, y + 8), (x + s // 2, y)], fill=color)
    elif kind == "africa":
        draw.polygon([(x, y + s // 2), (x + s, y + s // 2),
                      (x + s - 8, y + s - 6), (x + 8, y + s - 6)], fill=color)
        draw.line([x + s // 2, y + 4, x + s // 2, y + s // 2], fill=color, width=3)
        draw.polygon([(x + s // 2, y + 6), (x + s // 2 + 16, y + s // 3),
                      (x + s // 2, y + s // 3)], fill=color)
    elif kind == "markets":
        draw.rectangle([x + 4, y + 6, x + s - 4, y + s - 6], outline=color, width=4)
        draw.line([x + 8, y + s - 10, x + s // 2, y + s // 2, x + s - 8, y + 12],
                  fill=color, width=4)
    elif kind == "tech":
        draw.rectangle([x + 6, y + 6, x + s - 6, y + s - 6], outline=color, width=4)
        for i in range(3):
            draw.line([x + 10 + i * 12, y, x + 10 + i * 12, y + 6],
                      fill=color, width=3)
            draw.line([x + 10 + i * 12, y + s - 6, x + 10 + i * 12, y + s],
                      fill=color, width=3)
        draw.rectangle([x + s // 2 - 6, y + s // 2 - 6,
                        x + s // 2 + 6, y + s // 2 + 6], fill=color)
    elif kind == "europe":
        # Shield outline with a four-point star: defence in space.
        cx, cy = x + s // 2, y + s // 2
        draw.polygon([(x + 4, y + 6), (x + s - 4, y + 6), (x + s - 4, y + s // 2),
                      (cx, y + s - 2), (x + 4, y + s // 2)],
                     outline=color, width=4)
        draw.polygon([(cx, cy - 11), (cx + 4, cy - 4), (cx + 11, cy),
                      (cx + 4, cy + 4), (cx, cy + 11), (cx - 4, cy + 4),
                      (cx - 11, cy), (cx - 4, cy - 4)], fill=color)


ICONS = ["asia", "india", "africa", "markets", "tech", "europe"]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    serif_b = lambda s: _font("DejaVuSerif-Bold.ttf", s)
    sans = lambda s: _font("DejaVuSans.ttf", s)
    sans_b = lambda s: _font("DejaVuSans-Bold.ttf", s)

    # Outer frame.
    d.rectangle([14, 14, W - 15, H - 15], outline=RULE, width=3)
    d.rectangle([22, 22, W - 23, H - 23], outline=RULE, width=1)

    # Masthead.
    draw_centered(d, 34, "THE WORLD IN ONE DAY", serif_b(58), INK)
    d.line([60, 108, W - 60, 108], fill=RULE, width=2)

    # Date ribbon.
    d.rectangle([60, 120, W - 60, 156], fill=RED)
    draw_centered(d, 128, DATE_LINE, sans_b(24), (255, 255, 255))

    # Lead story.
    ly, lh = 172, 252
    d.rectangle([36, ly, W - 36, ly + lh], fill=PANEL, outline=RULE, width=2)
    d.line([36, ly + 46, W - 36, ly + 46], fill=RULE, width=1)
    draw_centered(d, ly + 10, "LEAD  \u00b7  OBITUARY", sans_b(17), RED)
    d.text((60, ly + 62), LEAD_HEAD, font=serif_b(46), fill=INK)
    deck = wrap(d, LEAD_DECK, sans(21), 560)
    y = ly + 128
    for line in deck[:4]:
        d.text((60, y), line, font=sans(21), fill=INK)
        y += 28
    # Lead art: portrait silhouette in a gold frame.
    ax, ay, aw, ah = W - 268, ly + 62, 208, 176
    d.rectangle([ax, ay, ax + aw, ay + ah], fill=NAVY, outline=GOLD, width=4)
    d.ellipse([ax + aw // 2 - 34, ay + 26, ax + aw // 2 + 34, ay + 94], fill=GOLD)
    d.pieslice([ax + aw // 2 - 62, ay + 96, ax + aw // 2 + 62, ay + 210],
               180, 360, fill=GOLD)

    # Grid of six panels, 3 x 2.
    gx, gy = 36, 440
    pw, ph, gap = 308, 200, 14
    for i, (tag, head, body) in enumerate(PANELS):
        px = gx + (i % 3) * (pw + gap)
        py = gy + (i // 3) * (ph + gap)
        d.rectangle([px, py, px + pw, py + ph], fill=PANEL, outline=RULE, width=2)
        draw_icon(d, ICONS[i], px + 14, py + 12, 34, NAVY)
        d.text((px + 58, py + 12), tag, font=sans_b(16), fill=RED)
        d.line([px + 14, py + 54, px + pw - 14, py + 54], fill=(200, 192, 170), width=1)
        hl = wrap(d, head, sans_b(21), pw - 28)
        y = py + 64
        for line in hl[:2]:
            d.text((px + 14, y), line, font=sans_b(21), fill=INK)
            y += 25
        bl = wrap(d, body, sans(16), pw - 28)
        y += 2
        for line in bl[:4]:
            d.text((px + 14, y), line, font=sans(16), fill=(60, 60, 60))
            y += 20

    # Ticker.
    ty = 868
    d.rectangle([36, ty, W - 36, ty + 96], fill=INK)
    tl = wrap(d, TICKER, sans(16), W - 36 - 2 * 24)
    y = ty + 10
    for line in tl[:4]:
        d.text((60, y), line, font=sans(16), fill=(245, 241, 227))
        y += 21

    # Footer.
    draw_centered(d, 976, FOOTER, sans(13), GREY)
    return img


def main() -> int:
    img = build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
