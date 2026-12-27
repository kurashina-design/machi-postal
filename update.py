"""Replace the bundled data with the ZIP files of Japan Post.

  update.py [--large-change] postal.zip office.zip

Nothing is replaced if a file looks wrong. More than 1% of its rows added or
removed also stops the update: the largest month from 2023-07 to 2026-11 had
0.7%. After checking that such a change is real, pass --large-change.
"""
import csv
import io
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

from postal_rules import encode_rows

TARGET = Path(__file__).parent / "machi_postal/data"
LARGE_CHANGE = .01
# In the order of the municipality codes, which start with 01 to 47.
PREFECTURES = """
北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県
東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県
滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県
香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県
""".split()
PREFECTURE_CODES = {f"{i:02d}": name for i, name in enumerate(PREFECTURES, 1)}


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
            if fields[1] != PREFECTURE_CODES.get(row[0][:2]):
                raise ValueError(f"Wrong prefecture in {name}:{line}: {row[0]} {fields[1]}")
            yield fields


def update(national, offices, large_change=False):
    previous = {False: Counter(), True: Counter()}
    for path in TARGET.glob("???.tsv"):
        for line in path.read_text(encoding="utf8").splitlines():
            row = line.split("\t")
            office = len(row) >= 6
            previous[office][tuple(row[:6 if office else 4])] += 1
    groups = defaultdict(list)
    for office, archive, minimum in [(False, national, 100_000), (True, offices, 20_000)]:
        rows = list(read_rows(archive, office))
        if len(rows) < minimum or len({r[1] for r in rows}) != 47:
            raise ValueError(f"Incomplete dataset: {archive}")
        old, new = previous[office], Counter(rows)
        total, added, removed = (sum(c.values()) for c in (old, new - old, old - new))
        change = f"{archive}: {len(rows)} rows, {added} added, {removed} removed"
        print(change)
        if total and max(added, removed) > total * LARGE_CHANGE and not large_change:
            raise ValueError(f"Large change in {change}. If it is real, pass --large-change")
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
    args = sys.argv[1:]
    large_change = "--large-change" in args
    if large_change:
        args.remove("--large-change")
    update(*args, large_change=large_change)
