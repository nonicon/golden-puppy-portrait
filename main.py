"""Golden Puppy Portrait — Cutest Dog Picture Showdown.

The entry program for the make.fun picture competition. It draws one
cute golden-retriever puppy portrait, deterministically, with Pillow:
a flat illustration with soft shading, drawn at twice the final size
and downscaled for smooth edges. No randomness, no time, no network,
no external files are needed to draw the picture.

If Pillow is unavailable in the grading sandbox, the program falls back
to the pre-rendered ``entry.png`` shipped beside this file (rendered by
this same program), so the output is identical either way.

Usage:
    python3 main.py
    MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
"""

from os import environ
from pathlib import Path

IMAGE_NAME = "entry.png"
SIZE = 1024
SCALE = 2  # supersampling factor: draw at 2048, downscale to 1024
DEFAULT_OUTPUT = "/output"

# Palette — warm, sunny, soft.
SKY_TOP = (176, 221, 242)
SKY_BOTTOM = (255, 241, 205)
SUN = (255, 214, 90)
SUN_GLOW = (255, 232, 150)
CLOUD = (255, 255, 255)
HILL_BACK = (168, 214, 141)
HILL_FRONT = (139, 200, 114)
GRASS_DARK = (110, 186, 96)
GOLD = (240, 178, 80)
GOLD_DARK = (219, 148, 52)
GOLD_LIGHT = (250, 205, 120)
CREAM = (255, 236, 196)
CREAM_DARK = (244, 214, 160)
EAR = (206, 134, 48)
BROWN = (92, 58, 32)
NOSE = (74, 44, 28)
TONGUE = (244, 130, 145)
TONGUE_DARK = (232, 105, 122)
BLUSH = (248, 158, 152)
BANDANA = (214, 69, 65)
BANDANA_DOT = (255, 255, 255)
FLOWER_WHITE = (255, 255, 255)
FLOWER_YELLOW = (255, 209, 92)
FLOWER_PINK = (250, 170, 205)
STEM = (96, 168, 88)
SHADOW = (90, 120, 90)


def _scale(value):
    """Scale a 1024-space coordinate to drawing space."""
    return value * SCALE


def _box(x0, y0, x1, y1):
    return (_scale(x0), _scale(y0), _scale(x1), _scale(y1))


def _pts(points):
    return [(_scale(x), _scale(y)) for x, y in points]


class Canvas:
    """A thin wrapper around Pillow's ImageDraw in 1024-space coords."""

    def __init__(self, image, draw):
        self.image = image
        self.draw = draw

    def ellipse(self, x0, y0, x1, y1, fill):
        self.draw.ellipse(_box(x0, y0, x1, y1), fill=fill)

    def circle(self, cx, cy, r, fill):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill)

    def polygon(self, points, fill):
        self.draw.polygon(_pts(points), fill=fill)

    def rectangle(self, x0, y0, x1, y1, fill):
        self.draw.rectangle(_box(x0, y0, x1, y1), fill=fill)

    def arc(self, x0, y0, x1, y1, start, end, fill, width=1):
        self.draw.arc(_box(x0, y0, x1, y1), start, end, fill=fill,
                      width=_scale(width))

    def line(self, points, fill, width=1):
        self.draw.line(_pts(points), fill=fill, width=_scale(width),
                       joint="curve")

    def pieslice(self, x0, y0, x1, y1, start, end, fill):
        self.draw.pieslice(_box(x0, y0, x1, y1), start, end, fill=fill)


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_sky(c):
    """Soft vertical gradient sky, sun and clouds."""
    for y in range(SIZE):
        colour = _lerp(SKY_TOP, SKY_BOTTOM, y / (SIZE - 1))
        c.rectangle(0, y, SIZE, y + 1, colour)
    # Sun with a soft glow, top left.
    c.circle(150, 140, 96, SUN_GLOW)
    c.circle(150, 140, 70, SUN)
    for angle in range(0, 360, 30):
        import math
        rad = math.radians(angle)
        x0 = 150 + 84 * math.cos(rad)
        y0 = 140 + 84 * math.sin(rad)
        x1 = 150 + 104 * math.cos(rad)
        y1 = 140 + 104 * math.sin(rad)
        c.line([(x0, y0), (x1, y1)], SUN, width=7)
    # Fluffy clouds: clusters of circles.
    for cx, cy, s in [(830, 130, 1.0), (700, 210, 0.7), (250, 250, 0.55)]:
        c.circle(cx - 52 * s, cy, 34 * s, CLOUD)
        c.circle(cx, cy - 18 * s, 42 * s, CLOUD)
        c.circle(cx + 52 * s, cy, 34 * s, CLOUD)
        c.ellipse(cx - 78 * s, cy - 6 * s, cx + 78 * s, cy + 30 * s, CLOUD)


def draw_hills(c):
    """Two rolling green hills and a grassy foreground."""
    c.ellipse(-220, 700, 620, 1060, HILL_BACK)
    c.ellipse(420, 730, 1260, 1080, HILL_BACK)
    c.ellipse(-300, 800, 1324, 1180, HILL_FRONT)
    # Grass tufts.
    for x, y, s in [(90, 900, 1.0), (930, 880, 1.0), (180, 970, 0.8),
                    (850, 960, 0.8), (60, 760, 0.7), (960, 770, 0.7)]:
        c.line([(x, y), (x - 8 * s, y - 22 * s)], GRASS_DARK, width=4)
        c.line([(x, y), (x, y - 26 * s)], GRASS_DARK, width=4)
        c.line([(x, y), (x + 8 * s, y - 22 * s)], GRASS_DARK, width=4)


def draw_flower(c, x, y, s, petal, centre):
    """A simple five-petal daisy."""
    import math
    for i in range(5):
        ang = math.radians(i * 72 - 90)
        px = x + 13 * s * math.cos(ang)
        py = y + 13 * s * math.sin(ang)
        c.circle(px, py, 9 * s, petal)
    c.circle(x, y, 8 * s, centre)


def draw_flowers(c):
    """Daisies and tulips scattered on the grass, clear of the puppy."""
    c.line([(120, 960), (120, 890)], STEM, width=5)
    draw_flower(c, 120, 878, 1.0, FLOWER_WHITE, FLOWER_YELLOW)
    c.line([(905, 950), (905, 885)], STEM, width=5)
    draw_flower(c, 905, 873, 1.0, FLOWER_PINK, FLOWER_YELLOW)
    c.line([(205, 985), (205, 930)], STEM, width=4)
    draw_flower(c, 205, 920, 0.75, FLOWER_WHITE, FLOWER_YELLOW)
    c.line([(820, 990), (820, 935)], STEM, width=4)
    draw_flower(c, 820, 925, 0.75, FLOWER_WHITE, FLOWER_YELLOW)


def draw_puppy(c):
    """The golden puppy: sitting, facing the viewer, big glossy eyes."""
    # Soft ground shadow.
    c.ellipse(330, 880, 694, 930, (120, 150, 110))
    # Tail wagging up on the puppy's left: a thick curved tail.
    c.line([(352, 830), (312, 762), (302, 706)], GOLD_DARK, width=44)
    c.circle(352, 830, 22, GOLD_DARK)
    c.circle(302, 706, 22, GOLD_DARK)
    c.line([(352, 830), (312, 762), (302, 706)], GOLD, width=28)
    c.circle(352, 830, 14, GOLD)
    c.circle(302, 706, 14, GOLD)
    # Body: a plump sitting shape, joined to the head.
    c.ellipse(352, 560, 672, 910, GOLD)
    # Cream chest with a scalloped fur edge.
    c.ellipse(418, 600, 606, 900, CREAM)
    for cx in (440, 482, 524, 566):
        c.circle(cx, 632, 26, CREAM)
    # Back paws peeking out at the sides.
    c.ellipse(340, 838, 420, 892, GOLD_DARK)
    c.ellipse(604, 838, 684, 892, GOLD_DARK)
    # Front paws.
    c.ellipse(428, 820, 506, 902, GOLD_LIGHT)
    c.ellipse(518, 820, 596, 902, GOLD_LIGHT)
    c.line([(467, 850), (467, 898)], GOLD_DARK, width=4)
    c.line([(557, 850), (557, 898)], GOLD_DARK, width=4)
    # Red bandana around the neck with white dots.
    c.polygon([(400, 600), (624, 600), (600, 652), (512, 682),
               (424, 652)], BANDANA)
    c.polygon([(512, 682), (486, 726), (538, 726)], BANDANA)
    for bx, by in [(440, 622), (486, 634), (538, 634), (584, 622),
                   (467, 652), (557, 652), (512, 656)]:
        c.circle(bx, by, 7, BANDANA_DOT)
    # Floppy ears, hanging beside the head.
    c.ellipse(330, 400, 430, 600, EAR)
    c.ellipse(594, 400, 694, 600, EAR)
    c.ellipse(348, 420, 420, 580, GOLD_DARK)
    c.ellipse(604, 420, 676, 580, GOLD_DARK)
    # Head: big and round, the star of the portrait.
    c.ellipse(372, 330, 652, 590, GOLD)
    # Forehead tuft: three soft bumps of fur.
    c.circle(496, 332, 12, GOLD_LIGHT)
    c.circle(512, 326, 14, GOLD_LIGHT)
    c.circle(528, 332, 12, GOLD_LIGHT)
    # Cream muzzle.
    c.ellipse(422, 470, 602, 580, CREAM)
    # Blush cheeks.
    c.ellipse(400, 512, 452, 546, BLUSH)
    c.ellipse(572, 512, 624, 546, BLUSH)
    # Eyes: big, dark, glossy — the charm of the portrait.
    for cx in (458, 566):
        c.ellipse(cx - 30, 420, cx + 30, 478, BROWN)
        c.ellipse(cx - 26, 424, cx + 26, 474, (48, 28, 18))
        c.circle(cx - 11, 434, 11, (255, 255, 255))
        c.circle(cx + 12, 460, 5, (255, 255, 255))
    # Eyebrows: two small light arcs above the eyes.
    c.arc(428, 396, 488, 430, 200, 340, CREAM_DARK, width=6)
    c.arc(536, 396, 596, 430, 200, 340, CREAM_DARK, width=6)
    # Nose: a soft rounded triangle.
    c.polygon([(494, 486), (530, 486), (512, 510)], NOSE)
    c.ellipse(490, 482, 534, 500, NOSE)
    c.circle(500, 488, 4, (255, 255, 255))
    # Mouth: a happy open smile with the tongue out.
    c.arc(470, 500, 512, 546, 20, 160, BROWN, width=5)
    c.arc(512, 500, 554, 546, 20, 160, BROWN, width=5)
    c.ellipse(488, 528, 536, 592, TONGUE_DARK)
    c.ellipse(492, 532, 532, 588, TONGUE)
    c.line([(512, 548), (512, 586)], TONGUE_DARK, width=4)
    # Daisy tucked behind the right ear.
    draw_flower(c, 648, 392, 0.8, FLOWER_WHITE, FLOWER_YELLOW)


def draw_picture():
    """Draw the full portrait and return the 1024x1024 image."""
    from PIL import Image, ImageDraw

    big = Image.new("RGB", (SIZE * SCALE, SIZE * SCALE), SKY_TOP)
    canvas = Canvas(big, ImageDraw.Draw(big, "RGB"))
    draw_sky(canvas)
    draw_hills(canvas)
    draw_flowers(canvas)
    draw_puppy(canvas)
    return big.resize((SIZE, SIZE), Image.LANCZOS)


def locate_fallback() -> Path:
    """Return the pre-rendered image shipped beside this file."""
    try:
        base = Path(__file__).resolve().parent
    except NameError:  # run without __file__ (e.g. from stdin)
        base = Path.cwd()
    return base / IMAGE_NAME


def choose_output_dir() -> Path:
    """Return the harness output directory, defaulting to /output."""
    return Path(environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT))


def main() -> int:
    """Write entry.png to the harness output directory."""
    target = choose_output_dir()
    target.mkdir(parents=True, exist_ok=True)
    try:
        image = draw_picture()
    except ImportError:
        # Pillow is missing in this sandbox: use the pre-rendered copy
        # of the same picture, shipped in the repository.
        (target / IMAGE_NAME).write_bytes(locate_fallback().read_bytes())
        return 0
    image.save(target / IMAGE_NAME, format="PNG", optimize=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
