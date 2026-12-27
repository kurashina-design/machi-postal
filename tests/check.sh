#!/bin/sh
set -eu
python3 release.py check
PYTHONPATH=. python3 tests/test_update.py
expected=$(mktemp)
classes=$(mktemp -d)
trap 'rm -rf "$expected" "$classes"' EXIT
python3 - "$expected" <<'PY'
import re
import sys
from pathlib import Path
from itertools import groupby
from postal_rules import common, normalize_town, encode_rows
from machi_postal import autocomplete, AutocompleteAddress
from machi_postal import Address, lookup, _index
assert isinstance(lookup("1000001")[0], Address)
for line in Path("tests/inputs.tsv").read_text(encoding="utf8").splitlines()[1:]:
    text, code = line.split("\t")
    text = re.sub(r"\\u([0-9a-f]{4})", lambda m: chr(int(m[1], 16)), text)
    assert lookup(text) == ([] if code == "-" else lookup(code)), line
    assert autocomplete(text) == (None if code == "-" else autocomplete(code)), line
assert lookup(None) == [] and autocomplete(None) is None
for function in (lookup, autocomplete):
    for value in (1000001, b"1000001"):
        try:
            function(value)
        except TypeError:
            continue
        raise AssertionError(value)
office = lookup("060-8621")[0]
assert "日本経済新聞社" in office.business_name and office.street.startswith("６丁目")
assert len(lookup("1008370")) > 1
for i in range(30):
    lookup(f"{i:03d}0000")
assert _index.cache_info().currsize == 16
assert lookup("100-0001") == [("東京都", "千代田区", "千代田", None, None)]
assert len(lookup("0040000")) == 2
assert lookup("0000000") == lookup("100--0001") == []

with open(sys.argv[1], "w", encoding="utf8") as output:
    # Without a result the reason is empty. "-" means that every field is filled.
    def check(code, fields, reason):
        expected = None
        if reason:
            expected = AutocompleteAddress(*fields, *[""] * (3 - len(fields)), None if reason == "-" else reason)
        assert autocomplete(code) == expected, code
        print(code, *(expected or ("", "", ""))[:3], reason, sep="\t", file=output)

    # listed: one entry names several towns, such as 井道、奥井道、内井道.
    def reason(values, listed):
        for column, name in zip(zip(*values), ("prefectures", "cities", "towns")):
            if len(set(column)) > 1:
                return "multiple_" + name
        return "-" if values[0][2] else "multiple_towns" if listed else "no_town"

    for path in sorted(Path("machi_postal/data").glob("*.tsv")):
        lines = [tuple(line.split("\t")) for line in path.read_text(encoding="utf8").splitlines()]
        raw = [row[:6] if len(row) >= 6 else row[:4] for row in lines]
        assert list(encode_rows(raw)) == lines, path
        for code, group in groupby(raw, lambda row: row[0]):
            rows = list(group)
            assert lookup(code) == [row[1:] if len(row) == 6 else row[1:] + (None, None) for row in rows], code
            listed = any(re.search("、", r[3].split("（")[0]) and not town for r, town in
                         ((r, normalize_town(*r[:4], len(r) == 6)[1]) for r in rows))
            values = [(r[1], r[2], normalize_town(*r[:4], len(r) == 6)[1]) for r in reversed(rows)]
            check(code, common(values), reason(values, listed))

    for line in Path("tests/cases.tsv").read_text(encoding="utf8").splitlines()[1:]:
        code, count, *fields, reason = line.split("\t")
        assert len(lookup(code)) == int(count), code
        check(code, [f for f in fields if f != "-"], "" if count == "0" else reason)
PY
node - "$expected" <<'JS'
const { lookup, autocomplete } = require('.')
const assert = require('node:assert/strict')
const chiyoda = [{ prefecture: '東京都', city: '千代田区', town: '千代田', businessName: null, street: null }]
assert.deepEqual(lookup('100-0001'), chiyoda)
const office = lookup('060-8621')[0]
assert.ok(office.businessName.includes('日本経済新聞社') && office.street.startsWith('６丁目'))
assert.ok(lookup('1008370').length > 1)
assert.equal(lookup('0040000').length, 2)
assert.deepEqual(lookup('0000000'), [])
assert.deepEqual(lookup('100--0001'), [])
const fs = require('node:fs')
for (const file of fs.readdirSync('machi_postal/data').filter(f => f.endsWith('.tsv'))) {
  const expected = new Map()
  for (const line of fs.readFileSync('machi_postal/data/' + file, 'utf8').split(/\r?\n/)) {
    if (!line) continue
    const [code, ...fields] = line.split('\t')
    if (!expected.has(code)) expected.set(code, [])
    expected.get(code).push(fields.length >= 5 ? fields.slice(0, 5) : [...fields.slice(0, 3), null, null])
  }
  for (const [code, rows] of expected) {
    assert.deepEqual(lookup(code).map(a => Object.values(a)), rows, code)
  }
}
for (const line of fs.readFileSync(process.argv[2], 'utf8').split(/\r?\n/)) {
  if (!line) continue
  const [code, prefecture, city, town, reason] = line.split('\t')
  assert.deepEqual(autocomplete(code), reason ? { prefecture, city, town, emptyReason: reason === '-' ? null : reason } : null, code)
}
for (const line of fs.readFileSync('tests/inputs.tsv', 'utf8').split('\n').slice(1)) {
  if (!line) continue
  const [escaped, code] = line.split('\t')
  const text = escaped.replace(/\\u([0-9a-f]{4})/g, (_, hex) => String.fromCharCode(parseInt(hex, 16)))
  assert.deepEqual(lookup(text), code === '-' ? [] : lookup(code), line)
  assert.deepEqual(autocomplete(text), code === '-' ? null : autocomplete(code), line)
}
for (const value of [null, undefined]) {
  assert.deepEqual(lookup(value), [])
  assert.equal(autocomplete(value), null)
}
assert.throws(() => lookup(1000001), TypeError)
assert.throws(() => autocomplete(1000001), TypeError)
// LRU eviction must not change previously returned objects or expose stale bytes.
assert.deepEqual(lookup('0608621')[0], office)
assert.deepEqual(lookup('0000000'), [])
assert.deepEqual(lookup('1000001'), chiyoda)
JS
# Remove JARs of other versions, which would also match target/*.
mvn -q clean package
# TEST_JAVA can name an older runtime, such as Java 8.
javac --release 8 -Xlint:-options -encoding UTF-8 -cp 'target/*' -d "$classes" tests/Lookup.java
"${TEST_JAVA:-java}" -version
"${TEST_JAVA:-java}" -ea -cp "target/*:$classes" Lookup "$expected"
