"""Lyric timing: every line / word, plus lookup helpers."""
from __future__ import annotations

import json

from . import config


class Timing:
    def __init__(self, path=config.TIMING):
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.duration = float(raw["duration"])
        self.lines = raw["lines"]
        self.sections = raw["sections"]
        self.by_id = {ln["id"]: ln for ln in self.lines}
        # sorted for cheap lookup
        self._sorted = sorted(self.lines, key=lambda ln: ln["start"])

    def active_line(self, t: float):
        """Line whose start <= t < display_end.  If two overlap, latest wins."""
        best = None
        for ln in self._sorted:
            if ln["start"] > t:
                break
            if t < ln["display_end"] and (best is None or ln["start"] >= best["start"]):
                best = ln
        return best

    def line(self, line_id: int):
        return self.by_id[line_id]

    def lines_between(self, a: float, b: float):
        return [ln for ln in self.lines if a <= ln["start"] < b]

    def current_word(self, line, t):
        """Index of last started word, or -1."""
        idx = -1
        for i, w in enumerate(line["words"]):
            if w["start"] <= t:
                idx = i
            else:
                break
        return idx
