"""The display page (1920×1080) that gets screenshotted into termine.png."""

from datetime import datetime
from html import escape
from string import Template

from termine.clean import clean, short_description
from termine.icons import SNOWFLAKE, christmas_season, icon_for, svg
from termine.parse import Event

WEEKDAYS = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]

# The left inset keeps desktop icons off the text; the bottom inset keeps the
# Windows taskbar off the footer.
PAGE = Template("""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>Tischfußball – Termine</title>
<style>
$fonts_css
:root {
  --blue: #005b9d;
  --white: #fff;
  --grey: #a9b3ba;
  --display: "Compacta", "Arial Narrow", "Liberation Sans Narrow", sans-serif;
  --text: "GillSans", "Gill Sans MT", "Gill Sans", Arial, sans-serif;
}
html, body {
  margin: 0;
  width: 1920px;
  height: 1080px;
  overflow: hidden;
  background: #000;
  color: var(--white);
  font-family: var(--text);
}
.frame {
  position: absolute;
  left: 160px;
  right: 120px;
  top: 56px;
  bottom: 104px;
  display: flex;
  flex-direction: column;
}
header {
  display: flex;
  align-items: center;
  gap: 40px;
  height: 136px;
  flex: none;
}
header img { height: 136px; width: auto; }
/* Snowflakes next to the heading in the Christmas season. */
.snow {
  position: relative;
  width: 340px;
  height: 136px;
  flex: none;
}
.snow svg { position: absolute; }
h1 {
  margin: 0;
  font-family: var(--display);
  font-weight: 400;
  font-size: 156px;
  line-height: 1;
  text-transform: uppercase;
}
/* No frame around the list: the dates line up with the crest's left edge. */
ol {
  flex: 1;
  min-height: 0;
  list-style: none;
  margin: 40px 0 0;
  padding: 0;
  display: grid;
  grid-template-rows: repeat($slots, 1fr);
}
li {
  display: grid;
  grid-template-columns: 250px 190px 1fr;
  align-items: center;
  min-width: 0;
  border-bottom: 4px solid var(--blue);
}
li:last-child { border-bottom: none; }
/* Holiday events get a double-height row with a colourful icon on both sides
   of the text, which is centred between them. */
li.has-icon {
  grid-row: span 2;
  grid-template-columns: 250px 190px 112px 1fr 112px;
}
li.has-icon .text { text-align: center; }
.icon {
  width: 76px;
  height: 76px;
}
.icon.left { justify-self: start; }
.icon.right { justify-self: end; }
.when, .time {
  font-family: var(--display);
  font-size: 80px;
  line-height: 1;
  padding-top: .06em;
  white-space: nowrap;
}
.time { color: var(--grey); }
.text { min-width: 0; }
.title {
  display: block;
  font-weight: 700;
  font-size: 42px;
  line-height: 1.12;
  letter-spacing: .025em;
  text-transform: uppercase;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.desc {
  display: block;
  margin-top: 2px;
  font-weight: 300;
  font-size: 33px;
  line-height: 1.12;
  letter-spacing: .1em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
li.empty {
  grid-template-columns: 1fr;
  font-weight: 300;
  font-size: 44px;
  letter-spacing: .04em;
  color: var(--grey);
}
footer {
  position: absolute;
  left: 160px;
  right: 120px;
  bottom: 56px;
  display: flex;
  justify-content: space-between;
  font-weight: 300;
  font-size: 26px;
  letter-spacing: .05em;
  color: var(--grey);
}
</style>
</head>
<body>
<div class="frame">
  <header>$crest<h1>Termine</h1>$snow</header>
  <ol>
$rows
  </ol>
</div>
<footer><span>Stand: $stand</span><span>arminia.de/tischfussball</span></footer>
</body>
</html>
""")


def _row(event: Event) -> str:
    start = event.start
    when = f"{WEEKDAYS[start.weekday()]} {start:%d.%m.}"
    time = f"{start:%H:%M}" if event.has_time else ""
    title = clean(event.title)
    description = short_description(clean(event.description), title, start.date())
    desc = f'<span class="desc">{escape(description)}</span>' if description else ""
    shapes = icon_for(event)
    css_class = ' class="has-icon"' if shapes else ""
    left = svg(shapes, "icon left") if shapes else ""
    right = svg(shapes, "icon right") if shapes else ""
    return (
        f'    <li{css_class}><span class="when">{when}</span>'
        f'<span class="time">{time}</span>'
        f'{left}<span class="text"><span class="title">{escape(title)}</span>{desc}</span>{right}</li>'
    )


# (left, top, size) in px inside the .snow box.
SNOWFLAKES = [(24, 6, 70), (122, 66, 46), (186, 14, 56), (276, 72, 34)]


def _snow(now: datetime) -> str:
    if not christmas_season(now):
        return ""
    flakes = "".join(
        svg(SNOWFLAKE, "flake", f"left: {x}px; top: {y}px; width: {size}px; height: {size}px")
        for x, y, size in SNOWFLAKES)
    return f'<div class="snow">{flakes}</div>'


SLOTS = 8  # the list has room for this many normal rows


def fit(events: list[Event]) -> list[Event]:
    """The first events that fit into the list: holiday rows take two slots."""
    shown, used = [], 0
    for event in events:
        used += 2 if icon_for(event) else 1
        if used > SLOTS:
            break
        shown.append(event)
    return shown


def render_html(events: list[Event], now: datetime, fonts_css: str = "",
                crest_src: str | None = None) -> str:
    rows = "\n".join(_row(e) for e in fit(events)) or \
        '    <li class="empty">Zurzeit keine Termine</li>'
    crest = f'<img src="{escape(crest_src)}" alt="">' if crest_src else ""
    stand = f"{WEEKDAYS[now.weekday()]} {now:%d.%m.%Y, %H:%M}"
    return PAGE.substitute(fonts_css=fonts_css, crest=crest, rows=rows, stand=stand,
                           snow=_snow(now), slots=SLOTS)
