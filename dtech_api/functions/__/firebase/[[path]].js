const FIREBASE_AUTH_ORIGIN = 'https://dtech-api-5415b.firebaseapp.com';
const STRIP_REQ_HEADERS = [
    'host',
    'cf-connecting-ip',
    'cf-ipcountry',
    'cf-ray',
    'cf-visitor',
    'x-forwarded-for',
    'x-forwarded-proto',
    'x-real-ip',
];

export async function onRequest(context) {
    const req = context.request;
    const url = new URL(req.url);
    const targetUrl = new URL(url.pathname + url.search, FIREBASE_AUTH_ORIGIN);

    const reqHeaders = new Headers(req.headers);
    for (const h of STRIP_REQ_HEADERS) {
        reqHeaders.delete(h);
    }

    const method = String(req.method || 'GET').toUpperCase();
    const upstreamResp = await fetch(targetUrl.toString(), {
        method,
        headers: reqHeaders,
        body: method === 'GET' || method === 'HEAD' ? undefined : req.body,
        redirect: 'manual',
    });

    const outHeaders = new Headers(upstreamResp.headers);
    const loc = outHeaders.get('Location');
    if (loc && loc.startsWith(`${FIREBASE_AUTH_ORIGIN}/`)) {
        outHeaders.set('Location', `${url.origin}${loc.slice(FIREBASE_AUTH_ORIGIN.length)}`);
    }

    return new Response(upstreamResp.body, {
        status: upstreamResp.status,
        statusText: upstreamResp.statusText,
        headers: outHeaders,
    });
}
