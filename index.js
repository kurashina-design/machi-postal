const { openSync, fstatSync, readSync, closeSync } = require('node:fs')
const { join } = require('node:path')

const cache = new Map()
const capacity = 16
const empty = Buffer.alloc(0)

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

function search(code, complete) {
  if (typeof code !== 'string' || !/^\d{3}-?\d{4}$/.test(code)) return complete ? null : []
  const prefix = code.slice(0, 3)
  const entry = cache.get(prefix) ?? load(prefix)
  cache.delete(prefix)
  cache.set(prefix, entry)
  const data = entry.data

  const key = code.replace('-', '')
  const results = complete ? null : []
  let pos = lowerBound(data, key)
  while (pos < data.length && compare(data, pos, key) === 0) {
    const end = lineEnd(data, pos)
    const limit = data[end - 1] === 13 ? end - 1 : end
    const fields = data.toString('utf8', pos + 8, limit).split('\t')
    const [prefecture, city, town, businessName, street] = fields
    if (complete) {
      // Only the first row can have a precomputed override.
      if (fields.length === 4 || fields.length === 6) {
        const tag = fields[fields.length - 1]
        if (tag === '0') return null
        return Object.freeze({ prefecture, city: tag === '1' ? '' : city, town: tag.slice(1) })
      }
      return Object.freeze({ prefecture, city, town })
    }
    const address = { prefecture, city, town }
    if (fields.length >= 5) Object.assign(address, { businessName, street })
    results.push(Object.freeze(address))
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
