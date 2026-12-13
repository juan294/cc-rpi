"""Execute the shipped example against simulated registration and server boundaries."""
from pathlib import Path
import re
import subprocess
import unittest

SKILL = Path(__file__).resolve().parents[1] / 'templates/skills/webmcp/SKILL.md'

SCENARIO = r"""
import assert from 'node:assert/strict'
let current
const page = { modelContext: {
  registerTool(tool, { signal }) {
    assert.equal(current, undefined)
    current = tool
    signal.addEventListener('abort', () => { current = undefined })
  }
}}
const query = { query: 'tomato soup' }
let calls = []
let response = { status: 200, names: ['Tomato soup'] }
async function lookup(text, options) {
  calls.push(text)
  assert.equal(options.signal.aborted, false)
  return response
}

assert.equal(mountSearch({}, lookup).state, 'unavailable')
assert.equal(mountSearch({ modelContext: {} }, lookup).state, 'unavailable')
assert.equal(current, undefined)
const failed = { modelContext: { registerTool() { throw Error('private details') } } }
assert.equal(mountSearch(failed, lookup).state, 'registration failed')
const view = mountSearch(page, lookup)
const old = current
assert.equal(old.name, 'search_recipes')
assert.equal((await old.execute({ query: 42 })).error, 'input')
assert.equal((await old.execute({ query: '  ' })).error, 'input')
assert.deepEqual(calls, [])
response = { status: 403, names: ['Private recipe'] }
assert.equal((await readWithRecovery(old, query, assert.fail, assert.fail)).error, 'denied')
response = { status: 200, names: [1n] }
assert.equal((await old.execute(query)).error, 'output')
response = { status: 200, names: new Array(1) }
assert.equal((await old.execute(query)).error, 'output')
response = { status: 200, names: [] }
assert.equal((await old.execute(query)).error, 'empty')

// Unmount while a response is still in flight. Its late success must be discarded.
let complete
response = new Promise(resolve => { complete = resolve })
const pending = old.execute(query)
view.unmount()
assert.equal(current, undefined)
response = { status: 200, names: ['Tomato soup'], private: 'do not forward' }
complete(response)
assert.equal((await pending).error, 'cancelled')
assert.equal(calls.length, 5)
const next = mountSearch(page, lookup)
assert.equal(current.name, old.name)
assert.notEqual(current, old)
calls = []
assert.equal((await old.execute(query)).error, 'stale')
const discover = async () => current
assert.equal((await readWithRecovery(old, query, discover, () => false)).error, 'stale')
assert.deepEqual(calls, [])
assert.equal((await readWithRecovery(old, query, discover, async () => false)).error, 'stale')
assert.equal((await readWithRecovery(old, query, discover, () => 'pending')).error, 'stale')
assert.equal((await readWithRecovery(old, query, () => ({ ...current, name: 'other' }), () => true)).error, 'stale')
const found = await readWithRecovery(old, query, discover, tool => tool === current)
response.names[0] = null
assert.deepEqual(found, { names: ['Tomato soup'] })
assert.deepEqual(calls, ['tomato soup'])
let discoveries = 0
const staleAgain = await readWithRecovery(old, query, async () => {
  assert.equal(++discoveries, 1)
  const handle = current
  next.unmount()
  return handle
}, () => true)
assert.equal(staleAgain.error, 'stale')
assert.equal(discoveries, 1)
assert.deepEqual(calls, ['tomato soup'])
"""


class WebMCPExampleTests(unittest.TestCase):
    def test_remount_requires_a_new_authorized_handle_and_allows_one_retry(self):
        blocks = re.findall(r'```js\n(.*?)\n```', SKILL.read_text(), re.S)
        example = next((block for block in blocks if 'function mountSearch(' in block), None)
        self.assertIsNotNone(example, 'missing runnable WebMCP registration example')
        result = subprocess.run(['node', '--input-type=module', '-'], input=example + '\n' + SCENARIO,
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
