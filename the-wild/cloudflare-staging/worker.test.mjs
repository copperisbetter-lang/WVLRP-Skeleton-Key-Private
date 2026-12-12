import test from 'node:test';
import assert from 'node:assert/strict';
import worker from './worker.mjs';
const fetch = (path, method='GET') => worker.fetch(new Request('https://example.test' + path, {method}));
test('health identifies staging and its source revision', async () => {
  const response = await fetch('/healthz');
  assert.equal(response.status, 200);
  const {ok, environment, revision} = await response.json();
  assert.equal(ok, true);
  assert.equal(environment, 'staging');
  assert.match(revision, /^(local|[0-9a-f]{12})$/);
  assert.equal(response.headers.get('cache-control'), 'no-store');
});
test('no account, source or wardrobes are served', async () => {
  for (const path of ['/api/profile', '/play', '/worker.mjs', '/outfits/jan.glb'])
    assert.equal((await fetch(path)).status,404);
  assert.equal((await fetch('/healthz','POST')).status,405);
  assert.equal(await (await fetch('/healthz','HEAD')).text(),'');
  assert.match(await (await fetch('/')).text(), /not the live game/i);
});
