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

async function proxyToFirebaseAuth(request) {
    const url = new URL(request.url);
    const targetUrl = new URL(url.pathname + url.search, FIREBASE_AUTH_ORIGIN);

    const reqHeaders = new Headers(request.headers);
    for (const h of STRIP_REQ_HEADERS) {
        reqHeaders.delete(h);
    }

    const method = String(request.method || 'GET').toUpperCase();
    const upstreamResp = await fetch(targetUrl.toString(), {
        method,
        headers: reqHeaders,
        body: method === 'GET' || method === 'HEAD' ? undefined : request.body,
        redirect: 'manual',
    });

    const outHeaders = new Headers(upstreamResp.headers);
    const loc = outHeaders.get('Location');
    if (loc && loc.startsWith(`${FIREBASE_AUTH_ORIGIN}/`)) {
        outHeaders.set('Location', `${url.origin}${loc.slice(FIREBASE_AUTH_ORIGIN.length)}`);
    }
    outHeaders.set('X-DTech-Auth-Proxy', '1');

    return new Response(upstreamResp.body, {
        status: upstreamResp.status,
        statusText: upstreamResp.statusText,
        headers: outHeaders,
    });
}

export default {
    async fetch(request, env) {
        const url = new URL(request.url);
        if (url.pathname.startsWith('/__/auth/') || url.pathname.startsWith('/__/firebase/')) {
            try {
                return await proxyToFirebaseAuth(request);
            } catch (err) {
                return new Response(`Auth proxy error: ${err?.message || 'upstream_failed'}`, { status: 502 });
            }
        }
        return env.ASSETS.fetch(request);
    },
};
