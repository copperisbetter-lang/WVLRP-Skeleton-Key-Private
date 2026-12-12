import { sourceRevision } from './revision.mjs';

export default {
  fetch(request) {
    const { pathname } = new URL(request.url);
    const headers = { 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', 'x-robots-tag': 'noindex' };
    if (!['GET', 'HEAD'].includes(request.method))
      return new Response(null, {status: 405, headers: {...headers, allow: 'GET, HEAD'}});
    if (pathname === '/healthz')
      return new Response(request.method === 'HEAD' ? null : JSON.stringify({ok: true, environment: 'staging', revision: sourceRevision}), {
        headers: {...headers, 'content-type': 'application/json; charset=utf-8'}
      });
    if (pathname === '/')
      return new Response(request.method === 'HEAD' ? null : 'The Wild: deployment test only. This is not the live game.\n', {
        headers: {...headers, 'content-type': 'text/plain; charset=utf-8'}
      });
    return new Response(null, {status: 404, headers});
  }
};
