import re
import unittest
from datetime import datetime

from termine.page import fit, render_html
from termine.parse import Event

NOW = datetime(2026, 11, 2, 23, 45)
FIRST = Event(datetime(2026, 11, 6, 20, 0), True, "Turnier: Offenes Doppel - Mini-Challenger",
              "Turnier: Offenes Doppel- Mini-Challenger - Einlass: 19:30, Start: 20:00")


def text_of(html: str) -> str:
    """Visible text, roughly: tags removed, whitespace collapsed."""
    return " ".join(re.sub(r"<[^>]+>", " ", html.split("<body", 1)[1]).split())


class RenderHtmlTest(unittest.TestCase):
    def test_event_row_shows_weekday_date_time_cleaned_title_and_description(self):
        visible = text_of(render_html([FIRST], NOW))
        self.assertIn("Fr 06.11. 20:00 Offenes Doppel Einlass: 19:30, Start: 20:00", visible)
        self.assertNotIn("Turnier:", visible)
        self.assertNotIn("Mini", visible)

    def test_header_reads_termine_without_blue_bar(self):
        html = render_html([FIRST], NOW)
        self.assertRegex(html, r"<h1>Termine</h1>")
        self.assertNotIn('class="bar"', html)
        self.assertNotIn("Tischfußball", text_of(html))

    def test_description_is_second_line_in_light_gill_sans(self):
        html = render_html([FIRST], NOW)
        self.assertRegex(html, r'<span class="title">Offenes Doppel</span><span class="desc">')
        rule = re.search(r"\.desc\s*\{([^}]*)\}", html).group(1)
        self.assertIn("font-weight: 300", rule)
        self.assertNotIn("uppercase", rule)
        for prop in ("display: block", "white-space: nowrap", "overflow: hidden", "text-overflow: ellipsis"):
            self.assertIn(prop, rule)

    def test_description_is_html_escaped(self):
        html = render_html([Event(datetime(2026, 11, 6, 20), True, "X", "A & <B>")], NOW)
        self.assertIn("A &amp; &lt;B&gt;", html)

    def test_description_that_only_repeats_the_title_has_no_second_line(self):
        html = render_html([Event(datetime(2026, 11, 21, 10), True, "Kickerturnier für Kids und Teens",
                                  "21.11. - Offenes Kickerturnier für Kids und Teens")], NOW)
        self.assertNotIn('class="desc"', html)

    def test_event_without_description_has_no_second_line(self):
        html = render_html([Event(datetime(2026, 11, 6, 20), True, "X")], NOW)
        self.assertNotIn('class="desc"', html)

    def test_title_is_html_escaped(self):
        html = render_html([Event(datetime(2026, 11, 6, 20), True, "Foo & <Bar>")], NOW)
        self.assertIn("Foo &amp; &lt;Bar&gt;", html)
        self.assertNotIn("<Bar>", html)

    def test_event_without_time_shows_no_time(self):
        html = render_html([Event(datetime(2026, 11, 21), False, "Kids")], NOW)
        self.assertIn("Sa 21.11. Kids", text_of(html))
        self.assertNotIn("00:00", html)

    def test_no_events(self):
        self.assertIn("Zurzeit keine Termine", text_of(render_html([], NOW)))

    def test_footer(self):
        visible = text_of(render_html([FIRST], NOW))
        self.assertIn("Stand: Mo 02.11.2026, 23:45", visible)
        self.assertIn("arminia.de/tischfussball", visible)

    def test_fonts_and_crest_are_inlined(self):
        html = render_html([FIRST], NOW, fonts_css="@font-face{X}", crest_src="data:image/svg+xml;base64,AAA")
        self.assertIn("@font-face{X}", html)
        self.assertIn('src="data:image/svg+xml;base64,AAA"', html)

    def test_without_crest_there_is_no_img(self):
        self.assertNotIn("<img", render_html([FIRST], NOW))

    def test_no_links_or_scripts(self):
        html = render_html([FIRST], NOW)
        self.assertNotIn("<a ", html)
        self.assertNotIn("<script", html)

    def test_long_titles_are_cut_with_ellipsis(self):
        html = render_html([FIRST], NOW)
        self.assertIn('class="title"', html)
        rule = re.search(r"\.title\s*\{([^}]*)\}", html).group(1)
        for prop in ("white-space: nowrap", "overflow: hidden", "text-overflow: ellipsis"):
            self.assertIn(prop, rule)

    def test_holiday_event_gets_icon_on_both_sides_of_centred_text(self):
        html = render_html([Event(datetime(2026, 12, 11, 20), True, "Weihnachtsfeier 2026: Monster-DYP")], NOW)
        self.assertRegex(html, r'<li class="has-icon">.*<svg class="icon left"[^>]*>.*</svg>'
                               r'<span class="text">.*</span><svg class="icon right"[^>]*>.*</svg></li>')
        rule = re.search(r"li\.has-icon \.text\s*\{([^}]*)\}", html).group(1)
        self.assertIn("text-align: center", rule)

    def test_holiday_row_is_twice_as_high(self):
        html = render_html([FIRST], NOW)
        rule = re.search(r"li\.has-icon\s*\{([^}]*)\}", html).group(1)
        self.assertIn("grid-row: span 2", rule)
        self.assertIn("grid-template-rows: repeat(8, 1fr)", html)

    def test_holiday_rows_take_two_of_the_eight_slots(self):
        plain = [Event(datetime(2026, 12, d, 20), True, f"DYP {d}") for d in range(1, 9)]
        party = Event(datetime(2026, 12, 3, 20), True, "Weihnachtsfeier")
        self.assertEqual(fit(plain), plain)
        self.assertEqual(fit(plain[:2] + [party] + plain[2:]), plain[:2] + [party] + plain[2:6])
        # A holiday that doesn't fit at the end ends the list: no later event jumps in.
        self.assertEqual(fit(plain[:7] + [party] + plain[7:]), plain[:7])

    def test_ordinary_event_has_no_icon(self):
        html = render_html([FIRST], NOW)
        self.assertNotIn('class="has-icon"', html)
        self.assertNotIn("<svg", html)

    def test_snowflakes_next_to_heading_only_in_christmas_season(self):
        self.assertNotIn('class="snow"', render_html([FIRST], datetime(2026, 11, 30, 18)))
        self.assertRegex(render_html([FIRST], datetime(2026, 12, 1, 6)),
                         r'<h1>Termine</h1><div class="snow"><svg class="flake"')
        self.assertNotIn('class="snow"', render_html([FIRST], datetime(2026, 12, 27, 6)))


if __name__ == "__main__":
    unittest.main()
