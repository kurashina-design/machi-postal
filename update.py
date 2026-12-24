import csv
import io
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

from postal_rules import encode_rows

TARGET = Path(__file__).parent / "machi_postal/data"


def read_rows(archive, office):
    name, encoding, width = (("JIGYOSYO.CSV", "cp932", 13) if office
                             else ("utf_ken_all.csv", "utf-8-sig", 15))
    with ZipFile(archive) as source, source.open(name) as raw:
        reader = csv.reader(io.TextIOWrapper(raw, encoding=encoding, newline=""), strict=True)
        for line, row in enumerate(reader, 1):
            if len(row) != width:
                raise ValueError(f"Invalid column count in {name}:{line}")
            if office:
                fields = (row[7], row[3], row[4], row[5], row[2], row[6])
                required = (row[3], row[4], row[2])
            else:
                fields = (row[2], *row[6:9])
                required = row[6:9]
            if (not re.fullmatch("[0-9]{7}", fields[0]) or not all(required)
                    or any(re.search(r"[\t\r\n\0]", s) for s in fields)):
                raise ValueError(f"Invalid CSV record {name}:{line}")
            yield fields


def update(national, offices):
    previous = Counter()
    for path in TARGET.glob("???.tsv"):
        previous.update(line.count(b"\t") >= 5 for line in path.read_bytes().splitlines())
    groups = defaultdict(list)
    for office, archive, minimum in [(False, national, 100_000), (True, offices, 20_000)]:
        rows = list(read_rows(archive, office))
        if len(rows) < max(minimum, previous[office] * .99) or len({r[1] for r in rows}) != 47:
            raise ValueError(f"Incomplete dataset: {archive}")
        for row in rows:
            groups[row[0][:3]].append(row)
    # Validate every group before replacing any files.
    encoded = {prefix: "".join("\t".join(row) + "\n" for row in encode_rows(group)).encode()
               for prefix, group in groups.items()}
    TARGET.mkdir(exist_ok=True)
    for prefix, data in encoded.items():
        path = TARGET / f"{prefix}.tsv"
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(data)
        tmp.replace(path)
    for path in TARGET.glob("???.tsv"):
        if path.stem not in groups:
            path.unlink()


if __name__ == "__main__":
    update(*sys.argv[1:])
