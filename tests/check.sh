#!/bin/sh
set -eu
expected=$(mktemp)
trap 'rm -f "$expected"' EXIT
python3 - "$expected" <<'PY'
import sys
from pathlib import Path
from itertools import groupby
from postal_rules import common, normalize_town, encode_rows
from machi_postal import autocomplete, AutocompleteAddress
from machi_postal import Address, OfficeAddress, lookup, _index
assert isinstance(lookup("1000001")[0], Address)
for invalid in ("", "100000", "10000001", "10-00001", "1000001-", "１０００００１",
                "100 0001", "1000001\n", "100000²", "100-000a", "100-00-1"):
    assert lookup(invalid) == [] and autocomplete(invalid) is None, invalid
office = lookup("060-8621")[0]
assert isinstance(office, OfficeAddress)
assert "日本経済新聞社" in office.business_name and office.street.startswith("６丁目")
assert len(lookup("1008370")) > 1
for i in range(30):
    lookup(f"{i:03d}0000")
assert _index.cache_info().currsize == 16
assert lookup("100-0001") == [("東京都", "千代田区", "千代田")]
assert len(lookup("0040000")) == 2
assert lookup("0000000") == lookup("100--0001") == []

with open(sys.argv[1], "w", encoding="utf8") as output:
    def check(code, values):
        expected = AutocompleteAddress(*(values + [""] * (3 - len(values)))) if values else None
        assert autocomplete(code) == expected, code
        print(code, *(expected or ("", "", "")), sep="\t", file=output)

    for path in sorted(Path("machi_postal/data").glob("*.tsv")):
        lines = [tuple(line.split("\t")) for line in path.read_text(encoding="utf8").splitlines()]
        raw = [row[:6] if len(row) >= 6 else row[:4] for row in lines]
        assert list(encode_rows(raw)) == lines, path
        for code, group in groupby(raw, lambda row: row[0]):
            rows = list(group)
            assert lookup(code) == [row[1:] for row in rows], code
            values = [(r[1], r[2], normalize_town(*r[:4], len(r) == 6)[1]) for r in reversed(rows)]
            check(code, common(values))

    for line in Path("tests/cases.tsv").read_text(encoding="utf8").splitlines()[1:]:
        code, count, *fields = line.split("\t")
        assert len(lookup(code)) == int(count), code
        check(code, [f for f in fields if f != "-"])
PY
node - "$expected" <<'JS'
const { lookup, autocomplete } = require('.')
const assert = require('node:assert/strict')
assert.deepEqual(lookup('100-0001'), [{ prefecture: '東京都', city: '千代田区', town: '千代田' }])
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
    expected.get(code).push(fields.slice(0, fields.length >= 5 ? 5 : 3))
  }
  for (const [code, rows] of expected) {
    assert.deepEqual(lookup(code).map(a => Object.values(a)), rows, code)
  }
}
for (const line of fs.readFileSync(process.argv[2], 'utf8').split(/\r?\n/)) {
  if (!line) continue
  const [code, prefecture, city, town] = line.split('\t')
  assert.deepEqual(autocomplete(code), prefecture ? { prefecture, city, town } : null, code)
}
assert.equal(autocomplete('100--0001'), null)
// LRU eviction must not change previously returned objects or expose stale bytes.
assert.deepEqual(lookup('0608621')[0], office)
assert.deepEqual(lookup('0000000'), [])
assert.deepEqual(lookup('1000001'), [{ prefecture: '東京都', city: '千代田区', town: '千代田' }])
JS
mvn -q package
java -ea -cp 'target/*' tests/Lookup.java "$expected"
