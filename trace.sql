-- Write your query here. Run it with: python3 run.py sql trace.sql
-- The tables and their columns are explained at the top of park.sql.
-- Text needs single quotes, such as 'Thu'. Two dashes make a line a comment.
--
-- This example shows the animals whose year of birth nobody knows.
-- NULL means that a field is empty. You find an empty field with IS NULL.
SELECT name, kind
FROM animals
WHERE born IS NULL;
