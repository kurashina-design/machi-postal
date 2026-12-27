const { openSync, fstatSync, readSync, closeSync } = require('node:fs')
const { join } = require('node:path')

const cache = new Map()
const capacity = 16
const empty = Buffer.alloc(0)

// Keep the accepted characters in sync with the other languages.
const pattern = /^[\t\n\r \u00a0\u3000]*(?:\u3012[\t\n\r \u00a0\u3000]*)?([0-9\uff10-\uff19]{3})[-\u2010-\u2015\u2212\u30fc\uff0d\uff70]?([0-9\uff10-\uff19]{4})[\t\n\r \u00a0\u3000]*$/

// Returns seven ASCII digits, or null.
function normalize(code) {
  if (code === null || code === undefined) return null
  if (typeof code !== 'string') throw new TypeError('code must be a string')
  const match = pattern.exec(code)
  if (!match) return null
  return (match[1] + match[2]).replace(/[\uff10-\uff19]/g, ch => String.fromCharCode(ch.charCodeAt(0) - 0xfee0))
}

function load(prefix) {
  let buffer = empty
  if (cache.size === capacity) {
    const oldest = cache.keys().next().value
    buffer = cache.get(oldest).storage
    cache.delete(oldest)
  }

  let fd
  try {
    fd = openSync(join(__dirname, 'machi_postal/data', prefix + '.tsv'), 'r')
  } catch (error) {
    if (error.code === 'ENOENT') return { storage: buffer, data: empty }
    throw error
  }
  try {
    const size = fstatSync(fd).size
    if (buffer.length < size) buffer = Buffer.allocUnsafeSlow(size)
    let offset = 0
    while (offset < size) {
      const bytes = readSync(fd, buffer, offset, size - offset, null)
      if (bytes === 0) throw new Error('Unexpected EOF in ' + prefix + '.tsv')
      offset += bytes
    }
    // Only the newly read bytes belong to this prefix. Results never expose the buffer.
    return { storage: buffer, data: buffer.subarray(0, size) }
  } finally {
    closeSync(fd)
  }
}

function compare(data, start, code) {
  for (let i = 0; i < 7; i++) {
    const diff = data[start + i] - code.charCodeAt(i)
    if (diff) return diff
  }
  return 0
}

function lineEnd(data, pos) {
  const end = data.indexOf(10, pos)
  return end < 0 ? data.length : end
}

// Keep both bounds aligned with row starts or EOF, including duplicate codes.
function lowerBound(data, key) {
  let low = 0
  let high = data.length
  while (low < high) {
    const mid = (low + high) >>> 1
    const start = mid === low ? low : data.lastIndexOf(10, mid - 1) + 1
    if (compare(data, start, key) < 0) low = lineEnd(data, start) + 1
    else high = start
  }
  return low
}

function completed(prefecture, city, town, emptyReason) {
  return Object.freeze({ prefecture, city, town, emptyReason })
}

function search(code, complete) {
  const key = normalize(code)
  if (key === null) return complete ? null : []
  const prefix = key.slice(0, 3)
  const entry = cache.get(prefix) ?? load(prefix)
  cache.delete(prefix)
  cache.set(prefix, entry)
  const data = entry.data

  const results = complete ? null : []
  let pos = lowerBound(data, key)
  while (pos < data.length && compare(data, pos, key) === 0) {
    const end = lineEnd(data, pos)
    const limit = data[end - 1] === 13 ? end - 1 : end
    const fields = data.toString('utf8', pos + 8, limit).split('\t')
    const [prefecture, city, town] = fields
    if (complete) {
      // Only the first row can have a precomputed override.
      if (fields.length === 4 || fields.length === 6) {
        const tag = fields[fields.length - 1]
        if (tag === '0') return completed('', '', '', 'multiple_prefectures')
        if (tag === '1') return completed(prefecture, '', '', 'multiple_cities')
        if (tag === '4') return completed(prefecture, city, '', 'multiple_towns')
        return completed(prefecture, city, tag.slice(1), tag === '2' ? 'no_town' : null)
      }
      return completed(prefecture, city, town, town ? null : 'no_town')
    }
    const business = fields.length >= 5
    results.push(Object.freeze({
      prefecture, city, town,
      businessName: business ? fields[3] : null,
      street: business ? fields[4] : null
    }))
    pos = end + 1
  }
  return results
}

exports.lookup = function lookup(code) {
  return search(code, false)
}

exports.autocomplete = function autocomplete(code) {
  return search(code, true)
}
