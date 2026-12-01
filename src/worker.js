// Serves today's verse page (IST) at "/" so crawlers and link previews see today's meta tags.
// Every other URL is served straight from the static assets. Any problem falls back to the static index.html.
const FIRST = '2026-11-28', LAST = '2027-12-31';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/' && (request.method === 'GET' || request.method === 'HEAD')) {
      try {
        let date = new Date(Date.now() + 5.5 * 3600 * 1000).toISOString().slice(0, 10); // today in IST
        if (date < FIRST) date = FIRST;
        if (date > LAST) date = LAST;
        const res = await env.ASSETS.fetch(new Request(new URL('/verse/' + date + '/', url.origin).toString()));
        if (res.ok) {
          const out = new HTMLRewriter()
            .on('link[rel="canonical"]', { element(e) { e.setAttribute('href', 'https://at1.in/'); } })
            .on('meta[property="og:url"]', { element(e) { e.setAttribute('content', 'https://at1.in/'); } })
            .transform(res);
          const headers = new Headers(out.headers);
          headers.set('content-type', 'text/html; charset=utf-8');
          headers.set('cache-control', 'public, max-age=300');
          return new Response(out.body, { status: 200, headers });
        }
      } catch (err) { /* fall through to the static page */ }
    }
    return env.ASSETS.fetch(request);
  },
};
