"""Small helpers for the tests. You do not need to change this file."""
import unittest
from pathlib import Path

import feeding
import server

TABLES = (Path(__file__).resolve().parent / "check" / "park.sql").read_text(encoding="utf-8").split("INSERT")[0]


class ParkTest(unittest.TestCase):
    def setUp(self):
        """Start each test with empty tables."""
        self.db = server.sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(TABLES)

    def add_keeper(self, name, works=1):
        """Add a keeper. works is 1 or 0, as in park.sql."""
        self.db.execute("INSERT INTO keepers (name, works) VALUES (?, ?)", (name, works))

    def add_animal(self, name, kind="rabbit", keeper="Sara", born=2020, lives_here=1,
                   days="Mon Tue Wed Thu Fri Sat Sun", food="hay", grams=100):
        """Add an animal and its meals. You can set each value yourself.
        For an empty field write None, without quotes, such as born=None.
        A keeper who is not in the table yet is added too, with works=1."""
        keeper_id = None
        if keeper is not None:
            find = "SELECT id FROM keepers WHERE name = ?"
            if not self.db.execute(find, (keeper,)).fetchone():
                self.add_keeper(keeper)
            keeper_id = self.db.execute(find, (keeper,)).fetchone()[0]
        animal_id = self.db.execute(
            "INSERT INTO animals (name, kind, born, keeper_id, lives_here) VALUES (?, ?, ?, ?, ?)",
            (name, kind, born, keeper_id, lives_here)).lastrowid
        for day in days.split():
            self.db.execute("INSERT INTO meals VALUES (?, ?, ?, ?)", (animal_id, day, food, grams))

    def names(self, day):
        """The animals on the list of one day, such as ["Clover", "Fern"]."""
        return [line["animal"] for line in feeding.morning_list(self.db, day)]

    def column(self, day, column):
        """One column of the list: animal, kind, food, grams or keeper.
        With "food" you get something like {"Clover": "hay", "Fern": "corn"}."""
        return {line["animal"]: line[column] for line in feeding.morning_list(self.db, day)}

    def status(self, path):
        """The status code of the reply to one request."""
        return server.answer(self.db, path)[0]
