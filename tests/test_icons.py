import unittest
from datetime import datetime

from termine.icons import (CAKE, CARNIVAL_MASK, CHRISTMAS_TREE, EASTER_EGG, FIREWORKS, PUMPKIN,
                           SANTA_HAT, SUN, christmas_season, icon_for)
from termine.parse import Event


def event(title: str, description: str = "") -> Event:
    return Event(datetime(2026, 12, 11, 20), True, title, description)


class IconForTest(unittest.TestCase):
    def test_keywords_pick_their_icon(self):
        cases = {
            "Weihnachtsfeier 2026: Monster-DYP": CHRISTMAS_TREE,
            "X-Mas DYP": CHRISTMAS_TREE,
            "Nikolaus-Turnier": SANTA_HAT,
            "Silvester-DYP": FIREWORKS,
            "Neujahrsturnier": FIREWORKS,
            "Osterturnier": EASTER_EGG,
            "Ostern am Kicker": EASTER_EGG,
            "Faschings-DYP": CARNIVAL_MASK,
            "Karneval": CARNIVAL_MASK,
            "Halloween Party": PUMPKIN,
            "Sommerfest": SUN,
            "Grillabend": SUN,
            "10 Jahre Jubiläum": CAKE,
            "Geburtstagsturnier": CAKE,
        }
        for title, shapes in cases.items():
            with self.subTest(title=title):
                self.assertEqual(icon_for(event(title)), shapes)

    def test_keyword_in_description_counts(self):
        self.assertEqual(icon_for(event("Monster-DYP", "Weihnachtsfeier mit Monster-Fun-DYP")),
                         CHRISTMAS_TREE)

    def test_title_wins_over_description(self):
        self.assertEqual(icon_for(event("Nikolaus-DYP", "Kurz vor Weihnachten")), SANTA_HAT)

    def test_ordinary_events_get_no_icon(self):
        for title in ("Offenes Einzel - Mini-Challenger", "Di-DYP", "Kids & Teens: Kickerturnier",
                      "Kloster-Cup"):  # "oster" inside a word isn't Easter
            with self.subTest(title=title):
                self.assertEqual(icon_for(event(title, "Einlass: 19:05")), "")


class ChristmasSeasonTest(unittest.TestCase):
    def test_first_to_26th_of_december(self):
        self.assertFalse(christmas_season(datetime(2026, 11, 30, 23, 59)))
        self.assertTrue(christmas_season(datetime(2026, 12, 1, 0, 0)))
        self.assertTrue(christmas_season(datetime(2026, 12, 26, 18, 0)))
        self.assertFalse(christmas_season(datetime(2026, 12, 27, 6, 0)))


if __name__ == "__main__":
    unittest.main()
