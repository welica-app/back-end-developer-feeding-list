"""The tests that the page already had. Run them with: python3 run.py test"""
from test_help import ParkTest


class OldTests(ParkTest):
    def test_an_animal_with_a_meal_is_on_the_list(self):
        self.add_animal("Clover", keeper="Sara", days="Thu")
        self.assertEqual(["Clover"], self.names("Thu"))

    def test_an_animal_without_a_meal_that_day_is_not_on_the_list(self):
        self.add_animal("Clover", keeper="Sara", days="Mon Wed")
        self.assertEqual([], self.names("Thu"))

    def test_an_animal_that_moved_away_is_not_on_the_list(self):
        self.add_animal("Clover", keeper="Sara", days="Thu")
        self.add_animal("Bella", keeper="Omar", days="Thu", lives_here=0)
        self.assertEqual(["Clover"], self.names("Thu"))

    def test_the_reply_has_status_200(self):
        self.add_animal("Clover", keeper="Sara", days="Thu")
        self.assertEqual(200, self.status("/api/list?day=Thu"))

    def test_a_day_that_does_not_exist_has_status_400(self):
        self.assertEqual(400, self.status("/api/list?day=Someday"))
