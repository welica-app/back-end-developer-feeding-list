"""Makes the feeding list for one morning."""

DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

QUERY = """
SELECT a.name, a.kind, m.food, m.grams, k.name
FROM animals a
JOIN meals m ON m.animal_id = a.id
JOIN keepers k ON k.id = a.keeper_id
WHERE a.lives_here = 1 AND m.day = ?
ORDER BY a.name
"""


def morning_list(db, day):
    """Return the lines of the list for one day, such as "Thu"."""
    lines = []
    for row in find_meals(db, day):
        lines.append(as_line(row))
    return lines


def find_meals(db, day):
    """Ask the database. The day goes into the query in place of the ? sign."""
    return db.execute(QUERY, (day,)).fetchall()


def as_line(row):
    """Give each value of a row its name."""
    animal, kind, food, grams, keeper = row
    return {"animal": animal, "kind": kind, "food": food, "grams": grams, "keeper": keeper}
