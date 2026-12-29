"""Public figures of Dukys: servers and songs played.

Its site gives them as JSON, the same numbers that its front page shows. Nothing else is read. When the
answer has another shape the reader returns None and the caller keeps the last card, instead of publishing
a wrong number.
"""
from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass

FIGURES_URL = "https://dukys.app/api/v1/public/figures"
LONGEST_ANSWER = 65536  # bytes; the answer has some 130


@dataclass(frozen=True)
class Figures:
    servers: int
    songs: int

    def rounded(self) -> "Figures":
        """Round down (servers to tens, songs to five thousands) so the card changes a few times a day, not every run."""
        return Figures(self.servers // 10 * 10, self.songs // 5000 * 5000)


def _is_count(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def read_figures(answer: str) -> Figures | None:
    try:
        told = json.loads(answer)
    except ValueError:
        return None
    if not isinstance(told, dict) or not (_is_count(told.get("servers")) and _is_count(told.get("songs_played"))):
        return None
    return Figures(told["servers"], told["songs_played"])


def fetch_figures(url: str = FIGURES_URL) -> Figures | None:
    """GET the figures; None on any network error or unrecognised answer."""
    request = urllib.request.Request(url, headers={"User-Agent": "profile-live-data", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return read_figures(response.read(LONGEST_ANSWER).decode("utf-8", "replace"))
    except OSError:
        return None
