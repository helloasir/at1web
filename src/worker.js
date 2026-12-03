// at1.in (English). Serves today's verse page (IST) at "/" and adds hreflang links to the matching Tamil page
// (https://tamil.at1.in) on "/" and on /verse/YYYY-MM-DD/ for 2027-01-01 .. 2028-12-31, so no page files need editing.
// Any problem falls back to the plain static page.
const FIRST = '2026-11-28', LAST = '2028-12-31';          // English site range
const TA_FIRST = '2027-01-01', TA_LAST = '2028-12-31';    // dates that also exist on tamil.at1.in
const EN = 'https://at1.in', TA = 'https://tamil.at1.in';
const alt = (lang, href) => `<link rel="alternate" hreflang="${lang}" href="${href}">\n`;

// replaces any existing hreflang links and puts the given ones at the end of <head>
const withAlternates = (res, links) => new HTMLRewriter()
  .on('link[hreflang]', { element(e) { e.remove(); } })
  .on('head', { element(e) { e.append(links, { html: true }); } })
  .transform(res);

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const readOnly = request.method === 'GET' || request.method === 'HEAD';

    if (url.pathname === '/' && readOnly) {
      try {
        let date = new Date(Date.now() + 5.5 * 3600 * 1000).toISOString().slice(0, 10); // today in IST
        if (date < FIRST) date = FIRST;
        if (date > LAST) date = LAST;
        const res = await env.ASSETS.fetch(new Request(new URL('/verse/' + date + '/', url.origin).toString()));
        if (res.ok) {
          const out = new HTMLRewriter()
            .on('link[rel="canonical"]', { element(e) { e.setAttribute('href', EN + '/'); } })
            .on('meta[property="og:url"]', { element(e) { e.setAttribute('content', EN + '/'); } })
            .on('link[hreflang]', { element(e) { e.remove(); } })
            .on('head', { element(e) { e.append(alt('en', EN + '/') + alt('ta', TA + '/'), { html: true }); } })
            .transform(res);
          const headers = new Headers(out.headers);
          headers.set('content-type', 'text/html; charset=utf-8');
          headers.set('cache-control', 'public, max-age=300');
          return new Response(out.body, { status: 200, headers });
        }
      } catch (err) { /* fall through to the static page */ }
    }

    const m = readOnly && url.pathname.match(/^\/verse\/(\d{4}-\d{2}-\d{2})\/$/);
    if (m && m[1] >= TA_FIRST && m[1] <= TA_LAST) {
      try {
        const res = await env.ASSETS.fetch(request);
        if (res.ok && (res.headers.get('content-type') || '').includes('text/html')) {
          return withAlternates(res, alt('en', `${EN}/verse/${m[1]}/`) + alt('ta', `${TA}/verse/${m[1]}/`));
        }
        return res;
      } catch (err) { /* fall through to the static page */ }
    }
    return env.ASSETS.fetch(request);
  },
};
