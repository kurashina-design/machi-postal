"""update.py must keep the bundled data when the new files look wrong."""
import csv
import io
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from zipfile import ZipFile

import update

CODES = {name: code for code, name in update.PREFECTURE_CODES.items()}


def snapshot():
    return {path.name: path.read_bytes() for path in update.TARGET.iterdir()}


def archive(path, rows, office):
    """Write rows in the format of Japan Post, with an optional code at the end."""
    text = io.StringIO()
    writer = csv.writer(text)
    for code, pref, city, town, *rest in rows:
        name, street, *jis = rest if office else ["", "", *rest]
        jis = (jis or [CODES[pref]])[0] + "000"
        writer.writerow([jis, "", name, pref, city, town, street, code, *[""] * 5] if office
                        else [jis, "", code, "", "", "", pref, city, town, *[""] * 6])
    with ZipFile(path, "w") as target:
        target.writestr("JIGYOSYO.CSV" if office else "utf_ken_all.csv",
                        text.getvalue().encode("cp932" if office else "utf-8"))
    return path


bundled = snapshot()
towns, offices = [], []
for data in bundled.values():
    for line in data.decode().splitlines():
        row = line.split("\t")
        if len(row) >= 6:
            offices.append(row[:6])
        else:
            towns.append(row[:4])

with tempfile.TemporaryDirectory() as directory:
    directory = Path(directory)
    update.TARGET = directory / "data"
    same_towns = archive(directory / "towns.zip", towns, False)
    same_offices = archive(directory / "offices.zip", offices, True)

    def run(new_towns=None, new_offices=None, **options):
        with redirect_stdout(io.StringIO()):
            update.update(archive(directory / "t.zip", new_towns, False) if new_towns else same_towns,
                          archive(directory / "o.zip", new_offices, True) if new_offices else same_offices,
                          **options)

    def refused(message, *files, **options):
        try:
            run(*files, **options)
        except ValueError as error:
            assert message in str(error), error
        else:
            raise AssertionError(f"Not refused: {message}")
        assert snapshot() == bundled, message

    run()  # The first import has nothing to compare with.
    assert snapshot() == bundled
    run()
    assert snapshot() == bundled

    # A wrong name, and a real name on a row of another prefecture.
    first = towns[0]
    code = CODES[first[1]]
    other = next(name for name in CODES if name != first[1])
    for name in ("東京", other):
        for large_change in (False, True):
            refused("Wrong prefecture", [[first[0], name, *first[2:], code]] + towns[1:],
                    large_change=large_change)
    office = offices[0]
    refused("Wrong prefecture", None, [[office[0], other, *office[2:], CODES[office[1]]]] + offices[1:])
    refused("Incomplete dataset", [row for row in towns if row[1] != "沖縄県"], large_change=True)

    # Exactly 1% is accepted, and one more row is not. Repeated rows count too.
    limit = len(offices) // 100
    refused("Large change", None, offices[limit + 1:])
    refused("Large change", None, offices + offices[:limit + 1])
    refused("Large change", None, [[*r[:4], r[4] + "x", r[5]] for r in offices[:limit + 1]] + offices[limit + 1:])
    refused("Large change", towns[len(towns) // 100 + 1:])
    run(None, offices[limit:])
    assert snapshot() != bundled
    run(large_change=True)
    assert snapshot() == bundled
    run(None, offices[limit + 1:], large_change=True)
    assert snapshot() != bundled
