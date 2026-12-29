# What belongs on the list

1. The list for a day has one line for each breakfast of that day in the food plan (the table `meals`).
2. Only animals that live in the park are on it. An animal that has moved away stays in the database, but not on the list.
3. A line has five fields: the animal, its kind, the food, the grams, and the name of the keeper who looks after the animal.
4. If a value is not known, its field stays empty. In Python an empty field is `None`. The page shows it as a question mark. Nobody fills in a guess.
5. Who looks after which animal is Leo's decision. Please do not change the data of the park.

## The score

A line is right if all five fields are right.

An example with a made-up animal: Fern the hen gets corn on Monday, and her year of birth is not known. Her line is right without it, because the year is not a field of the list.

## The paper list

It has the day, the animal, the food and the grams. The office does not write down the keeper there. The score knows the keepers too.

The foods and amounts are made up for this project. Do not use them to feed a real animal.
