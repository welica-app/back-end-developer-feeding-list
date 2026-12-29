"""All commands of the project. Type: python3 run.py help"""
import base64
import io
import json
import re
import sys
import types
import unittest
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.append(str(HERE / "check"))
PYTHON = "py -3" if sys.platform == "win32" else "python3"
LATER = HERE / "part_3_open_after_part_2.zip"
HELP = """python3 run.py ask Thu          send the request of the page, and show the reply
python3 run.py page             start the server, to see the page in your browser
python3 run.py sql trace.sql    run the query in a file, and print its rows
python3 run.py test             run the old tests and your tests
python3 run.py score first      compare your list with the right lines
python3 run.py prove 2          run your tests on Thursday's code and on your code
python3 run.py hint 1           show the next hint of a part
python3 run.py logbook 1        show one part of your logbook, for the box in the app
python3 run.py open 3           unpack the files of part 3"""


def say(text):
    print(text.replace("python3 run.py", PYTHON + " run.py"))


def stop(text):
    say(text)
    sys.exit(1)


def table(rows):
    wide = [max(len(str(value)) for value in column) for column in zip(*rows)]
    for row in rows:
        print("  ".join(str(value).ljust(size) for value, size in zip(row, wide)).rstrip())


def ask(day):
    import server
    path = f"/api/list?day={day}"
    print(f"Request  GET {path}")
    status, reply = server.answer(server.open_park(), path)
    print(f"Status   {status}")
    if status != 200:
        print(f"Reply    {reply['error']}")
        return
    columns = ("animal", "kind", "food", "grams", "keeper")
    table([columns] + [["?" if line[name] is None else line[name] for name in columns] for line in reply["lines"]])
    print(f"({len(reply['lines'])} lines)")


def sql(name):
    import server
    if not (HERE / name).exists():
        stop(f"There is no file {name} in this folder.")
    db = server.open_park()
    try:
        found = db.execute((HERE / name).read_text(encoding="utf-8-sig"))
        rows = found.fetchall()
    except (server.sqlite3.Error, server.sqlite3.Warning) as problem:
        text = str(problem)
        print(f"The query cannot run: {text}")
        if "binding" in text:
            print("Write a day in place of the ? sign, such as 'Thu'.")
        elif "no such column" in text:
            print("Each column needs its table. If you took a table out, take its columns out of the SELECT line too.")
        elif "one statement" in text:
            print("Keep one query in the file. Put two dashes in front of the lines of the other one.")
        sys.exit(1)
    if not found.description:
        stop(f"There is no SELECT in {name}.")
    table([[column[0] for column in found.description]] + [["NULL" if value is None else value for value in row] for row in rows])
    print(f"({len(rows)} rows)")


def run_tests(names, code=None, quiet=False):
    """Run test files. With code, they test that code in place of your feeding.py."""
    for name in ("feeding", "server", "test_help", "test_old", "test_mine"):
        sys.modules.pop(name, None)
    if code is not None:
        sys.modules["feeding"] = types.ModuleType("feeding")
        exec(compile(code, "feeding", "exec"), sys.modules["feeding"].__dict__)
    tests = unittest.TestSuite()
    for name in names:
        tests.addTests(unittest.defaultTestLoader.loadTestsFromName(name))
    out = io.StringIO() if quiet else sys.stdout
    result = unittest.TextTestRunner(verbosity=0 if quiet else 2, stream=out).run(tests)
    failed = {test.id().split(".")[-1] for test, _ in result.failures}
    broken = {test.id().split(".")[-1] for test, _ in result.errors}
    return result.testsRun, failed, broken


def test():
    total, failed, broken = run_tests(["test_old", "test_mine"])
    print(f"{total - len(failed | broken)} of {total} passed")


def my_tests():
    names = re.findall(r"^    def (test_\w+)", (HERE / "test_mine.py").read_text(encoding="utf-8-sig"), re.M)
    for name in names:
        if names.count(name) > 1:
            stop(f"Two tests in test_mine.py have the name {name}. Python runs only one of them. Give one a new name.")
    return names


def prove(part):
    names = my_tests()
    _, failed, broken = run_tests(["test_mine"], quiet=True)
    if part == "2":
        _, then, stopped = run_tests(["test_mine"], (HERE / "check/thursday.txt").read_text(encoding="utf-8"), quiet=True)
        rows = [("your test", "Thursday's code", "your code now")]
        for name in names:
            rows.append((name, *("ERROR" if name in bad else "FAILS" if name in no else "passes"
                                 for no, bad in ((then, stopped), (failed, broken)))))
        table(rows)
        good = [name for name in names if name in then and name not in failed | broken]
        print(f"Tests that fail on Thursday's code and pass on your code: {len(good)}")
    else:
        if not (HERE / "check/weak.json").exists():
            stop("This belongs to part 3. First type: python3 run.py open 3")
        if failed | broken:
            print("On your own code, these tests do not pass yet:", ", ".join(sorted(failed | broken)))
        noticed = 0
        for letter, packed in json.loads((HERE / "check/weak.json").read_text(encoding="utf-8")).items():
            code = base64.b64decode(packed).decode()
            _, caught, _ = run_tests(["test_mine"], code, quiet=True)
            caught -= failed | broken
            noticed += bool(caught)
            print(f"Weak repair {letter}: " + ("noticed by " + ", ".join(sorted(caught)) if caught else "none of your tests notices it"))
        print(f"Weak repairs that your tests notice: {noticed} of 2")
    if broken:
        print("ERROR means that the test itself stopped halfway. Read the last line of: python3 run.py test".replace("python3", PYTHON))


def score(name):
    import score as sheet
    if name not in sheet.DAYS:
        stop("The sets are first and next.")
    if not (HERE / "check" / f"{name}.json").exists():
        stop("The set next belongs to part 3. First type: python3 run.py open 3")
    print("\n".join(sheet.compare(name)))
    if (HERE / "park.sql").read_text(encoding="utf-8") != (HERE / "check/park.sql").read_text(encoding="utf-8"):
        print("You have changed park.sql. The score uses the park's own data, so this change does not count.")


def open_part():
    with zipfile.ZipFile(LATER) as later:
        for name in later.namelist():
            if not (HERE / name).exists():
                later.extract(name, HERE)
                if not name.startswith(("check/", "hints/")):
                    print("new file:", name)
    print("Nothing of yours was changed. Now read Leo_writes_back.md.")


def hint(part):
    path = HERE / "hints" / f"part_{part}.txt"
    if not path.exists():
        stop("Type a part from 1 to 3. The hints of part 3 come with its files.")
    hints = path.read_text(encoding="utf-8").strip().split("\n---\n")
    used = HERE / "hints_used.txt"
    seen = used.read_text(encoding="utf-8").split() if used.exists() else []
    number = min(seen.count(part) + 1, len(hints))
    print(f"Hint {number} of {len(hints)}")
    say(hints[number - 1])
    used.write_text("\n".join(seen + [part]) + "\n", encoding="utf-8")


def logbook(part):
    text = (HERE / "logbook.md").read_text(encoding="utf-8-sig")
    found = re.search(rf"^## Part {part}\s*$(.*?)(?=^## Part |\Z)", text, re.M | re.S)
    if not found:
        stop(f"There is no heading '## Part {part}' in logbook.md.")
    body = found[1].strip()
    empty = [head for head, rest in re.findall(r"^### (.+?)$(.*?)(?=^### |\Z)", body, re.M | re.S) if not rest.strip()]
    print(body)
    print(f"\n{len(body)} characters. The box in the app takes 3,000.")
    if empty:
        print("Still empty:", "; ".join(empty))


def main(words):
    command, value = (words + ["", ""])[:2]
    if command == "ask" and value:
        ask(value)
    elif command == "page":
        import server
        server.serve()
    elif command == "sql" and value:
        sql(value)
    elif command == "test":
        test()
    elif command == "score" and value:
        score(value)
    elif command == "prove" and value in ("2", "3"):
        prove(value)
    elif command == "open" and value == "3":
        open_part()
    elif command == "hint" and value:
        hint(value)
    elif command == "logbook" and value:
        logbook(value)
    else:
        say(HELP)


def start(words):
    """Run one command. If your code has a mistake, say where, in a few lines."""
    try:
        main(words)
    except SyntaxError as problem:
        print(f"Python cannot read {Path(problem.filename or '').name}, line {problem.lineno}: {problem.msg}")
        sys.exit(1)
    except Exception as problem:
        import traceback
        ours = [step for step in traceback.extract_tb(problem.__traceback__) if Path(step.filename).name in ("feeding.py", "server.py", "test_mine.py")]
        place = f"{Path(ours[-1].filename).name}, line {ours[-1].lineno}: " if ours else ""
        print(f"The code stopped. {place}{type(problem).__name__}: {problem}")
        sys.exit(1)


if __name__ == "__main__":
    start(sys.argv[1:])
