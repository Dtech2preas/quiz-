/**
 * D-TECH Question Generation API — Cloudflare Worker Gateway (v1 Open Mode)
 *
 * Role:
 *   1. Gives consumers a clean, permanent edge URL (https://qapi.dtech-services.co.za)
 *      in front of your Google Cloud Run backend.
 *   2. Handles CORS preflight and response headers automatically.
 *   3. Edge-caches GET /v1/catalog (600s) so catalog lookups cost 0 Cloud Run requests.
 *   4. Validates /v1/questions inputs at the edge before waking Google Cloud Run.
 *
 * Configuration in Cloudflare Dashboard:
 *   - Worker Settings -> Variables -> Environment Variables:
 *       CLOUD_RUN_URL = "https://your-service-xxxxxx-uc.a.run.app"
 *   (Or replace DEFAULT_CLOUD_RUN_URL directly below if pasting into Quick Edit.)
 */

const DEFAULT_CLOUD_RUN_URL = 'https://REPLACE_WITH_YOUR_CLOUD_RUN_URL.run.app';
const CATALOG_CACHE_TTL_SECONDS = 600;
const MAX_COUNT = 500;
const VALID_DIFFICULTIES = new Set(['easy', 'medium', 'middle', 'med', 'hard', 'mixed', 'all']);
const VALID_MODES = new Set(['mcq', 'exam']);
const VALID_DIAGRAMS = new Set(['config', 'svg', 'none']);

const CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization, X-API-Key',
    'Access-Control-Expose-Headers': 'X-DTech-Gateway, X-DTech-Cache',
};

function jsonResponse(body, status = 200, extraHeaders = {}) {
    return new Response(JSON.stringify(body, null, 2), {
        status,
        headers: {
            'Content-Type': 'application/json; charset=utf-8',
            'X-DTech-Gateway': 'cloudflare-v1',
            ...CORS_HEADERS,
            ...extraHeaders,
        },
    });
}

function getUpstreamBase(env) {
    const raw = (env && env.CLOUD_RUN_URL) ? String(env.CLOUD_RUN_URL).trim() : DEFAULT_CLOUD_RUN_URL;
    return raw.replace(/\/+$/, '');
}

function isUpstreamConfigured(baseUrl) {
    return Boolean(baseUrl) && !baseUrl.includes('REPLACE_WITH_YOUR_CLOUD_RUN_URL');
}

function validateQuestionParams(params) {
    const grade = params.grade;
    const subject = params.subject;
    if (!grade || !subject) {
        return "Both 'grade' and 'subject' are required.";
    }

    if (params.count !== undefined && params.count !== null && params.count !== '') {
        const parsedCount = Number(params.count);
        if (!Number.isInteger(parsedCount) || parsedCount < 1 || parsedCount > MAX_COUNT) {
            return `'count' must be an integer between 1 and ${MAX_COUNT}.`;
        }
    }

    if (params.difficulty && !VALID_DIFFICULTIES.has(String(params.difficulty).trim().toLowerCase())) {
        return `Invalid 'difficulty'. Use easy, medium (or middle), hard, or mixed.`;
    }

    if (params.mode && !VALID_MODES.has(String(params.mode).trim().toLowerCase())) {
        return `Invalid 'mode'. Use mcq or exam.`;
    }

    if (params.diagrams && !VALID_DIAGRAMS.has(String(params.diagrams).trim().toLowerCase())) {
        return `Invalid 'diagrams'. Use config, svg, or none.`;
    }

    return null;
}

export default {
    async fetch(request, env, ctx) {
        if (request.method === 'OPTIONS') {
            return new Response(null, { status: 204, headers: CORS_HEADERS });
        }

        const url = new URL(request.url);
        const path = url.pathname;
        const upstreamBase = getUpstreamBase(env);

        // Edge root metadata endpoint (does not wake Cloud Run)
        if ((path === '/' || path === '') && request.method === 'GET') {
            return jsonResponse({
                service: 'D-TECH CAPS Question API Gateway',
                gateway_version: '1.0.0',
                auth_mode: 'open-v1 (disabled for testing)',
                upstream_configured: isUpstreamConfigured(upstreamBase),
                endpoints: [
                    'GET /health',
                    'GET /v1/catalog',
                    'GET /v1/questions?grade=12&subject=mathematics&topic=calculus&difficulty=hard&count=20',
                    'POST /v1/questions',
                ],
            });
        }

        if (!isUpstreamConfigured(upstreamBase)) {
            return jsonResponse(
                {
                    error: 'Gateway upstream is not configured yet.',
                    instructions: 'Set CLOUD_RUN_URL in Cloudflare Worker Variables or update DEFAULT_CLOUD_RUN_URL in worker.js.',
                },
                503
            );
        }

        // =========================================================================
        // V2 AUTH, RATE-LIMITING & QUOTA HOOKS (DISABLED IN V1)
        // When ready to charge developers/schools:
        //   1. Require `const apiKey = request.headers.get('X-API-Key');`
        //   2. Look up plan + monthly quota in `env.API_KEYS_KV`
        //   3. Reject missing/over-quota keys with 401 / 429 BEFORE calling Cloud Run
        //   4. Pass `headers.set('X-Gateway-Secret', env.GATEWAY_SECRET)` to Cloud Run
        // =========================================================================

        // Edge-cached GET /v1/catalog
        if (path === '/v1/catalog' && request.method === 'GET') {
            const cache = caches.default;
            const cacheKey = new Request(url.toString(), { method: 'GET' });
            const cachedResp = await cache.match(cacheKey);
            if (cachedResp) {
                const hitHeaders = new Headers(cachedResp.headers);
                Object.entries(CORS_HEADERS).forEach(([k, v]) => hitHeaders.set(k, v));
                hitHeaders.set('X-DTech-Gateway', 'cloudflare-v1');
                hitHeaders.set('X-DTech-Cache', 'HIT');
                return new Response(cachedResp.body, {
                    status: cachedResp.status,
                    headers: hitHeaders,
                });
            }

            const upstreamResp = await fetch(`${upstreamBase}${path}${url.search}`, {
                method: 'GET',
                headers: { Accept: 'application/json' },
            });
            const bodyText = await upstreamResp.text();
            const headers = {
                'Content-Type': upstreamResp.headers.get('Content-Type') || 'application/json; charset=utf-8',
                'Cache-Control': upstreamResp.ok ? `public, max-age=${CATALOG_CACHE_TTL_SECONDS}` : 'no-store',
                'X-DTech-Gateway': 'cloudflare-v1',
                'X-DTech-Cache': 'MISS',
                ...CORS_HEADERS,
            };
            const respToReturn = new Response(bodyText, { status: upstreamResp.status, headers });
            if (upstreamResp.ok && ctx && typeof ctx.waitUntil === 'function') {
                ctx.waitUntil(cache.put(cacheKey, respToReturn.clone()));
            }
            return respToReturn;
        }

        // Edge input validation on /v1/questions before forwarding to Cloud Run
        let forwardBody = null;
        if (path === '/v1/questions') {
            if (request.method === 'GET') {
                const params = Object.fromEntries(url.searchParams.entries());
                const errMsg = validateQuestionParams(params);
                if (errMsg) {
                    return jsonResponse({ error: errMsg }, 400);
                }
            } else if (request.method === 'POST') {
                const rawBody = await request.text();
                let parsed;
                try {
                    parsed = JSON.parse(rawBody || '{}');
                } catch (_) {
                    return jsonResponse({ error: 'Invalid JSON body.' }, 400);
                }
                if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
                    return jsonResponse({ error: 'Request body must be a JSON object.' }, 400);
                }
                const errMsg = validateQuestionParams(parsed);
                if (errMsg) {
                    return jsonResponse({ error: errMsg }, 400);
                }
                forwardBody = rawBody;
            } else {
                return jsonResponse({ error: `Method ${request.method} not allowed.` }, 405);
            }
        } else if (path === '/health' && request.method === 'GET') {
            // Allowed pass-through
        } else {
            return jsonResponse({ error: `Unknown route '${path}'.` }, 404);
        }

        // Proxy valid request to Google Cloud Run
        const forwardHeaders = new Headers({
            Accept: 'application/json',
        });
        if (forwardBody !== null) {
            forwardHeaders.set('Content-Type', 'application/json');
        }
        // In v2: forwardHeaders.set('X-Gateway-Secret', env.GATEWAY_SECRET);

        try {
            const upstreamResp = await fetch(`${upstreamBase}${path}${url.search}`, {
                method: request.method,
                headers: forwardHeaders,
                body: forwardBody,
            });
            const outHeaders = new Headers(upstreamResp.headers);
            Object.entries(CORS_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
            outHeaders.set('X-DTech-Gateway', 'cloudflare-v1');
            outHeaders.set('X-DTech-Cache', 'BYPASS');

            return new Response(upstreamResp.body, {
                status: upstreamResp.status,
                headers: outHeaders,
            });
        } catch (err) {
            return jsonResponse(
                { error: `Failed to reach question engine upstream: ${err.message}` },
                502
            );
        }
    },

    async scheduled(event, env, ctx) {
        const upstreamBase = getUpstreamBase(env);
        if (!isUpstreamConfigured(upstreamBase)) {
            return;
        }
        ctx.waitUntil(
            fetch(`${upstreamBase}/health`, {
                method: 'GET',
                headers: { Accept: 'application/json', 'User-Agent': 'DTech-KeepWarm-Cron/1.0' },
            }).catch(() => {})
        );
    },
};
