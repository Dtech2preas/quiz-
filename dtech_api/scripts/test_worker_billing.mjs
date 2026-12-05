import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import worker, {
    RateLimiterDO,
    PLAN_TIERS,
    CREDIT_PACKS,
    PAYG_PRICING,
    getIsoWeekKey,
    calculatePaygCost,
} from '../gateway/worker.js';

let DatabaseSync = null;
if (process.env.FORCE_FALLBACK_SQL !== '1') {
    try {
        ({ DatabaseSync } = await import('node:sqlite'));
    } catch (_) {
        DatabaseSync = null;
    }
}

class FallbackSqlEngine {
    constructor() {
        this.rpmWindows = new Map();
        this.monthlyQuota = new Map();
        this.adminLockout = null;
        this.creditWallet = null;
        this.claimState = null;
    }

    exec(sql, ...params) {
        const s = sql.replace(/\s+/g, ' ').trim();
        if (s.startsWith('CREATE TABLE')) {
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM rpm_windows WHERE minute_key != ?')) {
            const keep = params[0];
            for (const k of [...this.rpmWindows.keys()]) {
                if (k !== keep) this.rpmWindows.delete(k);
            }
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT count FROM rpm_windows WHERE minute_key = ?')) {
            const val = this.rpmWindows.get(params[0]);
            return { toArray: () => (val === undefined ? [] : [{ count: val }]) };
        }
        if (s.startsWith('INSERT INTO rpm_windows')) {
            this.rpmWindows.set(params[0], Number(params[1]));
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM rpm_windows')) {
            this.rpmWindows.clear();
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT used FROM monthly_quota WHERE month_key = ?')) {
            const val = this.monthlyQuota.get(params[0]);
            return { toArray: () => (val === undefined ? [] : [{ used: val }]) };
        }
        if (s.startsWith('INSERT INTO monthly_quota')) {
            this.monthlyQuota.set(params[0], Number(params[1]));
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM monthly_quota WHERE month_key = ?')) {
            this.monthlyQuota.delete(params[0]);
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM monthly_quota')) {
            this.monthlyQuota.clear();
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT balance, lifetime_added, lifetime_used, updated_at FROM credit_wallet')) {
            return { toArray: () => (this.creditWallet ? [this.creditWallet] : []) };
        }
        if (s.startsWith('INSERT INTO credit_wallet')) {
            this.creditWallet = {
                balance: Number(params[0]),
                lifetime_added: Number(params[1]),
                lifetime_used: Number(params[2]),
                updated_at: params[3],
            };
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM credit_wallet')) {
            this.creditWallet = null;
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT fails, unlock_at FROM admin_lockout')) {
            return { toArray: () => (this.adminLockout ? [this.adminLockout] : []) };
        }
        if (s.startsWith('INSERT INTO admin_lockout')) {
            this.adminLockout = { fails: Number(params[0]), unlock_at: Number(params[1]) };
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM admin_lockout')) {
            this.adminLockout = null;
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT claimed, pin_fails FROM claim_state')) {
            return { toArray: () => (this.claimState ? [this.claimState] : []) };
        }
        if (s.startsWith('SELECT claimed FROM claim_state')) {
            return { toArray: () => (this.claimState ? [{ claimed: this.claimState.claimed }] : []) };
        }
        if (s.startsWith('INSERT INTO claim_state (id, claimed, pin_fails) VALUES (1, 1, 0)')) {
            this.claimState = { claimed: 1, pin_fails: this.claimState ? this.claimState.pin_fails : 0 };
            return { toArray: () => [] };
        }
        if (s.startsWith('INSERT INTO claim_state')) {
            this.claimState = { claimed: Number(params[0]), pin_fails: Number(params[1]) };
            return { toArray: () => [] };
        }
        throw new Error(`FallbackSqlEngine unsupported SQL: ${s}`);
    }
}

function createDoSqlAdapter() {
    if (!DatabaseSync) {
        return new FallbackSqlEngine();
    }
    const db = new DatabaseSync(':memory:');
    return {
        exec(sql, ...params) {
            const trimmed = sql.trim();
            if (params.length === 0) {
                if (/^SELECT\b/i.test(trimmed)) {
                    const rows = db.prepare(trimmed).all();
                    return { toArray: () => rows };
                }
                db.exec(trimmed);
                return { toArray: () => [] };
            }
            const stmt = db.prepare(trimmed);
            if (/^SELECT\b/i.test(trimmed)) {
                const rows = stmt.all(...params);
                return { toArray: () => rows };
            }
            stmt.run(...params);
            return { toArray: () => [] };
        },
    };
}

class MockKV {
    constructor() {
        this.map = new Map();
        this.meta = new Map();
    }
    async get(key, opts) {
        if (!this.map.has(key)) return null;
        const val = this.map.get(key);
        if (opts && opts.type === 'json') {
            return JSON.parse(val);
        }
        return val;
    }
    async put(key, value, opts) {
        this.map.set(key, String(value));
        this.meta.set(key, opts || {});
    }
    async delete(key) {
        this.map.delete(key);
        this.meta.delete(key);
    }
    async list({ prefix = '' } = {}) {
        const keys = [];
        for (const k of this.map.keys()) {
            if (!prefix || k.startsWith(prefix)) keys.push({ name: k });
        }
        return { keys, list_complete: true };
    }
}

function createMockEnv() {
    const kv = new MockKV();
    const doInstances = new Map();
    const env = {
        API_KEYS_KV: kv,
        ADMIN_SECRET: 'test-admin-secret-xyz',
        GATEWAY_SECRET: 'test-gw-secret-xyz',
        CLOUD_RUN_URL: 'https://mock-upstream.internal',
        ALLOWED_ORIGINS: 'https://quiz-api.dtech-services.co.za',
        ADMIN_ALLOWED_ORIGINS: 'https://quiz-api.dtech-services.co.za',
        RATE_LIMITER: {
            idFromName(name) {
                return name;
            },
            get(id) {
                if (!doInstances.has(id)) {
                    const sql = createDoSqlAdapter();
                    const instance = new RateLimiterDO({ storage: { sql } }, env);
                    doInstances.set(id, {
                        fetch(input, init) {
                            const req = input instanceof Request ? input : new Request(input, init);
                            return instance.fetch(req);
                        },
                    });
                }
                return doInstances.get(id);
            },
        },
    };
    return env;
}

const ADMIN_HDRS = {
    'X-Admin-Secret': 'test-admin-secret-xyz',
    'Content-Type': 'application/json',
};

let upstreamHandler = async (url, init) => {
    const u = new URL(url);
    const count = Number(u.searchParams.get('count') || 20);
    return new Response(
        JSON.stringify({ meta: { count }, questions: Array.from({ length: count }, (_, i) => ({ id: i })) }),
        { status: 200, headers: { 'Content-Type': 'application/json' } }
    );
};

const originalFetch = globalThis.fetch;
globalThis.fetch = async (resource, init = {}) => {
    const urlStr = typeof resource === 'string' ? resource : resource.url;
    if (urlStr.startsWith('https://mock-upstream.internal')) {
        return upstreamHandler(urlStr, init);
    }
    return originalFetch(resource, init);
};

async function callWorker(env, path, { method = 'GET', headers = {}, body = null } = {}) {
    const req = new Request(`https://qapi.dtech-services.co.za${path}`, {
        method,
        headers,
        body: body ? (typeof body === 'string' ? body : JSON.stringify(body)) : undefined,
    });
    const ctx = { waitUntil: () => {} };
    const resp = await worker.fetch(req, env, ctx);
    const text = await resp.text();
    let json = null;
    try { json = JSON.parse(text); } catch (_) {}
    return { status: resp.status, headers: resp.headers, json, text };
}

function sha256Hex(v) {
    return crypto.createHash('sha256').update(String(v)).digest('hex');
}

const env = createMockEnv();
console.log(`Using SQL backend: ${DatabaseSync ? 'node:sqlite' : 'FallbackSqlEngine'}`);

// Check static pricing exports
assert.equal(PLAN_TIERS.weekly.billing_mode, 'weekly');
assert.equal(PLAN_TIERS.credits.billing_mode, 'credits');
assert.equal(PLAN_TIERS.payg.billing_mode, 'payg');
assert.equal(CREDIT_PACKS.starter.credits, 2500);
assert.equal(PAYG_PRICING.tier1_rate_zar, 0.08);
assert.match(getIsoWeekKey(new Date('2026-12-04T12:00:00Z')), /^\d{4}-W\d{2}$/);
assert.equal(calculatePaygCost(10000).estimated_zar, 800);
assert.equal(calculatePaygCost(30000).estimated_zar, 2250);

// 1. Legacy KV key backwards-compatibility (no billing_mode / custom_quota / credits_mirror)
{
    const legacyKey = 'dtech_live_0000000000000000000000000000legacy';
    const legacyHash = sha256Hex(legacyKey);
    await env.API_KEYS_KV.put(`key:${legacyHash}`, JSON.stringify({
        key_hash: legacyHash,
        key_prefix: 'dtech_live_0000...',
        owner_name: 'Legacy School',
        plan: 'free',
        custom_monthly_quota: 15,
        active: true,
        created_at: '2026-11-01T00:00:00Z',
    }));

    const r1 = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', {
        headers: { 'X-API-Key': legacyKey },
    });
    assert.equal(r1.status, 200);
    assert.equal(r1.headers.get('X-Plan'), 'free');
    assert.equal(r1.headers.get('X-Billing-Mode'), 'monthly');
    assert.equal(r1.headers.get('X-Quota-Used'), '10');
    assert.equal(r1.headers.get('X-Quota-Remaining'), '5');

    const r2 = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', {
        headers: { 'X-API-Key': legacyKey },
    });
    assert.equal(r2.status, 429);
    assert.equal(r2.json.error_code, 'quota_exceeded');
    console.log('[PASS] 1. Legacy KV key compatibility');
}

// 2. Monthly subscription: normal consume, partial count reconcile, upstream 500 & 504 full refund
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Monthly App', plan: 'indie', custom_quota: 50 },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;

    // Normal 20
    let r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=20', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Quota-Used'), '20');
    assert.equal(r.headers.get('X-Quota-Remaining'), '30');

    // Partial return: requested 20, upstream returns 12
    upstreamHandler = async () => new Response(JSON.stringify({ meta: { count: 12 }, questions: [] }), { status: 200 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=20', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Quota-Used'), '32');
    assert.equal(r.headers.get('X-Quota-Remaining'), '18');

    // Upstream 500 -> full refund
    upstreamHandler = async () => new Response(JSON.stringify({ detail: 'boom' }), { status: 500 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 500);

    // Upstream 504 timeout -> full refund
    upstreamHandler = async () => {
        const err = new Error('Aborted');
        err.name = 'AbortError';
        throw err;
    };
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 504);
    assert.equal(r.json.error_code, 'gateway_timeout');

    // Check /v1/usage still 32 used / 18 remaining
    const u = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key } });
    assert.equal(u.status, 200);
    assert.equal(u.json.used, 32);
    assert.equal(u.json.remaining, 18);

    // Restore default upstream handler
    upstreamHandler = async (url) => {
        const count = Number(new URL(url).searchParams.get('count') || 20);
        return new Response(JSON.stringify({ meta: { count }, questions: [] }), { status: 200 });
    };
    console.log('[PASS] 2. Monthly consume, partial reconcile, 500/504 full refund');
}

// 3. Monthly subscription with credit wallet overage rollover & split refund
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Overage School', plan: 'indie', custom_quota: 10, initial_credits: 25, allow_credit_overage: true },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;
    assert.equal(created.json.credits_balance, 25);

    // Request 18: uses 10 monthly quota + 8 credits
    let r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=18', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Quota-Used'), '10');
    assert.equal(r.headers.get('X-Quota-Remaining'), '0');
    assert.equal(r.headers.get('X-Credits-Charged'), '8');
    assert.equal(r.headers.get('X-Credits-Balance'), '17');

    // Next request 10 with partial return of 4: reserves 0 quota + 10 credits, refunds 6 credits on shortfall
    upstreamHandler = async () => new Response(JSON.stringify({ meta: { count: 4 }, questions: [] }), { status: 200 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Credits-Charged'), '4');
    assert.equal(r.headers.get('X-Credits-Balance'), '13');

    // Request 10 on upstream failure -> full credit refund back to 13
    upstreamHandler = async () => new Response('err', { status: 502 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 502);

    const u = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key } });
    assert.equal(u.json.credits_balance, 13);
    assert.equal(u.json.credits_lifetime_used, 12);

    upstreamHandler = async (url) => {
        const count = Number(new URL(url).searchParams.get('count') || 20);
        return new Response(JSON.stringify({ meta: { count }, questions: [] }), { status: 200 });
    };
    console.log('[PASS] 3. Monthly credit overage rollover & split refund');
}

// 4. Weekly pass (ISO week YYYY-Www)
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Bootcamp Week', plan: 'weekly' },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;
    assert.equal(created.json.billing_mode, 'weekly');
    assert.equal(created.json.period_quota, 3000);

    const expectedWeek = getIsoWeekKey();
    const r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=100', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Billing-Mode'), 'weekly');
    assert.equal(r.headers.get('X-Quota-Period'), expectedWeek);
    assert.equal(r.headers.get('X-Quota-Limit'), '3000');
    assert.equal(r.headers.get('X-Quota-Remaining'), '2900');

    // Test limit enforcement by updating custom_quota to 120 and requesting 30
    await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: created.json.key_hash, custom_quota: 120 },
    });
    const blocked = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=30', { headers: { 'X-API-Key': key } });
    assert.equal(blocked.status, 429);
    assert.equal(blocked.json.error_code, 'quota_exceeded');
    assert.equal(blocked.json.period, expectedWeek);
    console.log('[PASS] 4. Weekly pass (YYYY-Www) enforcement');
}

// 5. Prepaid credits plan + insufficient_credits + pack top-up + custom delta
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Credits NGO', plan: 'credits', initial_credits: 15 },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;
    const keyHash = created.json.key_hash;

    let r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Billing-Mode'), 'credits');
    assert.equal(r.headers.get('X-Quota-Period'), 'credits');
    assert.equal(r.headers.get('X-Credits-Charged'), '10');
    assert.equal(r.headers.get('X-Credits-Balance'), '5');
    assert.equal(r.headers.get('X-Quota-Remaining'), '5');

    // Request 10 with only 5 left -> 429 insufficient_credits
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 429);
    assert.equal(r.json.error_code, 'insufficient_credits');

    // Top-up via starter pack (+2500 -> 2505)
    let topup = await callWorker(env, '/v1/admin/keys/credits', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: keyHash, pack: 'starter', note: 'EFT #991' },
    });
    assert.equal(topup.status, 200);
    assert.equal(topup.json.credits_balance, 2505);

    // Custom delta (+45 -> 2550)
    topup = await callWorker(env, '/v1/admin/keys/credits', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: keyHash, delta: 45, mode: 'add' },
    });
    assert.equal(topup.status, 200);
    assert.equal(topup.json.credits_balance, 2550);

    // Upstream failure refunds all 20 credits
    upstreamHandler = async () => new Response('fail', { status: 503 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=20', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 503);
    const usage = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key } });
    assert.equal(usage.json.credits_balance, 2550);

    upstreamHandler = async (url) => {
        const count = Number(new URL(url).searchParams.get('count') || 20);
        return new Response(JSON.stringify({ meta: { count }, questions: [] }), { status: 200 });
    };
    console.log('[PASS] 5. Prepaid credits, pack top-up & refunds');
}

// 6. Pay-As-You-Go (PAYG) metering, tiered cost & safety cap
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'PAYG Partner', plan: 'payg' },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;
    const keyHash = created.json.key_hash;

    const r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=100', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Billing-Mode'), 'payg');
    assert.equal(r.headers.get('X-Quota-Limit'), '-1');
    assert.equal(r.headers.get('X-Quota-Used'), '100');
    assert.equal(r.headers.get('X-Quota-Remaining'), '-1');

    const usage = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key } });
    assert.equal(usage.json.billing_mode, 'payg');
    assert.equal(usage.json.payg.estimated_zar, 8); // 100 * 0.08 = R8.00

    // Set safety cap = 120 and try requesting 30 -> 429 payg_cap_exceeded
    await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: keyHash, custom_quota: 120 },
    });
    const blocked = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=30', { headers: { 'X-API-Key': key } });
    assert.equal(blocked.status, 429);
    assert.equal(blocked.json.error_code, 'payg_cap_exceeded');
    console.log('[PASS] 6. PAYG metering, cost math & safety cap');
}

// 7. Admin reset_usage preserves credits, DELETE wipes both usage & credits
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Reset Check', plan: 'indie', initial_credits: 500 },
    });
    const key = created.json.api_key;
    const keyHash = created.json.key_hash;

    await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=25', { headers: { 'X-API-Key': key } });
    const resetResp = await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: keyHash, reset_usage: true },
    });
    assert.equal(resetResp.status, 200);
    assert.equal(resetResp.json.used, 0);
    assert.equal(resetResp.json.credits_balance, 500); // Preserved!

    // Delete key -> wipes DO usage + credits
    const delResp = await callWorker(env, `/v1/admin/keys?key_hash=${encodeURIComponent(keyHash)}`, {
        method: 'DELETE',
        headers: ADMIN_HDRS,
    });
    assert.equal(delResp.status, 200);
    assert.equal(delResp.json.deleted, true);

    const doState = await (await env.RATE_LIMITER.get(`key:${keyHash}`).fetch('https://do/usage?period_key=2026-12')).json();
    assert.equal(doState.credits_balance, 0);
    assert.equal(doState.used, 0);
    console.log('[PASS] 7. Admin reset preserves credits; DELETE wipes all state');
}

// 8. Free Sandbox 48h auto-expiry, KV expirationTtl purge, and safe upgrade to paid
{
    assert.equal(PLAN_TIERS.free.ttl_days, 2);
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Free Sandbox Trial', plan: 'free' },
    });
    assert.equal(created.status, 201);
    assert.equal(created.json.auto_expires, true);
    assert.ok(created.json.expires_at);
    const expDeltaMs = Date.parse(created.json.expires_at) - Date.now();
    assert.ok(expDeltaMs > 47 * 3600 * 1000 && expDeltaMs <= 48 * 3600 * 1000 + 5000);

    const kvMetaFree = env.API_KEYS_KV.meta.get(`key:${created.json.key_hash}`);
    assert.ok(kvMetaFree && kvMetaFree.expirationTtl >= 172700 && kvMetaFree.expirationTtl <= 172800);

    // Upgrade from free -> indie: clears auto-expiry and removes KV expirationTtl
    const upgraded = await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: created.json.key_hash, plan: 'indie' },
    });
    assert.equal(upgraded.status, 200);
    assert.equal(upgraded.json.plan, 'indie');
    assert.equal(upgraded.json.expires_at, null);
    assert.equal(upgraded.json.auto_expires, false);
    const kvMetaPaid = env.API_KEYS_KV.meta.get(`key:${created.json.key_hash}`);
    assert.equal(kvMetaPaid.expirationTtl, undefined);

    // Expired free key is rejected with 403 key_expired
    const expiredFree = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Expired Trial', plan: 'free', expires_at: '2020-01-01T00:00:00Z' },
    });
    assert.equal(expiredFree.status, 201);
    const expReq = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=5', {
        headers: { 'X-API-Key': expiredFree.json.api_key },
    });
    assert.equal(expReq.status, 403);
    assert.equal(expReq.json.error_code, 'key_expired');
    console.log('[PASS] 8. Free key 48h auto-expiry, KV TTL, safe upgrade & 403 expiration');
}

// 9. Account IDs (DT-XXXXXX) & Encrypted Burn-After-Reading Claim Links (with & without PIN)
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Claim Buyer', plan: 'indie' },
    });
    assert.equal(created.status, 201);
    assert.match(created.json.account_id, /^DT-[2-9A-HJ-NP-Z]{6}$/);
    assert.ok(created.json.claim_url && created.json.claim_url.includes('?t='));
    assert.equal(created.json.claim_pin, null);

    const token = new URL(created.json.claim_url).searchParams.get('t');
    const claimHash = sha256Hex(token);
    const kvRaw = await env.API_KEYS_KV.get(`claim:${claimHash}`);
    assert.ok(kvRaw);
    assert.equal(kvRaw.includes(created.json.api_key), false); // never plaintext in KV!
    assert.equal(env.API_KEYS_KV.meta.get(`claim:${claimHash}`).expirationTtl, 172800);

    // /v1/claim/info previews without burning
    const info1 = await callWorker(env, '/v1/claim/info', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token },
    });
    assert.equal(info1.status, 200);
    assert.equal(info1.json.account_id, created.json.account_id);
    assert.equal(info1.json.api_key, undefined);
    assert.equal(info1.json.requires_pin, false);

    // /v1/claim decrypts and burns
    const claim1 = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token },
    });
    assert.equal(claim1.status, 200);
    assert.equal(claim1.json.api_key, created.json.api_key);
    assert.equal(claim1.json.account_id, created.json.account_id);

    // Second claim attempt fails cleanly (404)
    const claim2 = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token },
    });
    assert.equal(claim2.status, 404);
    assert.equal(claim2.json.error_code, 'claim_not_found_or_used');

    // /v1/usage exposes account_id
    const usage = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': claim1.json.api_key } });
    assert.equal(usage.status, 200);
    assert.equal(usage.json.account_id, created.json.account_id);

    // PIN-protected claim link: wrong PIN fails 403, correct PIN succeeds
    const pinCreated = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'PIN Buyer', plan: 'school', require_claim_pin: true },
    });
    assert.match(pinCreated.json.claim_pin, /^\d{6}$/);
    const pinToken = new URL(pinCreated.json.claim_url).searchParams.get('t');

    const badPin = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token: pinToken, pin: '000000' === pinCreated.json.claim_pin ? '111111' : '000000' },
    });
    assert.equal(badPin.status, 403);
    assert.equal(badPin.json.error_code, 'invalid_claim_pin');

    const okPin = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token: pinToken, pin: pinCreated.json.claim_pin },
    });
    assert.equal(okPin.status, 200);
    assert.equal(okPin.json.api_key, pinCreated.json.api_key);

    // 5 wrong PIN attempts lock & destroy claim link
    const lockCreated = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Brute Check', plan: 'indie', require_claim_pin: true },
    });
    const lockTok = new URL(lockCreated.json.claim_url).searchParams.get('t');
    const wrongPin = lockCreated.json.claim_pin === '999999' ? '888888' : '999999';
    for (let i = 0; i < 4; i++) {
        const res = await callWorker(env, '/v1/claim', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: { token: lockTok, pin: wrongPin },
        });
        assert.equal(res.status, 403);
        assert.equal(res.json.error_code, 'invalid_claim_pin');
    }
    const lockedRes = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token: lockTok, pin: wrongPin },
    });
    assert.equal(lockedRes.status, 403);
    assert.equal(lockedRes.json.error_code, 'claim_locked');

    // Even valid PIN now fails 404 (link destroyed)
    const afterLock = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token: lockTok, pin: lockCreated.json.claim_pin },
    });
    assert.equal(afterLock.status, 404);
    console.log('[PASS] 9. Account IDs, AES-GCM claim links, single-use burn & PIN lockout');
}

// 10. Strict Origin-locked Instant Live Demo (/v1/demo & /v1/demo/catalog)
{
    const portalOrigin = 'https://quiz-api.dtech-services.co.za';

    // Missing Origin -> 403 demo_origin_required
    let r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=3');
    assert.equal(r.status, 403);
    assert.equal(r.json.error_code, 'demo_origin_required');

    // Foreign Origin -> 403 forbidden_origin
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=3', {
        headers: { Origin: 'https://evil.example' },
    });
    assert.equal(r.status, 403);
    assert.equal(r.json.error_code, 'forbidden_origin');

    // Valid Origin -> /v1/demo/catalog succeeds (costs 0 question quota)
    upstreamHandler = async (url) => {
        if (url.includes('/v1/catalog')) {
            return new Response(JSON.stringify({ total_topics: 108, grades: { '12': { label: 'Grade 12', subjects: {} } } }), { status: 200 });
        }
        const count = Number(new URL(url).searchParams.get('count') || 3);
        return new Response(JSON.stringify({ meta: { count }, questions: Array.from({ length: count }, (_, i) => ({ id: i })) }), { status: 200 });
    };

    const ip1 = { Origin: portalOrigin, 'CF-Connecting-IP': '198.51.100.1' };
    r = await callWorker(env, '/v1/demo/catalog', { headers: ip1 });
    assert.equal(r.status, 200);
    assert.equal(r.json.total_topics, 108);

    // Count > 5 -> 400 demo_count_limit_exceeded
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=10', { headers: ip1 });
    assert.equal(r.status, 400);
    assert.equal(r.json.error_code, 'demo_count_limit_exceeded');

    // Valid demo call (count=3) -> 200, X-Plan=demo, X-Quota-Limit=30, X-Quota-Remaining=27
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&topic=calculus&count=3&diagrams=svg', { headers: ip1 });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Plan'), 'demo');
    assert.equal(r.headers.get('X-Billing-Mode'), 'demo');
    assert.equal(r.headers.get('X-Quota-Limit'), '30');
    assert.equal(r.headers.get('X-Quota-Used'), '3');
    assert.equal(r.headers.get('X-Quota-Remaining'), '27');

    // Upstream 500 refunds daily demo quota cleanly
    upstreamHandler = async () => new Response('fail', { status: 500 });
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=4', { headers: ip1 });
    assert.equal(r.status, 500);

    upstreamHandler = async (url) => {
        const count = Number(new URL(url).searchParams.get('count') || 3);
        return new Response(JSON.stringify({ meta: { count }, questions: [] }), { status: 200 });
    };
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=2', { headers: ip1 });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Quota-Used'), '5'); // 3 + 2 (failed 4 was refunded!)

    // RPM burst limit (5 calls/min) on distinct IP
    const ip2 = { Origin: portalOrigin, 'CF-Connecting-IP': '198.51.100.2' };
    for (let i = 0; i < 5; i++) {
        const okRes = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=1', { headers: ip2 });
        assert.equal(okRes.status, 200);
    }
    const burstBlocked = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=1', { headers: ip2 });
    assert.equal(burstBlocked.status, 429);
    assert.equal(burstBlocked.json.error_code, 'rate_limited');

    // Daily 30 Qs/day limit -> 429 demo_quota_exceeded
    const ip3Str = '198.51.100.3';
    const ip3Hash = sha256Hex(ip3Str);
    const todayKey = new Date().toISOString().slice(0, 10);
    await env.RATE_LIMITER.get(`demo_ip:${ip3Hash}`).fetch('https://do/consume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            minute_key: '199901010000',
            rpm: 5,
            billing_mode: 'monthly',
            period_key: todayKey,
            period_quota: 30,
            requested_count: 28,
            allow_credit_overage: false,
        }),
    });
    const dailyBlocked = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=5', {
        headers: { Origin: portalOrigin, 'CF-Connecting-IP': ip3Str },
    });
    assert.equal(dailyBlocked.status, 429);
    assert.equal(dailyBlocked.json.error_code, 'demo_quota_exceeded');
    console.log('[PASS] 10. Strict Origin-locked /v1/demo, RPM & 30/day quota');
}

console.log('\nAll 10 worker billing & demo test suites PASSED!');
