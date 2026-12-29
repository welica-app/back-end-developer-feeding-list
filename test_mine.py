"""Your tests. Run them with: python3 run.py test"""
from test_help import ParkTest


class MyTests(ParkTest):
    # An example. Each test starts with an empty park of its own, and the
    # animals in it are made up. Copy the example, give the copy a new name
    # that begins with test_, and change what it adds and what it expects.
    # test_help.py says what you can add.
    def test_the_list_shows_the_food(self):
        self.add_animal("Fern", kind="hen", food="corn", days="Thu")
        # First what you expect, then what the list really holds.
        self.assertEqual({"Fern": "corn"}, self.column("Thu", "food"))
