"""Offline tests for the reader of the figures of Dukys and its rounding policy."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from live_profile.dukys_figures import Figures, read_figures
from live_profile.render_dukys_card import render_dukys_card
from tests.fixtures import NOW

ANSWER = {"servers": 1340, "songs_played": 394271, "songs_counted_since": "2025-10-26", "people_ever": 796, "as_of_unix": 1798578546}


def without(name: str) -> dict:
    return {key: value for key, value in ANSWER.items() if key != name}


class ReadFigures(unittest.TestCase):
    def test_reads_both_numbers(self):
        self.assertEqual(read_figures(json.dumps(ANSWER)), Figures(1340, 394271))

    def test_what_is_not_the_answer_returns_none(self):
        for answer in ("", "<html></html>", "[]", "null", "7", '{"error":"not_found"}'):
            with self.subTest(answer=answer):
                self.assertIsNone(read_figures(answer))

    def test_a_single_figure_is_not_enough(self):
        for name in ("servers", "songs_played"):
            with self.subTest(missing=name):
                self.assertIsNone(read_figures(json.dumps(without(name))))

    def test_what_is_not_a_count_is_not_a_figure(self):
        for value in ("many", "1340", None, True, 0, -1, 13.5, [1340]):
            with self.subTest(value=value):
                self.assertIsNone(read_figures(json.dumps({**ANSWER, "servers": value})))


class Rounding(unittest.TestCase):
    def test_rounding_goes_down_and_never_overstates(self):
        real = Figures(1349, 394999)
        rounded = real.rounded()
        self.assertEqual(rounded, Figures(1340, 390000))
        self.assertTrue(rounded.servers <= real.servers and rounded.songs <= real.songs)

    def test_rounding_is_idempotent_so_small_changes_do_not_redraw_the_card(self):
        self.assertEqual(Figures(1349, 394999).rounded().rounded(), Figures(1349, 394999).rounded())
        self.assertEqual(Figures(1341, 390001).rounded(), Figures(1349, 394999).rounded())

    def test_the_card_shows_the_rounded_numbers_it_is_given(self):
        with tempfile.TemporaryDirectory() as folder:
            mark = Path(folder, "mark.webp")
            mark.write_bytes(b"RIFF")
            svg = render_dukys_card(Figures(1349, 394999).rounded(), NOW, mark)
        self.assertIn(">1,340+<", svg)
        self.assertIn(">390,000+<", svg)
        self.assertNotIn("394,999", svg)


if __name__ == "__main__":
    unittest.main()
