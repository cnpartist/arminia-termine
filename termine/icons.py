"""Colourful flat icons for holiday events, and snowflakes for the Christmas season.

An event gets an icon when a keyword is in its title (checked first) or its
description. All icons are inline SVGs drawn on a 64×64 grid, so the image
needs no extra downloads.
"""

import math
import re
from datetime import datetime

from termine.parse import Event

GREEN, GREEN_LIGHT, GREEN_DARK = "#3cb35c", "#4fc76e", "#2a8f47"
RED, GOLD, ORANGE, BROWN = "#e63946", "#f6c343", "#f28c28", "#8d5a3b"
PINK, PURPLE, SKY, WHITE = "#f49ac1", "#8e5cc7", "#6ec1f0", "#ffffff"
SNOW = "#cfe9ff"


def _star(cx: float, cy: float, outer: float, inner: float, color: str) -> str:
    points = []
    for i in range(10):
        r = outer if i % 2 == 0 else inner
        a = math.radians(-90 + 36 * i)
        points.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(points)}" fill="{color}"/>'


def _rays(cx: float, cy: float, r1: float, r2: float, color: str, n: int,
          width: float, turn: float = 0) -> str:
    lines = []
    for i in range(n):
        a = math.radians(turn + 360 / n * i)
        x1, y1 = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
        x2, y2 = cx + r2 * math.cos(a), cy + r2 * math.sin(a)
        lines.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
    return (f'<path d="{"".join(lines)}" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" fill="none"/>')


def _snowflake_shapes() -> str:
    arms = []
    for i in range(6):
        a = math.radians(-90 + 60 * i)
        arms.append(f"M32 32L{32 + 26 * math.cos(a):.1f} {32 + 26 * math.sin(a):.1f}")
        bx, by = 32 + 15 * math.cos(a), 32 + 15 * math.sin(a)
        for side in (-1, 1):
            b = a + side * math.radians(45)
            arms.append(f"M{bx:.1f} {by:.1f}L{bx + 9 * math.cos(b):.1f} {by + 9 * math.sin(b):.1f}")
    return (f'<path d="{"".join(arms)}" stroke="{SNOW}" stroke-width="4.5" '
            f'stroke-linecap="round" fill="none"/>')


CHRISTMAS_TREE = "".join([
    f'<rect x="27" y="50" width="10" height="10" rx="1.5" fill="{BROWN}"/>',
    f'<polygon points="32,26 7,52 57,52" fill="{GREEN_DARK}"/>',
    f'<polygon points="32,16 13,39 51,39" fill="{GREEN}"/>',
    f'<polygon points="32,8 19,27 45,27" fill="{GREEN_LIGHT}"/>',
    f'<circle cx="21" cy="47" r="3" fill="{RED}"/>',
    f'<circle cx="41" cy="46" r="3" fill="{GOLD}"/>',
    f'<circle cx="31" cy="40" r="3" fill="{RED}"/>',
    f'<circle cx="25" cy="33" r="2.6" fill="{GOLD}"/>',
    f'<circle cx="39" cy="31" r="2.6" fill="{RED}"/>',
    f'<circle cx="31" cy="21" r="2.3" fill="{GOLD}"/>',
    _star(32, 8, 8, 3.4, GOLD),
])

SANTA_HAT = "".join([
    f'<path d="M11 46C13 28 26 10 44 10C51 10 55 15 55 24L50 26C48 20 45 18 42 19'
    f'C36 22 44 36 53 46Z" fill="{RED}"/>',
    f'<rect x="7" y="42" width="50" height="13" rx="6.5" fill="{WHITE}"/>',
    f'<circle cx="53" cy="27" r="7" fill="{WHITE}"/>',
])

FIREWORKS = "".join([
    _rays(24, 25, 6, 17, GOLD, 10, 3.6),
    f'<circle cx="24" cy="25" r="3" fill="{GOLD}"/>',
    _rays(45, 42, 5, 14, RED, 8, 3.4, 22.5),
    f'<circle cx="45" cy="42" r="2.6" fill="{RED}"/>',
    _rays(47, 14, 3, 8, SKY, 8, 2.8),
    f'<circle cx="16" cy="50" r="2.2" fill="{PINK}"/>',
    f'<circle cx="28" cy="55" r="1.8" fill="{SKY}"/>',
    f'<circle cx="57" cy="27" r="1.8" fill="{GOLD}"/>',
])

_EGG = "M32 5C45 5 54 27 54 39C54 52 44 60 32 60C20 60 10 52 10 39C10 27 19 5 32 5Z"
EASTER_EGG = "".join([
    f'<defs><clipPath id="icon-egg"><path d="{_EGG}"/></clipPath></defs>',
    f'<path d="{_EGG}" fill="{SKY}"/>',
    '<g clip-path="url(#icon-egg)">',
    f'<rect x="0" y="22" width="64" height="7" fill="{GOLD}"/>',
    f'<path d="M0 41L6 35L12 41L18 35L24 41L30 35L36 41L42 35L48 41L54 35L60 41L66 35'
    f'V47L60 53L54 47L48 53L42 47L36 53L30 47L24 53L18 47L12 53L6 47L0 53Z" fill="{PINK}"/>',
    '</g>',
    f'<circle cx="24" cy="16" r="2" fill="{WHITE}"/>',
    f'<circle cx="32" cy="13" r="2" fill="{WHITE}"/>',
    f'<circle cx="40" cy="16" r="2" fill="{WHITE}"/>',
])

CARNIVAL_MASK = "".join([
    f'<path d="M14 26C10 16 12 8 17 3C19 11 21 18 22 25Z" fill="{GOLD}"/>',
    f'<path d="M19 25C18 14 23 7 30 4C28 12 27 19 27 25Z" fill="{RED}"/>',
    f'<path d="M5 28C14 22 24 23 32 30C40 23 50 22 59 28C60 42 52 49 43 47'
    f'C37 46 34 42 32 39C30 42 27 46 21 47C12 49 4 42 5 28Z" fill="{PURPLE}"/>',
    '<ellipse cx="20" cy="35" rx="7" ry="4.5" fill="#000"/>',
    '<ellipse cx="44" cy="35" rx="7" ry="4.5" fill="#000"/>',
    f'<circle cx="32" cy="31" r="2.4" fill="{GOLD}"/>',
    f'<circle cx="9" cy="35" r="1.8" fill="{GOLD}"/>',
    f'<circle cx="55" cy="35" r="1.8" fill="{GOLD}"/>',
])

PUMPKIN = "".join([
    f'<path d="M31 18C31 12 33 7 38 4L41 7C37 9 35 13 35 18Z" fill="{GREEN_DARK}"/>',
    '<ellipse cx="20" cy="38" rx="14" ry="20" fill="#d9731a"/>',
    '<ellipse cx="44" cy="38" rx="14" ry="20" fill="#d9731a"/>',
    f'<ellipse cx="32" cy="38" rx="14" ry="21" fill="{ORANGE}"/>',
    '<polygon points="18,34 26,34 22,27" fill="#000"/>',
    '<polygon points="38,34 46,34 42,27" fill="#000"/>',
    '<path d="M16 42L48 42C46 50 40 54 32 54C24 54 18 50 16 42Z" fill="#000"/>',
    f'<path d="M22 42H27V46H22ZM30 42H35V46H30ZM38 42H43V46H38Z" fill="{ORANGE}"/>',
])

SUN = "".join([
    _rays(32, 32, 21, 29, ORANGE, 8, 5, 0),
    _rays(32, 32, 21, 27, GOLD, 8, 5, 22.5),
    f'<circle cx="32" cy="32" r="16" fill="{GOLD}"/>',
])

CAKE = "".join([
    '<rect x="5" y="54" width="54" height="5" rx="2.5" fill="#cfd8dc"/>',
    f'<rect x="11" y="32" width="42" height="22" rx="3" fill="{PINK}"/>',
    f'<path d="M11 35C11 33 12 32 14 32H50C52 32 53 33 53 35V39C51 42 49 42 48 39'
    f'C46 44 43 44 42 39C40 42 37 42 36 39C34 45 31 45 30 39C28 42 25 42 24 39'
    f'C22 44 19 44 18 39C16 42 13 42 11 39Z" fill="{WHITE}"/>',
    f'<rect x="20" y="18" width="4" height="14" rx="1" fill="{SKY}"/>',
    f'<rect x="30" y="18" width="4" height="14" rx="1" fill="{GOLD}"/>',
    f'<rect x="40" y="18" width="4" height="14" rx="1" fill="{GREEN}"/>',
    f'<path d="M22 8C25 12 25 16 22 16C19 16 19 12 22 8Z" fill="{ORANGE}"/>',
    f'<path d="M32 8C35 12 35 16 32 16C29 16 29 12 32 8Z" fill="{ORANGE}"/>',
    f'<path d="M42 8C45 12 45 16 42 16C39 16 39 12 42 8Z" fill="{ORANGE}"/>',
])

SNOWFLAKE = _snowflake_shapes()

# First match wins, so the more specific occasions come first.
THEMES = [
    (re.compile(r"weihnacht|x-?mas|christmas", re.IGNORECASE), CHRISTMAS_TREE),
    (re.compile(r"nikolaus", re.IGNORECASE), SANTA_HAT),
    (re.compile(r"silvester|neujahr", re.IGNORECASE), FIREWORKS),
    (re.compile(r"\boster|easter", re.IGNORECASE), EASTER_EGG),
    (re.compile(r"karneval|fasching|fastnacht", re.IGNORECASE), CARNIVAL_MASK),
    (re.compile(r"halloween", re.IGNORECASE), PUMPKIN),
    (re.compile(r"sommerfest|grill", re.IGNORECASE), SUN),
    (re.compile(r"jubil[äa]um|jubilaeum|geburtstag", re.IGNORECASE), CAKE),
]


def svg(shapes: str, css_class: str, style: str = "") -> str:
    style_attr = f' style="{style}"' if style else ""
    return f'<svg class="{css_class}"{style_attr} viewBox="0 0 64 64" aria-hidden="true">{shapes}</svg>'


def icon_for(event: Event) -> str:
    """The icon's SVG shapes for this event, or "" when it's no holiday event."""
    for text in (event.title, event.description):
        for pattern, shapes in THEMES:
            if pattern.search(text):
                return shapes
    return ""


def christmas_season(now: datetime) -> bool:
    return now.month == 12 and now.day <= 26
