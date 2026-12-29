"""Compares your list with the lines that are right. It works on a copy of the park's own data."""
import hashlib
import json
from collections import Counter
from pathlib import Path

import feeding
import server

HERE = Path(__file__).resolve().parent
DAYS = {"first": ("Fri", "Sat", "Sun", "Mon", "Tue", "Wed", "Thu"), "next": ("Fri", "Sat", "Sun")}
TITLE = {"first": "Set first: the seven mornings up to Thursday", "next": "Set next: the three mornings from tomorrow"}


def mark(*values):
    """The right lines are kept as marks like this, so that nobody reads them by accident."""
    return hashlib.sha256("|".join(str(value) for value in values).encode()).hexdigest()[:16]


def marks_of(day, line):
    keeper = line["keeper"] if line["keeper"] not in (None, "", "?") else "?"
    return mark(day, line["animal"]), mark(day, line["animal"], line["food"], line["grams"], keeper)


def compare(name):
    db = server.sqlite3.connect(":memory:")
    db.executescript((HERE / "park.sql").read_text(encoding="utf-8"))
    if name == "next":
        db.executescript((HERE / "from_tomorrow.sql").read_text(encoding="utf-8"))
    truth = dict(json.loads((HERE / f"{name}.json").read_text(encoding="utf-8")))
    mine = [marks_of(day, line) for day in DAYS[name] for line in feeding.morning_list(db, day)]
    seen = Counter(animal for animal, _ in mine)
    full = dict(mine)
    right = sum(full.get(animal) == whole for animal, whole in truth.items())
    missing = sum(animal not in seen for animal in truth)
    extra = sum(number - (animal in truth) for animal, number in seen.items())
    return [TITLE[name],
            f"  Lines that should be there   {len(truth):>4}",
            f"  Right on your list           {right:>4}",
            f"  Missing on your list         {missing:>4}",
            f"  There, with a wrong field    {len(truth) - right - missing:>4}",
            f"  Too many on your list        {extra:>4}"]
