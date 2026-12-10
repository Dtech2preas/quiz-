/**
 * D-TECH Question Generation API — Cloudflare Worker Gateway (Hardened)
 *
 * Security & Metering Architecture:
 *   - Strict origin-allowlist CORS (never wildcard '*' with credential/API-key headers)
 *   - Defensive HTTP security headers on every response (nosniff, DENY, no-referrer, HSTS, CSP)
 *   - Minimal root metadata on GET / (no internal flags, tier maps, or route enumeration)
 *   - Public health endpoint: GET/HEAD /health
 *   - Authenticated endpoints: GET /v1/catalog, GET /v1/usage, GET/POST /v1/questions
 *     (Authentication always executes BEFORE body parsing or parameter validation)
 *   - Constant-time SHA-256 secret & key-hash comparisons via Web Crypto timingSafeEqual fallback
 *   - Atomic SQLite Durable Object (RateLimiterDO) for burst-proof RPM limits, monthly quotas, and admin lockouts
 */

const DEFAULT_CLOUD_RUN_URL = 'https://REPLACE_WITH_YOUR_CLOUD_RUN_URL.run.app';
const CATALOG_CACHE_TTL_SECONDS = 600;
const ABSOLUTE_MAX_COUNT = 1000;
const MAX_POST_BODY_BYTES = 16384;
const UPSTREAM_HEALTH_TIMEOUT_MS = 8000;
const UPSTREAM_CATALOG_TIMEOUT_MS = 12000;
const UPSTREAM_QUESTIONS_TIMEOUT_MS = 55000;
const DEFAULT_ALLOWED_ORIGINS = ['https://quiz-api.dtech-services.co.za'];
const ADMIN_MAX_FAILURES = 5;
const ADMIN_LOCKOUT_SECONDS = 900;
const FREE_KEY_TTL_DAYS = 2;
const FREE_KEY_TTL_SECONDS = FREE_KEY_TTL_DAYS * 86400;
const CLAIM_TTL_SECONDS = 172800;
const CLAIM_PIN_MAX_FAILURES = 5;
const CLAIM_PORTAL_URL = 'https://quiz-api.dtech-services.co.za/claim';
const DEMO_MAX_COUNT = 5;
const DEMO_RPM = 5;
const DEMO_DAILY_QUOTA = 30;
const DEFAULT_FIREBASE_PROJECT_ID = 'dtech-api-5415b';
const FIREBASE_JWKS_URL = 'https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com';
const YOCO_CHECKOUTS_URL = 'https://payments.yoco.com/api/checkouts';
const RESEND_API_URL = 'https://api.resend.com/emails';
const DEFAULT_EMAIL_FROM = 'D-TECH CAPS API <noreply@dtech-services.co.za>';
const GOOGLE_IDENTITYTOOLKIT_SCOPE = 'https://www.googleapis.com/auth/cloud-platform https://www.googleapis.com/auth/identitytoolkit https://www.googleapis.com/auth/userinfo.email';
const YOCO_WEBHOOK_TOLERANCE_SECONDS = 300;
const CREDIT_VALIDITY_DAYS = 365;
const KEY_ROTATION_REAUTH_MAX_AGE_SECONDS = 300;
const KEY_ROTATION_COOLDOWN_SECONDS = 60;
const ACCOUNT_ID_ALPHABET = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';
const VALID_DIFFICULTIES = new Set(['easy', 'medium', 'middle', 'med', 'hard', 'mixed', 'all']);
const VALID_MODES = new Set(['mcq', 'exam']);
const VALID_DIAGRAMS = new Set(['config', 'svg', 'none']);

const SECURITY_HEADERS = {
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'Referrer-Policy': 'no-referrer',
    'Strict-Transport-Security': 'max-age=31536000; includeSubDomains; preload',
    'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
    'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'",
    'X-DTech-Gateway': 'dtech-api',
};

const NO_STORE_HEADERS = {
    'Cache-Control': 'no-store',
    Pragma: 'no-cache',
};

export const PURCHASABLE_PLANS = ['weekly', 'indie', 'indie_term', 'school', 'school_term', 'enterprise'];

export const PLAN_TIERS = {
    free: {
        label: 'Free Account',
        billing_mode: 'weekly',
        period_quota: 100,
        monthly_quota: 100,
        max_count: 20,
        rpm: 8,
        ttl_days: FREE_KEY_TTL_DAYS,
        duration_days: 7,
        price_zar: 0,
        price_usd: 0,
        rank: 0,
    },
    weekly: {
        label: 'Weekly Pass',
        billing_mode: 'weekly',
        period_quota: 3000,
        monthly_quota: 3000,
        max_count: 50,
        rpm: 30,
        duration_days: 7,
        price_zar: 49,
        price_usd: 2.75,
        rank: 1,
    },
    indie: {
        label: 'Indie / Tutor',
        billing_mode: 'monthly',
        period_quota: 25000,
        monthly_quota: 25000,
        max_count: 100,
        rpm: 60,
        duration_days: 30,
        price_zar: 149,
        price_usd: 8,
        rank: 2,
    },
    indie_term: {
        label: 'Indie Term Pass (90d)',
        billing_mode: 'monthly',
        period_quota: 25000,
        monthly_quota: 25000,
        max_count: 100,
        rpm: 60,
        duration_days: 90,
        price_zar: 399,
        price_usd: 22,
        rank: 2.5,
    },
    school: {
        label: 'School / Platform',
        billing_mode: 'monthly',
        period_quota: 200000,
        monthly_quota: 200000,
        max_count: 150,
        rpm: 120,
        duration_days: 30,
        price_zar: 799,
        price_usd: 43,
        rank: 3,
    },
    school_term: {
        label: 'School Term Pass (90d)',
        billing_mode: 'monthly',
        period_quota: 200000,
        monthly_quota: 200000,
        max_count: 150,
        rpm: 120,
        duration_days: 90,
        price_zar: 2199,
        price_usd: 118,
        rank: 3.5,
    },
    enterprise: {
        label: 'Enterprise',
        billing_mode: 'monthly',
        period_quota: 1000000,
        monthly_quota: 1000000,
        max_count: 250,
        rpm: 300,
        duration_days: 30,
        price_zar: 2499,
        price_usd: 135,
        rank: 4,
    },
    credits: {
        label: 'Prepaid Credits',
        billing_mode: 'credits',
        period_quota: 0,
        monthly_quota: 0,
        max_count: 150,
        rpm: 90,
        price_zar: null,
        price_usd: null,
        rank: 0,
    },
    payg: {
        label: 'Pay-As-You-Go (Invoiced)',
        billing_mode: 'payg',
        period_quota: -1,
        monthly_quota: -1,
        max_count: 200,
        rpm: 120,
        price_zar: null,
        price_usd: null,
        rank: 0,
    },
    unlimited: {
        label: 'Unlimited Internal',
        billing_mode: 'monthly',
        period_quota: -1,
        monthly_quota: -1,
        max_count: 1000,
        rpm: 600,
        price_zar: 0,
        price_usd: 0,
        rank: 99,
    },
};

export const CREDIT_PACKS = {
    micro: {
        label: 'Micro Pack',
        credits: 2000,
        price_zar: 39,
        price_usd: 2.25,
        per_q_zar: 0.0195,
    },
    starter: {
        label: 'Starter Pack',
        credits: 5000,
        price_zar: 79,
        price_usd: 4.5,
        per_q_zar: 0.0158,
    },
    builder: {
        label: 'Builder Pack',
        credits: 25000,
        price_zar: 249,
        price_usd: 13.5,
        per_q_zar: 0.01,
    },
    growth: {
        label: 'Growth Pack',
        credits: 100000,
        price_zar: 699,
        price_usd: 38,
        per_q_zar: 0.007,
    },
    bulk: {
        label: 'Bulk Pack',
        credits: 300000,
        price_zar: 1599,
        price_usd: 86,
        per_q_zar: 0.0053,
    },
};

export const PAYG_PRICING = {
    tier1_limit: 50000,
    tier1_rate_zar: 0.025,
    tier2_rate_zar: 0.015,
    tier1_rate_usd: 0.0014,
    tier2_rate_usd: 0.0008,
};

/**
 * SQLite-backed Durable Object providing strictly atomic RPM rate-limiting,
 * monthly/weekly quota reservation & reconciliation, prepaid credit wallets,
 * Pay-As-You-Go metering, and per-IP admin brute-force lockouts.
 */
export class RateLimiterDO {
    constructor(state, env) {
        this.state = state;
        this.env = env;
        this.sql = state.storage.sql;
        this._initialized = false;
    }

    _init() {
        if (this._initialized) return;
        this.sql.exec(`
            CREATE TABLE IF NOT EXISTS rpm_windows (
                minute_key TEXT PRIMARY KEY,
                count INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS monthly_quota (
                month_key TEXT PRIMARY KEY,
                used INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS admin_lockout (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                fails INTEGER NOT NULL,
                unlock_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS credit_wallet (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                balance INTEGER NOT NULL,
                lifetime_added INTEGER NOT NULL DEFAULT 0,
                lifetime_used INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT
            );
            CREATE TABLE IF NOT EXISTS claim_state (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                claimed INTEGER NOT NULL DEFAULT 0,
                pin_fails INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS op_lock (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                unlock_at INTEGER NOT NULL
            );
        `);
        this._initialized = true;
    }

    _getOrSeedUsage(periodKey, seedUsed = 0) {
        const rows = this.sql
            .exec('SELECT used FROM monthly_quota WHERE month_key = ?', periodKey)
            .toArray();
        if (rows.length > 0) {
            return Number(rows[0].used || 0);
        }
        const initial = Math.max(0, Math.floor(Number(seedUsed || 0)));
        this.sql.exec(
            'INSERT INTO monthly_quota (month_key, used) VALUES (?, ?)',
            periodKey,
            initial
        );
        return initial;
    }

    _getCreditWallet() {
        const rows = this.sql
            .exec('SELECT balance, lifetime_added, lifetime_used, updated_at FROM credit_wallet WHERE id = 1')
            .toArray();
        if (rows.length === 0) {
            return { balance: 0, lifetime_added: 0, lifetime_used: 0, updated_at: null };
        }
        const r = rows[0];
        return {
            balance: Math.max(0, Number(r.balance || 0)),
            lifetime_added: Math.max(0, Number(r.lifetime_added || 0)),
            lifetime_used: Math.max(0, Number(r.lifetime_used || 0)),
            updated_at: r.updated_at || null,
        };
    }

    _upsertCreditWallet(balance, lifetimeAdded, lifetimeUsed) {
        const nowIso = new Date().toISOString();
        this.sql.exec(
            `INSERT INTO credit_wallet (id, balance, lifetime_added, lifetime_used, updated_at)
             VALUES (1, ?, ?, ?, ?)
             ON CONFLICT(id) DO UPDATE SET
               balance = excluded.balance,
               lifetime_added = excluded.lifetime_added,
               lifetime_used = excluded.lifetime_used,
               updated_at = excluded.updated_at`,
            Math.max(0, Math.floor(balance)),
            Math.max(0, Math.floor(lifetimeAdded)),
            Math.max(0, Math.floor(lifetimeUsed)),
            nowIso
        );
    }

    async fetch(request) {
        this._init();
        const url = new URL(request.url);
        const path = url.pathname;

        if (path === '/consume' && request.method === 'POST') {
            const body = await request.json();
            const minuteKey = String(body.minute_key || '');
            const rpmLimit = Math.max(1, Number(body.rpm || 1));
            const billingMode = String(body.billing_mode || 'monthly').toLowerCase();
            const periodKey = String(body.period_key || body.month_key || '');
            const periodQuota = Number(body.period_quota ?? body.monthly_quota ?? -1);
            const requestedCount = Math.max(0, Math.floor(Number(body.requested_count || 0)));
            const seedUsed = Number(body.seed_used || 0);
            const allowCreditOverage = body.allow_credit_overage !== false;
            const creditsExpired = body.credits_expired === true;

            // Synchronous SQL block: zero awaits between check and increment -> atomic per-DO turn
            this.sql.exec('DELETE FROM rpm_windows WHERE minute_key != ?', minuteKey);
            const rpmRows = this.sql
                .exec('SELECT count FROM rpm_windows WHERE minute_key = ?', minuteKey)
                .toArray();
            const curRpm = rpmRows.length > 0 ? Number(rpmRows[0].count || 0) : 0;

            if (curRpm >= rpmLimit) {
                return Response.json({
                    allowed: false,
                    reason: 'rate_limited',
                    rpm_limit: rpmLimit,
                    rpm_remaining: 0,
                });
            }

            const curUsed = periodKey ? this._getOrSeedUsage(periodKey, seedUsed) : 0;
            const wallet = this._getCreditWallet();
            const effectiveBalance = creditsExpired ? 0 : wallet.balance;

            if (requestedCount === 0) {
                const nextRpm = curRpm + 1;
                this.sql.exec(
                    'INSERT INTO rpm_windows (minute_key, count) VALUES (?, ?) ON CONFLICT(minute_key) DO UPDATE SET count = excluded.count',
                    minuteKey,
                    nextRpm
                );
                return Response.json({
                    allowed: true,
                    rpm_limit: rpmLimit,
                    rpm_remaining: Math.max(0, rpmLimit - nextRpm),
                    used: curUsed,
                    credits_balance: effectiveBalance,
                    credits_expired: creditsExpired,
                    charged_quota: 0,
                    charged_credits: 0,
                });
            }

            let chargedQuota = 0;
            let chargedCredits = 0;

            if (billingMode === 'credits') {
                if (effectiveBalance < requestedCount) {
                    return Response.json({
                        allowed: false,
                        reason: 'insufficient_credits',
                        rpm_limit: rpmLimit,
                        rpm_remaining: Math.max(0, rpmLimit - curRpm),
                        credits_balance: effectiveBalance,
                        credits_expired: creditsExpired,
                        required: requestedCount,
                        used: curUsed,
                    });
                }
                chargedQuota = requestedCount;
                chargedCredits = requestedCount;
            } else if (billingMode === 'payg') {
                if (periodQuota >= 0 && curUsed + requestedCount > periodQuota) {
                    return Response.json({
                        allowed: false,
                        reason: 'payg_cap_exceeded',
                        rpm_limit: rpmLimit,
                        rpm_remaining: Math.max(0, rpmLimit - curRpm),
                        used: curUsed,
                        remaining: Math.max(0, periodQuota - curUsed),
                        credits_balance: effectiveBalance,
                    });
                }
                chargedQuota = requestedCount;
                chargedCredits = 0;
            } else {
                // 'monthly' or 'weekly'
                if (periodQuota < 0 || curUsed + requestedCount <= periodQuota) {
                    chargedQuota = requestedCount;
                    chargedCredits = 0;
                } else {
                    const remQuota = Math.max(0, periodQuota - curUsed);
                    const overflow = requestedCount - remQuota;
                    if (allowCreditOverage && effectiveBalance >= overflow) {
                        chargedQuota = remQuota;
                        chargedCredits = overflow;
                    } else {
                        return Response.json({
                            allowed: false,
                            reason: 'quota_exceeded',
                            rpm_limit: rpmLimit,
                            rpm_remaining: Math.max(0, rpmLimit - curRpm),
                            used: curUsed,
                            remaining: remQuota,
                            credits_balance: effectiveBalance,
                            credits_expired: creditsExpired,
                        });
                    }
                }
            }

            const nextRpm = curRpm + 1;
            this.sql.exec(
                'INSERT INTO rpm_windows (minute_key, count) VALUES (?, ?) ON CONFLICT(minute_key) DO UPDATE SET count = excluded.count',
                minuteKey,
                nextRpm
            );

            let nextUsed = curUsed;
            if (periodKey && chargedQuota > 0) {
                nextUsed = curUsed + chargedQuota;
                this.sql.exec(
                    'INSERT INTO monthly_quota (month_key, used) VALUES (?, ?) ON CONFLICT(month_key) DO UPDATE SET used = excluded.used',
                    periodKey,
                    nextUsed
                );
            }

            let nextBalance = wallet.balance;
            if (chargedCredits > 0) {
                nextBalance = Math.max(0, wallet.balance - chargedCredits);
                this._upsertCreditWallet(
                    nextBalance,
                    wallet.lifetime_added,
                    wallet.lifetime_used + chargedCredits
                );
            }

            return Response.json({
                allowed: true,
                rpm_limit: rpmLimit,
                rpm_remaining: Math.max(0, rpmLimit - nextRpm),
                used: nextUsed,
                credits_balance: nextBalance,
                charged_quota: chargedQuota,
                charged_credits: chargedCredits,
            });
        }

        if (path === '/reconcile' && request.method === 'POST') {
            const body = await request.json();
            const periodKey = String(body.period_key || body.month_key || '');
            const quotaDelta = Math.trunc(Number(body.quota_delta ?? body.delta ?? 0));
            const creditRefund = Math.trunc(Number(body.credit_refund ?? 0));

            let finalUsed = periodKey ? this._getOrSeedUsage(periodKey, 0) : 0;
            if (periodKey && quotaDelta !== 0) {
                finalUsed = Math.max(0, finalUsed + quotaDelta);
                this.sql.exec(
                    'INSERT INTO monthly_quota (month_key, used) VALUES (?, ?) ON CONFLICT(month_key) DO UPDATE SET used = excluded.used',
                    periodKey,
                    finalUsed
                );
            }

            const wallet = this._getCreditWallet();
            let finalBalance = wallet.balance;
            let finalLifetimeUsed = wallet.lifetime_used;
            if (creditRefund !== 0) {
                finalBalance = Math.max(0, wallet.balance + creditRefund);
                finalLifetimeUsed = Math.max(0, wallet.lifetime_used - creditRefund);
                this._upsertCreditWallet(finalBalance, wallet.lifetime_added, finalLifetimeUsed);
            }

            return Response.json({
                used: finalUsed,
                credits_balance: finalBalance,
                credits_lifetime_added: wallet.lifetime_added,
                credits_lifetime_used: finalLifetimeUsed,
            });
        }

        if (path === '/credits/adjust' && request.method === 'POST') {
            const body = await request.json();
            const mode = String(body.mode || 'add').toLowerCase();
            const delta = Math.trunc(Number(body.delta || 0));
            const wallet = this._getCreditWallet();

            let nextBalance = wallet.balance;
            let nextLifetimeAdded = wallet.lifetime_added;
            let nextLifetimeUsed = wallet.lifetime_used;
            if (mode === 'set') {
                nextBalance = Math.max(0, delta);
                if (body.lifetime_added !== undefined && Number.isFinite(Number(body.lifetime_added))) {
                    nextLifetimeAdded = Math.max(0, Math.trunc(Number(body.lifetime_added)));
                } else if (nextBalance > wallet.balance) {
                    nextLifetimeAdded += nextBalance - wallet.balance;
                }
                if (body.lifetime_used !== undefined && Number.isFinite(Number(body.lifetime_used))) {
                    nextLifetimeUsed = Math.max(0, Math.trunc(Number(body.lifetime_used)));
                }
            } else {
                nextBalance = Math.max(0, wallet.balance + delta);
                if (delta > 0) {
                    nextLifetimeAdded += delta;
                }
            }

            this._upsertCreditWallet(nextBalance, nextLifetimeAdded, nextLifetimeUsed);
            return Response.json({
                credits_balance: nextBalance,
                credits_lifetime_added: nextLifetimeAdded,
                credits_lifetime_used: nextLifetimeUsed,
            });
        }

        if ((path === '/usage' || path === '/state') && request.method === 'GET') {
            const periodKey = String(url.searchParams.get('period_key') || url.searchParams.get('month_key') || '');
            const seedUsed = Number(url.searchParams.get('seed_used') || 0);
            const used = periodKey ? this._getOrSeedUsage(periodKey, seedUsed) : 0;
            const wallet = this._getCreditWallet();
            return Response.json({
                used,
                credits_balance: wallet.balance,
                credits_lifetime_added: wallet.lifetime_added,
                credits_lifetime_used: wallet.lifetime_used,
            });
        }

        if (path === '/reset' && request.method === 'POST') {
            const body = await request.json();
            const periodKey = String(body.period_key || body.month_key || '');
            if (periodKey) {
                this.sql.exec('DELETE FROM monthly_quota WHERE month_key = ?', periodKey);
            } else {
                this.sql.exec('DELETE FROM monthly_quota');
                this.sql.exec('DELETE FROM rpm_windows');
            }
            if (body.reset_credits === true) {
                this.sql.exec('DELETE FROM credit_wallet');
            }
            return Response.json({ reset: true });
        }

        if (path === '/admin-fail-check' && request.method === 'POST') {
            const nowMs = Date.now();
            const rows = this.sql.exec('SELECT fails, unlock_at FROM admin_lockout WHERE id = 1').toArray();
            if (rows.length === 0) {
                return Response.json({ locked: false, fails: 0 });
            }
            const row = rows[0];
            if (Number(row.unlock_at) > nowMs) {
                return Response.json({
                    locked: true,
                    fails: Number(row.fails),
                    retry_after_seconds: Math.max(1, Math.ceil((Number(row.unlock_at) - nowMs) / 1000)),
                });
            }
            this.sql.exec('DELETE FROM admin_lockout WHERE id = 1');
            return Response.json({ locked: false, fails: 0 });
        }

        if (path === '/admin-fail-record' && request.method === 'POST') {
            const body = await request.json();
            const maxFails = Math.max(1, Number(body.max_failures || ADMIN_MAX_FAILURES));
            const lockSecs = Math.max(60, Number(body.lockout_seconds || ADMIN_LOCKOUT_SECONDS));
            const nowMs = Date.now();
            const rows = this.sql.exec('SELECT fails, unlock_at FROM admin_lockout WHERE id = 1').toArray();
            let fails = rows.length > 0 ? Number(rows[0].fails || 0) : 0;
            if (rows.length > 0 && Number(rows[0].unlock_at) > 0 && Number(rows[0].unlock_at) <= nowMs) {
                fails = 0;
            }
            fails += 1;
            const unlockAt = fails >= maxFails ? nowMs + lockSecs * 1000 : 0;
            this.sql.exec(
                'INSERT INTO admin_lockout (id, fails, unlock_at) VALUES (1, ?, ?) ON CONFLICT(id) DO UPDATE SET fails = excluded.fails, unlock_at = excluded.unlock_at',
                fails,
                unlockAt
            );
            return Response.json({
                locked: fails >= maxFails,
                fails,
                retry_after_seconds: fails >= maxFails ? lockSecs : 0,
            });
        }

        if (path === '/admin-fail-clear' && request.method === 'POST') {
            this.sql.exec('DELETE FROM admin_lockout WHERE id = 1');
            return Response.json({ cleared: true });
        }

        if (path === '/claim-status' && request.method === 'GET') {
            const rows = this.sql.exec('SELECT claimed FROM claim_state WHERE id = 1').toArray();
            return Response.json({ burned: rows.length > 0 && Number(rows[0].claimed) === 1 });
        }

        if (path === '/claim-burn' && request.method === 'POST') {
            const rows = this.sql.exec('SELECT claimed FROM claim_state WHERE id = 1').toArray();
            if (rows.length > 0 && Number(rows[0].claimed) === 1) {
                return Response.json({ burned: false });
            }
            this.sql.exec(
                'INSERT INTO claim_state (id, claimed, pin_fails) VALUES (1, 1, 0) ON CONFLICT(id) DO UPDATE SET claimed = 1'
            );
            return Response.json({ burned: true });
        }

        if (path === '/claim-pin-fail' && request.method === 'POST') {
            let body = {};
            try { body = await request.json(); } catch (_) {}
            const maxFails = Math.max(1, Number(body.max_failures || CLAIM_PIN_MAX_FAILURES));
            const rows = this.sql.exec('SELECT claimed, pin_fails FROM claim_state WHERE id = 1').toArray();
            if (rows.length > 0 && Number(rows[0].claimed) === 1) {
                return Response.json({ locked: true, fails: Number(rows[0].pin_fails || maxFails), remaining_attempts: 0 });
            }
            const nextFails = (rows.length > 0 ? Number(rows[0].pin_fails || 0) : 0) + 1;
            const locked = nextFails >= maxFails;
            this.sql.exec(
                'INSERT INTO claim_state (id, claimed, pin_fails) VALUES (1, ?, ?) ON CONFLICT(id) DO UPDATE SET claimed = excluded.claimed, pin_fails = excluded.pin_fails',
                locked ? 1 : 0,
                nextFails
            );
            return Response.json({ locked, fails: nextFails, remaining_attempts: Math.max(0, maxFails - nextFails) });
        }

        if (path === '/claim-unburn' && request.method === 'POST') {
            this.sql.exec('DELETE FROM claim_state WHERE id = 1');
            return Response.json({ unburned: true });
        }

        if (path === '/lock/acquire' && request.method === 'POST') {
            let body = {};
            try { body = await request.json(); } catch (_) {}
            const ttlMs = Math.max(1000, Math.min(60000, Number(body.ttl_ms || 15000)));
            const nowMs = Date.now();
            const rows = this.sql.exec('SELECT unlock_at FROM op_lock WHERE id = 1').toArray();
            if (rows.length > 0 && Number(rows[0].unlock_at) > nowMs) {
                return Response.json({
                    acquired: false,
                    retry_after_ms: Math.max(1, Number(rows[0].unlock_at) - nowMs),
                });
            }
            this.sql.exec(
                'INSERT INTO op_lock (id, unlock_at) VALUES (1, ?) ON CONFLICT(id) DO UPDATE SET unlock_at = excluded.unlock_at',
                nowMs + ttlMs
            );
            return Response.json({ acquired: true });
        }

        if (path === '/lock/release' && request.method === 'POST') {
            this.sql.exec('DELETE FROM op_lock WHERE id = 1');
            return Response.json({ released: true });
        }

        return Response.json({ error: 'unknown_do_route' }, { status: 404 });
    }
}

function getAllowedOrigins(env, isAdmin = false) {
    const allowed = new Set(DEFAULT_ALLOWED_ORIGINS);
    const raw = isAdmin
        ? (env && env.ADMIN_ALLOWED_ORIGINS ? String(env.ADMIN_ALLOWED_ORIGINS) : '')
        : (env && env.ALLOWED_ORIGINS ? String(env.ALLOWED_ORIGINS) : '');
    for (const part of raw.split(',')) {
        const trimmed = part.trim();
        if (trimmed && trimmed !== '*') {
            allowed.add(trimmed);
        }
    }
    return allowed;
}

function evaluateCors(request, env, { isAdmin = false, allowAuthHeaders = false } = {}) {
    const origin = (request.headers.get('Origin') || '').trim();
    const baseHeaders = { Vary: 'Origin' };
    if (!origin) {
        return { allowed: true, headers: baseHeaders };
    }
    const allowedSet = getAllowedOrigins(env, isAdmin);
    if (!allowedSet.has(origin)) {
        return { allowed: false, headers: baseHeaders };
    }
    const headers = {
        ...baseHeaders,
        'Access-Control-Allow-Origin': origin,
        'Access-Control-Allow-Methods': isAdmin ? 'GET, POST, DELETE, OPTIONS' : 'GET, POST, OPTIONS',
        'Access-Control-Allow-Headers': isAdmin
            ? 'Content-Type, X-Admin-Secret'
            : allowAuthHeaders
              ? 'Content-Type, Authorization, X-API-Key'
              : 'Content-Type',
        'Access-Control-Expose-Headers': isAdmin
            ? 'X-DTech-Gateway, X-Request-Id, Retry-After'
            : 'X-DTech-Gateway, X-Request-Id, X-DTech-Cache, X-Plan, X-Billing-Mode, X-Quota-Period, X-Quota-Limit, X-Quota-Used, X-Quota-Remaining, X-Credits-Balance, X-Credits-Charged, X-RateLimit-Limit, X-RateLimit-Remaining, Retry-After',
        'Access-Control-Max-Age': '600',
    };
    return { allowed: true, headers };
}

function jsonResponse(body, status = 200, extraHeaders = {}, corsHeaders = { Vary: 'Origin' }) {
    const cacheHeaders = status >= 400 ? NO_STORE_HEADERS : {};
    return new Response(JSON.stringify(body, null, 2), {
        status,
        headers: {
            'Content-Type': 'application/json; charset=utf-8',
            ...SECURITY_HEADERS,
            ...cacheHeaders,
            ...corsHeaders,
            ...extraHeaders,
        },
    });
}

function errorResponse(message, status, errorCode, extra = {}, extraHeaders = {}, corsHeaders = { Vary: 'Origin' }) {
    return jsonResponse(
        {
            error: message,
            error_code: errorCode,
            ...extra,
        },
        status,
        { ...NO_STORE_HEADERS, ...extraHeaders },
        corsHeaders
    );
}

async function readJsonBodyWithLimit(request, maxBytes = MAX_POST_BODY_BYTES, { allowEmpty = false } = {}) {
    const lenHdr = Number(request.headers.get('Content-Length') || 0);
    if (Number.isFinite(lenHdr) && lenHdr > maxBytes) {
        return { ok: false, status: 413, code: 'payload_too_large', error: 'Request payload too large.' };
    }
    const raw = await request.text();
    if (raw.length > maxBytes) {
        return { ok: false, status: 413, code: 'payload_too_large', error: 'Request payload too large.' };
    }
    if (!raw.trim()) {
        if (allowEmpty) {
            return { ok: true, raw, data: {} };
        }
        return { ok: true, raw: '{}', data: {} };
    }
    let data;
    try {
        data = JSON.parse(raw);
    } catch (_) {
        return { ok: false, status: 400, code: 'invalid_json', error: 'Invalid JSON body.' };
    }
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
        return { ok: false, status: 400, code: 'invalid_body', error: 'Request body must be a JSON object.' };
    }
    return { ok: true, raw, data };
}

function getUpstreamBase(env) {
    const raw = env && env.CLOUD_RUN_URL ? String(env.CLOUD_RUN_URL).trim() : DEFAULT_CLOUD_RUN_URL;
    return raw.replace(/\/+$/, '');
}

function isUpstreamConfigured(baseUrl) {
    return Boolean(baseUrl) && !baseUrl.includes('REPLACE_WITH_YOUR_CLOUD_RUN_URL');
}

function isAuthEnabled(env) {
    const flag = env && env.AUTH_REQUIRED !== undefined ? String(env.AUTH_REQUIRED).trim().toLowerCase() : '';
    if (flag === 'false' || flag === '0') {
        return false;
    }
    return true;
}

function getMonthKey(now = new Date()) {
    return now.toISOString().slice(0, 7);
}

function getDayKey(now = new Date()) {
    return now.toISOString().slice(0, 10);
}

export function getIsoWeekKey(now = new Date()) {
    const d = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()));
    const dayNum = d.getUTCDay() || 7;
    d.setUTCDate(d.getUTCDate() + 4 - dayNum);
    const yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));
    const weekNo = Math.ceil((((d - yearStart) / 86400000) + 1) / 7);
    return `${d.getUTCFullYear()}-W${String(weekNo).padStart(2, '0')}`;
}

function getPeriodKeyForMode(billingMode, now = new Date()) {
    return billingMode === 'weekly' ? getIsoWeekKey(now) : getMonthKey(now);
}

export function calculatePaygCost(used, customRateZar = null) {
    const q = Math.max(0, Math.floor(Number(used || 0)));
    if (customRateZar !== null && customRateZar !== undefined && Number(customRateZar) >= 0) {
        const rateZar = Number(customRateZar);
        const totalZar = Number((q * rateZar).toFixed(2));
        const ratio = PAYG_PRICING.tier1_rate_usd / PAYG_PRICING.tier1_rate_zar;
        return {
            questions_used: q,
            tier: 'custom',
            rate_zar: rateZar,
            tier1_questions: q,
            tier2_questions: 0,
            estimated_zar: totalZar,
            estimated_usd: Number((totalZar * ratio).toFixed(2)),
        };
    }
    const t1 = Math.min(q, PAYG_PRICING.tier1_limit);
    const t2 = Math.max(0, q - PAYG_PRICING.tier1_limit);
    const zar = t1 * PAYG_PRICING.tier1_rate_zar + t2 * PAYG_PRICING.tier2_rate_zar;
    const usd = t1 * PAYG_PRICING.tier1_rate_usd + t2 * PAYG_PRICING.tier2_rate_usd;
    return {
        questions_used: q,
        tier: t2 > 0 ? 'tiered_volume' : 'standard',
        tier1_limit: PAYG_PRICING.tier1_limit,
        tier1_rate_zar: PAYG_PRICING.tier1_rate_zar,
        tier2_rate_zar: PAYG_PRICING.tier2_rate_zar,
        tier1_questions: t1,
        tier2_questions: t2,
        estimated_zar: Number(zar.toFixed(2)),
        estimated_usd: Number(usd.toFixed(2)),
    };
}

function getMinuteKey(now = new Date()) {
    return now.toISOString().slice(0, 16).replace(/[-:T]/g, '');
}

async function sha256Bytes(value) {
    const bytes = new TextEncoder().encode(String(value));
    const digest = await crypto.subtle.digest('SHA-256', bytes);
    return new Uint8Array(digest);
}

async function sha256Hex(value) {
    const bytes = await sha256Bytes(value);
    return Array.from(bytes)
        .map((b) => b.toString(16).padStart(2, '0'))
        .join('');
}

async function timingSafeEqualAsync(a, b) {
    const sa = String(a || '');
    const sb = String(b || '');
    if (!sa || !sb) {
        return false;
    }
    const [hashA, hashB] = await Promise.all([sha256Bytes(sa), sha256Bytes(sb)]);
    if (typeof crypto.subtle.timingSafeEqual === 'function') {
        return crypto.subtle.timingSafeEqual(hashA, hashB);
    }
    let diff = 0;
    for (let i = 0; i < hashA.length; i++) {
        diff |= hashA[i] ^ hashB[i];
    }
    return diff === 0;
}

function generateApiKey() {
    const buf = new Uint8Array(16);
    crypto.getRandomValues(buf);
    const hex = Array.from(buf)
        .map((b) => b.toString(16).padStart(2, '0'))
        .join('');
    return `dtech_live_${hex}`;
}

function generateAccountId() {
    const buf = new Uint8Array(6);
    crypto.getRandomValues(buf);
    let out = 'DT-';
    for (let i = 0; i < buf.length; i++) {
        out += ACCOUNT_ID_ALPHABET[buf[i] % ACCOUNT_ID_ALPHABET.length];
    }
    return out;
}

function resolveAccountId(record, keyHash) {
    if (record && record.account_id) {
        return String(record.account_id);
    }
    return `DT-${String(keyHash || '').slice(0, 6).toUpperCase()}`;
}

function generateClaimToken() {
    const buf = new Uint8Array(32);
    crypto.getRandomValues(buf);
    return Array.from(buf)
        .map((b) => b.toString(16).padStart(2, '0'))
        .join('');
}

function generateClaimPin() {
    const buf = new Uint32Array(1);
    crypto.getRandomValues(buf);
    return String(buf[0] % 1000000).padStart(6, '0');
}

function bytesToBase64(bytes) {
    let bin = '';
    for (let i = 0; i < bytes.length; i++) {
        bin += String.fromCharCode(bytes[i]);
    }
    return btoa(bin);
}

function base64ToBytes(b64) {
    const bin = atob(String(b64 || ''));
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) {
        out[i] = bin.charCodeAt(i);
    }
    return out;
}

async function deriveClaimAesKey(claimToken) {
    const rawHash = await sha256Bytes(`dtech-claim-v1:${claimToken}`);
    return crypto.subtle.importKey('raw', rawHash, { name: 'AES-GCM' }, false, ['encrypt', 'decrypt']);
}

async function encryptClaimKey(apiKey, claimToken) {
    const key = await deriveClaimAesKey(claimToken);
    const iv = new Uint8Array(12);
    crypto.getRandomValues(iv);
    const ctBuf = await crypto.subtle.encrypt(
        { name: 'AES-GCM', iv },
        key,
        new TextEncoder().encode(String(apiKey))
    );
    return {
        ciphertext_b64: bytesToBase64(new Uint8Array(ctBuf)),
        iv_b64: bytesToBase64(iv),
    };
}

async function decryptClaimKey(ciphertextB64, ivB64, claimToken) {
    const key = await deriveClaimAesKey(claimToken);
    const iv = base64ToBytes(ivB64);
    const ct = base64ToBytes(ciphertextB64);
    const ptBuf = await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, key, ct);
    return new TextDecoder().decode(ptBuf);
}

function extractApiKey(request) {
    const direct = request.headers.get('X-API-Key');
    if (direct && direct.trim()) {
        return direct.trim();
    }
    const auth = request.headers.get('Authorization');
    if (auth && auth.toLowerCase().startsWith('bearer ')) {
        const token = auth.slice(7).trim();
        if (token) return token;
    }
    return '';
}

function validateQuestionParams(params) {
    const grade = params.grade;
    const subject = params.subject;
    if (!grade || !subject) {
        return "Both 'grade' and 'subject' are required.";
    }

    if (params.count !== undefined && params.count !== null && params.count !== '') {
        const parsedCount = Number(params.count);
        if (!Number.isInteger(parsedCount) || parsedCount < 1 || parsedCount > ABSOLUTE_MAX_COUNT) {
            return `'count' must be an integer between 1 and ${ABSOLUTE_MAX_COUNT}.`;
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

function buildUpstreamHeaders(env, hasJsonBody = false, requestId = '', includeIndev = false) {
    const headers = new Headers({ Accept: 'application/json' });
    if (hasJsonBody) {
        headers.set('Content-Type', 'application/json');
    }
    if (requestId) {
        headers.set('X-Request-Id', requestId);
    }
    if (env && env.GATEWAY_SECRET) {
        headers.set('X-Gateway-Secret', String(env.GATEWAY_SECRET).trim());
    }
    if (includeIndev) {
        headers.set('X-Dtech-Indev', '1');
    }
    return headers;
}

async function fetchWithTimeout(resource, options = {}, timeoutMs = UPSTREAM_QUESTIONS_TIMEOUT_MS) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
        return await fetch(resource, { ...options, signal: controller.signal });
    } catch (err) {
        if ((err && err.name === 'AbortError') || controller.signal.aborted) {
            const timeoutErr = new Error('Upstream request timed out');
            timeoutErr.isTimeout = true;
            throw timeoutErr;
        }
        throw err;
    } finally {
        clearTimeout(timer);
    }
}

function resolveTierConfig(record, nowMs = Date.now()) {
    const configuredPlan = record.plan in PLAN_TIERS ? record.plan : 'free';
    const isPaidPass = PURCHASABLE_PLANS.includes(configuredPlan);
    const passExpMs = record.pass_expires_at ? Date.parse(record.pass_expires_at) : NaN;
    const passExpired = Boolean(isPaidPass && !Number.isNaN(passExpMs) && nowMs > passExpMs);
    const credExpMs = record.credits_expires_at ? Date.parse(record.credits_expires_at) : NaN;
    const creditsExpired = Boolean(!Number.isNaN(credExpMs) && nowMs > credExpMs);
    const planSlug = passExpired ? 'free' : configuredPlan;
    const tier = PLAN_TIERS[planSlug];
    const billingMode = tier.billing_mode || 'monthly';
    const rawCustom = passExpired
        ? null
        : record.custom_quota !== undefined && record.custom_quota !== null && record.custom_quota !== ''
            ? record.custom_quota
            : record.custom_monthly_quota;
    const periodQuota =
        rawCustom !== undefined && rawCustom !== null && rawCustom !== ''
            ? Number(rawCustom)
            : tier.period_quota;
    const allowCreditOverage = passExpired
        ? true
        : record.allow_credit_overage !== undefined && record.allow_credit_overage !== null
            ? Boolean(record.allow_credit_overage)
            : (billingMode === 'monthly' || billingMode === 'weekly');
    const paygRateZar =
        record.payg_rate_zar !== undefined && record.payg_rate_zar !== null && record.payg_rate_zar !== ''
            ? Number(record.payg_rate_zar)
            : null;
    return {
        plan: planSlug,
        configured_plan: configuredPlan,
        pass_expired: passExpired,
        credits_expired: creditsExpired,
        label: tier.label,
        billing_mode: billingMode,
        period_quota: periodQuota,
        monthly_quota: periodQuota,
        max_count: tier.max_count,
        rpm: tier.rpm,
        allow_credit_overage: allowCreditOverage,
        payg_rate_zar: paygRateZar,
    };
}

function getNextResetIso(billingMode, now = new Date()) {
    if (billingMode === 'weekly') {
        const d = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()));
        const dayNum = d.getUTCDay() || 7;
        d.setUTCDate(d.getUTCDate() + (8 - dayNum));
        return d.toISOString();
    }
    if (billingMode === 'monthly' || billingMode === 'payg') {
        return new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() + 1, 1)).toISOString();
    }
    return null;
}

export function calculateCheckoutQuote(record, itemType, itemId, now = new Date()) {
    const type = String(itemType || '').trim().toLowerCase();
    const id = String(itemId || '').trim().toLowerCase();
    const nowMs = now instanceof Date ? now.getTime() : Date.now();

    if (type === 'plan') {
        if (!PURCHASABLE_PLANS.includes(id) || !(id in PLAN_TIERS)) {
            return { ok: false, error: `Invalid purchasable plan '${id}'.` };
        }
        const target = PLAN_TIERS[id];
        const currentSlug = record && record.plan in PLAN_TIERS ? record.plan : 'free';
        const current = PLAN_TIERS[currentSlug];
        const isCurrentPaidPass = PURCHASABLE_PLANS.includes(currentSlug);
        const passExpMs = record && record.pass_expires_at ? Date.parse(record.pass_expires_at) : NaN;
        const passActive = Boolean(
            isCurrentPaidPass && (!record.pass_expires_at || (!Number.isNaN(passExpMs) && passExpMs > nowMs))
        );

        if (currentSlug === 'unlimited') {
            return {
                ok: true,
                purchasable: false,
                action: 'blocked_unlimited',
                error: 'Unlimited plan is already active on this account.',
                item_type: 'plan',
                item_id: id,
                item_label: target.label,
                amount_zar: target.price_zar,
                amount_cents: Math.round(target.price_zar * 100),
                discount_zar: 0,
                discount_cents: 0,
                full_price_zar: target.price_zar,
                full_price_cents: Math.round(target.price_zar * 100),
                credits_to_add: 0,
                duration_days: target.duration_days || 30,
            };
        }

        if (passActive && target.rank < (current.rank || 0)) {
            const expShort = record && record.pass_expires_at ? ` until ${String(record.pass_expires_at).slice(0, 10)}` : '';
            return {
                ok: true,
                purchasable: false,
                action: 'downgrade_blocked',
                error: `You already have an active ${current.label} pass${expShort}. Upgrade, extend your current pass, or wait until it expires.`,
                item_type: 'plan',
                item_id: id,
                item_label: target.label,
                amount_zar: target.price_zar,
                amount_cents: Math.round(target.price_zar * 100),
                discount_zar: 0,
                discount_cents: 0,
                full_price_zar: target.price_zar,
                full_price_cents: Math.round(target.price_zar * 100),
                credits_to_add: 0,
                duration_days: target.duration_days || 30,
            };
        }

        let action = 'purchase';
        let discountZar = 0;
        let amountZar = target.price_zar;

        if (passActive && target.rank > (current.rank || 0)) {
            action = 'upgrade';
            const paidSoFar = record && record.pass_paid_zar !== undefined && record.pass_paid_zar !== null
                ? Number(record.pass_paid_zar)
                : Number(current.price_zar || 0);
            const maxCredit = Math.max(0, Math.min(Number(current.price_zar || 0), paidSoFar));
            if (!Number.isNaN(passExpMs)) {
                const totalDurationMs = (current.duration_days || 30) * 86400 * 1000;
                const remFraction = Math.min(1, Math.max(0, (passExpMs - nowMs) / totalDurationMs));
                discountZar = Math.round(maxCredit * remFraction);
            } else {
                discountZar = maxCredit;
            }
            amountZar = Math.max(10, target.price_zar - discountZar);
            discountZar = Math.max(0, target.price_zar - amountZar);
        } else if (passActive && target.rank === (current.rank || 0)) {
            action = 'renew';
        }

        const amountCents = Math.round(amountZar * 100);
        const fullPriceCents = Math.round(target.price_zar * 100);
        const discountCents = Math.max(0, fullPriceCents - amountCents);
        const unitName = target.billing_mode === 'weekly' ? 'week' : 'month';
        const durationDays = target.duration_days || 30;
        const checkoutDisplayName = `D-TECH CAPS API — ${target.label}`;
        const suffix = action === 'upgrade'
            ? ` • Upgrade from ${current.label} (-R${discountZar} credit)`
            : action === 'renew'
                ? ' • Pass extension'
                : '';
        const checkoutDescription = `${target.period_quota.toLocaleString('en-US')} questions/${unitName} (${durationDays}-day pass) • Max ${target.max_count}/req • ${target.rpm} RPM${suffix}`;

        return {
            ok: true,
            purchasable: true,
            item_type: 'plan',
            item_id: id,
            item_label: target.label,
            action,
            amount_zar: amountZar,
            amount_cents: amountCents,
            discount_zar: discountZar,
            discount_cents: discountCents,
            full_price_zar: target.price_zar,
            full_price_cents: fullPriceCents,
            credits_to_add: 0,
            duration_days: durationDays,
            checkout_display_name: checkoutDisplayName,
            checkout_description: checkoutDescription,
        };
    }

    if (type === 'credit_pack') {
        if (!(id in CREDIT_PACKS)) {
            return { ok: false, error: `Invalid credit pack '${id}'.` };
        }
        const pack = CREDIT_PACKS[id];
        const amountCents = Math.round(pack.price_zar * 100);
        return {
            ok: true,
            purchasable: true,
            item_type: 'credit_pack',
            item_id: id,
            item_label: pack.label,
            action: 'topup',
            amount_zar: pack.price_zar,
            amount_cents: amountCents,
            discount_zar: 0,
            discount_cents: 0,
            full_price_zar: pack.price_zar,
            full_price_cents: amountCents,
            credits_to_add: pack.credits,
            duration_days: CREDIT_VALIDITY_DAYS,
            checkout_display_name: `D-TECH CAPS API — ${pack.label} (${pack.credits.toLocaleString('en-US')} Credits)`,
            checkout_description: `${pack.credits.toLocaleString('en-US')} prepaid question credits • Valid 12 months • Stacks on active API key`,
        };
    }

    return { ok: false, error: `Unsupported item_type '${type}'.` };
}

function base64UrlToBytes(b64u) {
    const b64 = String(b64u || '').replace(/-/g, '+').replace(/_/g, '/');
    const pad = b64.length % 4 === 0 ? '' : '='.repeat(4 - (b64.length % 4));
    return base64ToBytes(b64 + pad);
}

function bytesToBase64Url(bytes) {
    return bytesToBase64(bytes).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/g, '');
}

let firebaseJwksCache = { keysByKid: {}, fetchedAtMs: 0, expiresAtMs: 0 };
const firestoreTokenCache = new Map();

function getFirebaseProjectId(env) {
    return parseServiceAccountField(env && env.FIREBASE_PROJECT_ID, 'project_id') || DEFAULT_FIREBASE_PROJECT_ID;
}

function isFirestoreConfigured(env) {
    return Boolean(env && env.FIREBASE_CLIENT_EMAIL && env.FIREBASE_PRIVATE_KEY);
}

async function getFirebaseJwk(kid, env) {
    if (env && env.__TEST_FIREBASE_JWKS) {
        const src = env.__TEST_FIREBASE_JWKS;
        if (Array.isArray(src)) {
            return src.find((k) => k && k.kid === kid) || null;
        }
        return src[kid] || null;
    }
    const nowMs = Date.now();
    const expired = !firebaseJwksCache.expiresAtMs || nowMs >= firebaseJwksCache.expiresAtMs;
    const missingKidAndStale = !firebaseJwksCache.keysByKid[kid] && nowMs - firebaseJwksCache.fetchedAtMs > 60000;
    if (expired || missingKidAndStale) {
        const resp = await fetchWithTimeout(FIREBASE_JWKS_URL, { method: 'GET', headers: { Accept: 'application/json' } }, 8000);
        if (!resp.ok) {
            throw new Error(`Failed to fetch Firebase JWKS (${resp.status})`);
        }
        const cc = resp.headers.get('Cache-Control') || '';
        const maxAgeMatch = /max-age=(\d+)/i.exec(cc);
        const maxAgeSec = maxAgeMatch ? Math.max(60, Math.min(86400, Number(maxAgeMatch[1]))) : 3600;
        const data = await resp.json();
        const keysByKid = {};
        if (data && Array.isArray(data.keys)) {
            for (const k of data.keys) {
                if (k && k.kid) {
                    keysByKid[k.kid] = k;
                }
            }
        }
        firebaseJwksCache = {
            keysByKid,
            fetchedAtMs: nowMs,
            expiresAtMs: nowMs + maxAgeSec * 1000,
        };
    }
    return firebaseJwksCache.keysByKid[kid] || null;
}

export async function verifyFirebaseIdToken(token, env, nowSec = Math.floor(Date.now() / 1000)) {
    try {
        const parts = String(token || '').trim().split('.');
        if (parts.length !== 3) {
            return { ok: false, error: 'Malformed ID token.' };
        }
        const header = JSON.parse(new TextDecoder().decode(base64UrlToBytes(parts[0])));
        const payload = JSON.parse(new TextDecoder().decode(base64UrlToBytes(parts[1])));
        if (!header || header.alg !== 'RS256' || !header.kid) {
            return { ok: false, error: 'Unsupported ID token header.' };
        }
        const projectId = getFirebaseProjectId(env);
        if (!payload || payload.aud !== projectId || payload.iss !== `https://securetoken.google.com/${projectId}`) {
            return { ok: false, error: 'Invalid ID token issuer or audience.' };
        }
        if (typeof payload.sub !== 'string' || !payload.sub || payload.sub.length > 128) {
            return { ok: false, error: 'Invalid ID token subject.' };
        }
        if (!Number.isFinite(Number(payload.exp)) || Number(payload.exp) <= nowSec) {
            return { ok: false, error: 'ID token has expired.' };
        }
        if (payload.iat !== undefined && (!Number.isFinite(Number(payload.iat)) || Number(payload.iat) > nowSec + 300)) {
            return { ok: false, error: 'ID token issued in the future.' };
        }
        if (payload.auth_time !== undefined && (!Number.isFinite(Number(payload.auth_time)) || Number(payload.auth_time) > nowSec + 300)) {
            return { ok: false, error: 'Invalid auth_time.' };
        }
        const jwk = await getFirebaseJwk(header.kid, env);
        if (!jwk || (jwk.kty && jwk.kty !== 'RSA')) {
            return { ok: false, error: 'Unknown signing key.' };
        }
        const pubKey = await crypto.subtle.importKey(
            'jwk',
            jwk,
            { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' },
            false,
            ['verify']
        );
        const signedBytes = new TextEncoder().encode(`${parts[0]}.${parts[1]}`);
        const sigBytes = base64UrlToBytes(parts[2]);
        const valid = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', pubKey, sigBytes, signedBytes);
        if (!valid) {
            return { ok: false, error: 'Invalid ID token signature.' };
        }
        return {
            ok: true,
            uid: payload.sub,
            email: payload.email ? String(payload.email) : null,
            name: payload.name ? String(payload.name) : null,
            email_verified: Boolean(payload.email_verified),
            auth_time: Number(payload.auth_time || 0),
        };
    } catch (err) {
        return { ok: false, error: err && err.message ? err.message : 'Invalid ID token.' };
    }
}

async function authenticateFirebaseUser(request, env, corsHeaders) {
    const authHdr = request.headers.get('Authorization') || '';
    const bearer = authHdr.toLowerCase().startsWith('bearer ') ? authHdr.slice(7).trim() : '';
    if (!bearer) {
        return {
            ok: false,
            response: errorResponse('Firebase Authorization Bearer token required.', 401, 'missing_firebase_token', {}, {}, corsHeaders),
        };
    }
    const res = await verifyFirebaseIdToken(bearer, env);
    if (!res.ok) {
        return {
            ok: false,
            response: errorResponse(res.error || 'Invalid Firebase session.', 401, 'invalid_firebase_token', {}, {}, corsHeaders),
        };
    }
    return res;
}

function parseServiceAccountField(raw, jsonKey) {
    let val = String(raw ?? '').trim();
    if (!val) return '';
    if (val.startsWith('{')) {
        try {
            const parsed = JSON.parse(val);
            if (parsed && jsonKey && parsed[jsonKey] !== undefined) {
                val = String(parsed[jsonKey]).trim();
            }
        } catch (_) {}
    }
    val = val.replace(/,\s*$/, '').trim();
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) {
        if (val.startsWith('"')) {
            try {
                val = String(JSON.parse(val));
            } catch (_) {
                val = val.slice(1, -1);
            }
        } else {
            val = val.slice(1, -1);
        }
    }
    return val.trim();
}

function parseServiceAccountPrivateKeyB64(raw) {
    let val = String(raw || '').trim();
    if (val.startsWith('{')) {
        try {
            const parsed = JSON.parse(val);
            if (parsed && parsed.private_key) {
                val = String(parsed.private_key).trim();
            }
        } catch (_) {}
    }
    val = val.replace(/,\s*$/, '').trim();
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) {
        if (val.startsWith('"')) {
            try {
                val = String(JSON.parse(val));
            } catch (_) {
                val = val.slice(1, -1);
            }
        } else {
            val = val.slice(1, -1);
        }
    }
    val = val.replace(/\\+n/g, '\n').replace(/\\+r/g, '\r');
    const match = val.match(/-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----([\s\S]*?)-----END [A-Z0-9 ]*PRIVATE KEY-----/);
    let b64 = match
        ? match[1]
        : val.replace(/-----[A-Z0-9 ]*PRIVATE KEY-----/g, '');
    b64 = b64.replace(/-/g, '+').replace(/_/g, '/').replace(/[^A-Za-z0-9+/=]/g, '');
    const rem = b64.length % 4;
    if (rem === 2) b64 += '==';
    else if (rem === 3) b64 += '=';
    return b64;
}

async function getGoogleAccessToken(env, scope = 'https://www.googleapis.com/auth/datastore') {
    if (!isFirestoreConfigured(env)) {
        return null;
    }
    const projectId = getFirebaseProjectId(env);
    const clientEmail = parseServiceAccountField(env.FIREBASE_CLIENT_EMAIL, 'client_email');
    const cacheKey = `${projectId}:${clientEmail}:${scope}`;
    const cached = firestoreTokenCache.get(cacheKey);
    const nowMs = Date.now();
    if (cached && cached.expiresAtMs > nowMs + 60000) {
        return cached.token;
    }

    const pem = parseServiceAccountPrivateKeyB64(env.FIREBASE_PRIVATE_KEY);
    const pkcs8Bytes = base64ToBytes(pem);
    const signingKey = await crypto.subtle.importKey(
        'pkcs8',
        pkcs8Bytes,
        { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' },
        false,
        ['sign']
    );

    const nowSec = Math.floor(nowMs / 1000);
    const hdrB64 = bytesToBase64Url(new TextEncoder().encode(JSON.stringify({ alg: 'RS256', typ: 'JWT' })));
    const claimB64 = bytesToBase64Url(
        new TextEncoder().encode(
            JSON.stringify({
                iss: clientEmail,
                scope,
                aud: 'https://oauth2.googleapis.com/token',
                iat: nowSec,
                exp: nowSec + 3600,
            })
        )
    );
    const unsigned = `${hdrB64}.${claimB64}`;
    const sigBuf = await crypto.subtle.sign('RSASSA-PKCS1-v1_5', signingKey, new TextEncoder().encode(unsigned));
    const assertion = `${unsigned}.${bytesToBase64Url(new Uint8Array(sigBuf))}`;

    const resp = await fetchWithTimeout(
        'https://oauth2.googleapis.com/token',
        {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `grant_type=urn%3Aietf%3Aparams%3Aoauth%3Agrant-type%3Ajwt-bearer&assertion=${encodeURIComponent(assertion)}`,
        },
        8000
    );
    if (!resp.ok) {
        throw new Error(`Google OAuth2 token exchange failed (${resp.status})`);
    }
    const tokenData = await resp.json();
    const accessToken = tokenData && tokenData.access_token ? String(tokenData.access_token) : null;
    if (!accessToken) {
        throw new Error('Missing access_token from Google OAuth2');
    }
    const expiresInSec = Math.max(300, Number(tokenData.expires_in || 3600) - 300);
    firestoreTokenCache.set(cacheKey, { token: accessToken, expiresAtMs: nowMs + expiresInSec * 1000 });
    return accessToken;
}

function escapeEmailHtml(v) {
    return String(v ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

function buildBrandedAuthEmail({ kind, recipientName, actionUrl }) {
    const isVerify = kind === 'verify';
    const greeting = recipientName ? `Hi ${escapeEmailHtml(recipientName)},` : 'Hi there,';
    const subject = isVerify
        ? 'Verify your email — D-TECH CAPS API'
        : 'Reset your password — D-TECH CAPS API';
    const heading = isVerify ? 'Verify your email address' : 'Reset your password';
    const bodyCopy = isVerify
        ? 'Confirm your email address to activate your D-TECH CAPS Question API developer account and create your API key.'
        : 'We received a request to reset your D-TECH CAPS Question API dashboard password. Click the button below to choose a new password.';
    const btnText = isVerify ? 'Verify Email Address' : 'Reset Password';
    const safeUrl = escapeEmailHtml(actionUrl);

    const html = `<!DOCTYPE html>
<html>
<body style="margin:0;padding:0;background:#0f172a;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#e2e8f0;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#0f172a;padding:32px 16px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:540px;background:#1e293b;border:1px solid #334155;border-radius:12px;overflow:hidden;">
          <tr>
            <td style="padding:20px 24px;background:#131b2b;border-bottom:1px solid #334155;">
              <span style="font-size:15px;font-weight:700;color:#38bdf8;letter-spacing:0.03em;">D-TECH CAPS API</span>
            </td>
          </tr>
          <tr>
            <td style="padding:28px 24px;">
              <h1 style="margin:0 0 12px;font-size:20px;line-height:1.3;color:#f8fafc;">${heading}</h1>
              <p style="margin:0 0 12px;font-size:14px;line-height:1.6;color:#cbd5e1;">${greeting}</p>
              <p style="margin:0 0 22px;font-size:14px;line-height:1.6;color:#cbd5e1;">${bodyCopy}</p>
              <p style="margin:0 0 24px;">
                <a href="${safeUrl}" style="display:inline-block;padding:12px 22px;background:#0284c7;color:#ffffff;text-decoration:none;font-weight:600;font-size:14px;border-radius:8px;">${btnText}</a>
              </p>
              <p style="margin:0 0 8px;font-size:12px;color:#94a3b8;">If the button does not work, copy and paste this link into your browser:</p>
              <p style="margin:0 0 18px;font-size:12px;line-height:1.5;word-break:break-all;color:#38bdf8;">${safeUrl}</p>
              <p style="margin:0;font-size:12px;color:#94a3b8;">If you did not request this email, you can safely ignore it.</p>
            </td>
          </tr>
          <tr>
            <td style="padding:14px 24px;background:#131b2b;border-top:1px solid #334155;font-size:12px;color:#64748b;">
              D-TECH Services &bull; South African Grade 11 &amp; 12 CAPS Question API
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>`;

    const textGreeting = recipientName ? `Hi ${recipientName},` : 'Hi there,';
    const text = `${heading}\n\n${textGreeting}\n${bodyCopy}\n\nOpen this link to continue:\n${actionUrl}\n\nIf you did not request this email, you can safely ignore it.`;
    return { subject, html, text };
}

async function generateFirebaseActionLink(env, requestType, email, portalOrigin) {
    try {
        const token = await getGoogleAccessToken(env, GOOGLE_IDENTITYTOOLKIT_SCOPE);
        if (!token) {
            return { ok: false, error: 'Firebase admin credentials not configured.' };
        }
        const projectId = getFirebaseProjectId(env);
        const resp = await fetchWithTimeout(
            `https://identitytoolkit.googleapis.com/v1/projects/${encodeURIComponent(projectId)}/accounts:sendOobCode`,
            {
                method: 'POST',
                headers: {
                    Authorization: `Bearer ${token}`,
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    requestType,
                    email,
                    continueUrl: `${portalOrigin}/dashboard.html`,
                    returnOobLink: true,
                }),
            },
            10000
        );
        const data = await resp.json().catch(() => ({}));
        if (resp.ok && (!data || !data.oobLink)) {
            if (requestType === 'PASSWORD_RESET') {
                // Firebase Email Enumeration Protection returns HTTP 200 ({ kind, email }) without oobLink when the email does not exist.
                return { ok: false, notFound: true, error: 'EMAIL_NOT_FOUND' };
            }
            const keys = data && typeof data === 'object' ? Object.keys(data).join(',') : 'none';
            return { ok: false, error: `Identity Toolkit HTTP 200 without oobLink (keys: ${keys || 'none'})` };
        }
        if (!resp.ok || !data || !data.oobLink) {
            const msg = String(data?.error?.message || data?.message || `HTTP ${resp.status}`);
            if (msg.includes('EMAIL_NOT_FOUND')) {
                return { ok: false, notFound: true, error: msg };
            }
            if (msg.includes('INSUFFICIENT_PERMISSION')) {
                const saEmail = parseServiceAccountField(env.FIREBASE_CLIENT_EMAIL, 'client_email');
                if (saEmail && !saEmail.toLowerCase().endsWith(`@${projectId.toLowerCase()}.iam.gserviceaccount.com`)) {
                    return { ok: false, error: 'INSUFFICIENT_PERMISSION (service account project mismatch)' };
                }
            }
            return { ok: false, error: msg };
        }
        const parsed = new URL(data.oobLink);
        const customUrl = new URL('/auth-action', portalOrigin);
        for (const k of ['mode', 'oobCode', 'continueUrl', 'lang']) {
            const val = parsed.searchParams.get(k);
            if (val) customUrl.searchParams.set(k, val);
        }
        return { ok: true, link: customUrl.toString() };
    } catch (err) {
        return { ok: false, error: err?.message || 'Failed to generate action link.' };
    }
}

async function sendResendEmail(env, { to, subject, html, text }) {
    const apiKey = parseServiceAccountField(env && env.RESEND_API_KEY);
    if (!apiKey) {
        return { ok: false, configured: false, status: 503, error: 'RESEND_API_KEY not configured.' };
    }
    const fromAddr = parseServiceAccountField(env && env.EMAIL_FROM) || DEFAULT_EMAIL_FROM;
    try {
        const resp = await fetchWithTimeout(
            RESEND_API_URL,
            {
                method: 'POST',
                headers: {
                    Authorization: `Bearer ${apiKey}`,
                    Accept: 'application/json',
                    'Content-Type': 'application/json',
                    'User-Agent': 'dtech-caps-api-gateway/1.0 (+https://quiz-api.dtech-services.co.za)',
                },
                body: JSON.stringify({
                    from: fromAddr,
                    to: [to],
                    subject,
                    html,
                    text,
                }),
            },
            10000
        );
        const rawText = await resp.text().catch(() => '');
        let data = {};
        if (rawText) {
            try {
                data = JSON.parse(rawText);
            } catch (_) {
                data = {};
            }
        }
        if (!resp.ok) {
            return {
                ok: false,
                configured: true,
                status: resp.status,
                rateLimited: resp.status === 429,
                error: data?.message || data?.error || rawText.trim().slice(0, 160) || `Resend returned HTTP ${resp.status}`,
            };
        }
        return { ok: true, id: data?.id || null };
    } catch (err) {
        return {
            ok: false,
            configured: true,
            status: 502,
            error: err?.message || 'Failed to reach Resend API.',
        };
    }
}

async function consumeEmailRateLimit(env, bucketName, rpm, dailyQuota) {
    if (!env || !env.RATE_LIMITER) {
        return { allowed: true };
    }
    const now = new Date();
    const minKey = getMinuteKey(now);
    const dayKey = getDayKey(now);
    const stub = env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(bucketName));
    const resp = await stub.fetch('https://do/consume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            minute_key: minKey,
            rpm,
            billing_mode: 'monthly',
            period_key: dayKey,
            month_key: dayKey,
            period_quota: dailyQuota,
            monthly_quota: dailyQuota,
            requested_count: 1,
            seed_used: 0,
            allow_credit_overage: false,
        }),
    });
    return resp.json();
}

function toFirestoreValue(v) {
    if (v === null || v === undefined) {
        return { nullValue: null };
    }
    if (typeof v === 'boolean') {
        return { booleanValue: v };
    }
    if (typeof v === 'number') {
        if (!Number.isFinite(v)) {
            return { nullValue: null };
        }
        return Number.isInteger(v) ? { integerValue: String(v) } : { doubleValue: v };
    }
    if (typeof v === 'string') {
        return { stringValue: v };
    }
    if (Array.isArray(v)) {
        return { arrayValue: { values: v.map((item) => toFirestoreValue(item)) } };
    }
    if (typeof v === 'object') {
        return { mapValue: { fields: toFirestoreFields(v) } };
    }
    return { stringValue: String(v) };
}

function toFirestoreFields(obj) {
    const fields = {};
    if (!obj || typeof obj !== 'object') {
        return fields;
    }
    for (const [k, v] of Object.entries(obj)) {
        if (v !== undefined) {
            fields[k] = toFirestoreValue(v);
        }
    }
    return fields;
}

function fromFirestoreValue(val) {
    if (!val || typeof val !== 'object') return null;
    if ('nullValue' in val) return null;
    if ('booleanValue' in val) return Boolean(val.booleanValue);
    if ('integerValue' in val) return Number(val.integerValue);
    if ('doubleValue' in val) return Number(val.doubleValue);
    if ('stringValue' in val) return String(val.stringValue);
    if ('timestampValue' in val) return String(val.timestampValue);
    if ('arrayValue' in val) {
        return Array.isArray(val.arrayValue?.values) ? val.arrayValue.values.map((item) => fromFirestoreValue(item)) : [];
    }
    if ('mapValue' in val) {
        return fromFirestoreFields(val.mapValue?.fields || {});
    }
    return null;
}

function fromFirestoreFields(fields) {
    const out = {};
    if (!fields || typeof fields !== 'object') {
        return out;
    }
    for (const [k, v] of Object.entries(fields)) {
        out[k] = fromFirestoreValue(v);
    }
    return out;
}

function firestoreDocBaseUrl(env) {
    const projectId = getFirebaseProjectId(env);
    return `https://firestore.googleapis.com/v1/projects/${encodeURIComponent(projectId)}/databases/(default)/documents`;
}

async function firestoreUpsertUser(env, uid, data) {
    try {
        const token = await getGoogleAccessToken(env);
        if (!token) return false;
        const keys = Object.keys(data || {}).filter((k) => data[k] !== undefined);
        if (keys.length === 0) return true;
        const mask = keys.map((k) => `updateMask.fieldPaths=${encodeURIComponent(k)}`).join('&');
        const url = `${firestoreDocBaseUrl(env)}/users/${encodeURIComponent(uid)}?${mask}`;
        const resp = await fetchWithTimeout(
            url,
            {
                method: 'PATCH',
                headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
                body: JSON.stringify({ fields: toFirestoreFields(data) }),
            },
            8000
        );
        return resp.ok;
    } catch (_) {
        return false;
    }
}

async function firestoreGetUser(env, uid) {
    try {
        const token = await getGoogleAccessToken(env);
        if (!token) return null;
        const url = `${firestoreDocBaseUrl(env)}/users/${encodeURIComponent(uid)}`;
        const resp = await fetchWithTimeout(
            url,
            { method: 'GET', headers: { Authorization: `Bearer ${token}`, Accept: 'application/json' } },
            8000
        );
        if (!resp.ok) return null;
        const doc = await resp.json();
        return doc && doc.fields ? fromFirestoreFields(doc.fields) : null;
    } catch (_) {
        return null;
    }
}

async function firestoreWritePayment(env, uid, paymentId, data) {
    try {
        const token = await getGoogleAccessToken(env);
        if (!token) return false;
        const keys = Object.keys(data || {}).filter((k) => data[k] !== undefined);
        const mask = keys.map((k) => `updateMask.fieldPaths=${encodeURIComponent(k)}`).join('&');
        const url = `${firestoreDocBaseUrl(env)}/users/${encodeURIComponent(uid)}/payments/${encodeURIComponent(paymentId)}?${mask}`;
        const resp = await fetchWithTimeout(
            url,
            {
                method: 'PATCH',
                headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
                body: JSON.stringify({ fields: toFirestoreFields(data) }),
            },
            8000
        );
        return resp.ok;
    } catch (_) {
        return false;
    }
}

async function firestoreListPayments(env, uid) {
    try {
        const token = await getGoogleAccessToken(env);
        if (!token) return [];
        const url = `${firestoreDocBaseUrl(env)}/users/${encodeURIComponent(uid)}/payments?pageSize=50`;
        const resp = await fetchWithTimeout(
            url,
            { method: 'GET', headers: { Authorization: `Bearer ${token}`, Accept: 'application/json' } },
            8000
        );
        if (!resp.ok) return [];
        const data = await resp.json();
        const docs = Array.isArray(data?.documents) ? data.documents : [];
        const items = docs.map((d) => {
            const parsed = fromFirestoreFields(d.fields || {});
            if (!parsed.payment_id && d.name) {
                parsed.payment_id = String(d.name).split('/').pop();
            }
            return parsed;
        });
        return items.sort((a, b) => String(b.created_at || '').localeCompare(String(a.created_at || '')));
    } catch (_) {
        return [];
    }
}

const YOCO_SUCCESS_STATUSES = new Set(['succeeded', 'successful', 'completed']);
const YOCO_TERMINAL_FAIL_STATUSES = new Set(['cancelled', 'canceled', 'failed', 'expired']);

async function appendKvPaymentReceipt(env, uid, receipt) {
    if (!env || !env.API_KEYS_KV || !uid || !receipt) return;
    try {
        const key = `pay_hist:${uid}`;
        const existing = (await env.API_KEYS_KV.get(key, { type: 'json' })) || [];
        const list = Array.isArray(existing) ? existing : [];
        const targetId = String(receipt.payment_id || receipt.checkout_id || '').trim();
        const filtered = targetId
            ? list.filter((item) => String(item?.payment_id || item?.checkout_id || '').trim() !== targetId)
            : list;
        const next = [receipt, ...filtered]
            .sort((a, b) => String(b?.created_at || '').localeCompare(String(a?.created_at || '')))
            .slice(0, 50);
        await env.API_KEYS_KV.put(key, JSON.stringify(next), { expirationTtl: 31536000 });
    } catch (_) {
        // Non-fatal fallback history write
    }
}

async function listMergedPayments(env, uid) {
    const [fsItems, kvItems] = await Promise.all([
        firestoreListPayments(env, uid),
        env && env.API_KEYS_KV
            ? env.API_KEYS_KV.get(`pay_hist:${uid}`, { type: 'json' }).catch(() => [])
            : Promise.resolve([]),
    ]);
    const byId = new Map();
    for (const item of Array.isArray(kvItems) ? kvItems : []) {
        if (!item) continue;
        const key = String(item.payment_id || item.checkout_id || `${item.created_at || ''}:${item.amount_cents || ''}`);
        byId.set(key, item);
    }
    for (const item of Array.isArray(fsItems) ? fsItems : []) {
        if (!item) continue;
        const key = String(item.payment_id || item.checkout_id || `${item.created_at || ''}:${item.amount_cents || ''}`);
        byId.set(key, item);
    }
    return Array.from(byId.values()).sort((a, b) =>
        String(b?.created_at || '').localeCompare(String(a?.created_at || ''))
    );
}

async function trackUserPendingCheckout(env, uid, checkoutRecord) {
    if (!env || !env.API_KEYS_KV || !uid || !checkoutRecord || !checkoutRecord.checkout_id) return;
    try {
        const key = `yoco_user_pending:${uid}`;
        const existing = (await env.API_KEYS_KV.get(key, { type: 'json' })) || {};
        const prevIds = Array.isArray(existing.checkout_ids) ? existing.checkout_ids : [];
        const merged = [checkoutRecord.checkout_id, ...prevIds.filter((id) => id && id !== checkoutRecord.checkout_id)].slice(0, 5);
        await env.API_KEYS_KV.put(
            key,
            JSON.stringify({
                checkout_id: checkoutRecord.checkout_id,
                checkout_ids: merged,
                item_type: checkoutRecord.item_type || null,
                item_id: checkoutRecord.item_id || null,
                updated_at: checkoutRecord.created_at || new Date().toISOString(),
            }),
            { expirationTtl: 86400 }
        );
    } catch (_) {
        // Non-fatal pending tracker write
    }
}

async function untrackUserPendingCheckout(env, uid, resolvedIds) {
    if (!env || !env.API_KEYS_KV || !uid || !resolvedIds || resolvedIds.length === 0) return;
    try {
        const dropSet = new Set(resolvedIds);
        const key = `yoco_user_pending:${uid}`;
        const existing = await env.API_KEYS_KV.get(key, { type: 'json' });
        if (!existing) return;
        const prevIds = Array.isArray(existing.checkout_ids)
            ? existing.checkout_ids
            : existing.checkout_id
            ? [existing.checkout_id]
            : [];
        const remaining = prevIds.filter((id) => id && !dropSet.has(id));
        if (remaining.length === 0) {
            await env.API_KEYS_KV.delete(key);
        } else {
            await env.API_KEYS_KV.put(
                key,
                JSON.stringify({
                    ...existing,
                    checkout_id: remaining[0],
                    checkout_ids: remaining,
                    updated_at: new Date().toISOString(),
                }),
                { expirationTtl: 86400 }
            );
        }
    } catch (_) {
        // Ignore cleanup failure
    }
}

async function fulfillYocoOrder(env, params) {
    const checkoutId = String(params?.checkoutId || '').trim();
    const paymentId = String(params?.paymentId || checkoutId || '').trim();
    const meta = params?.metadata && typeof params.metadata === 'object' ? params.metadata : {};
    const expectedUid = String(params?.expectedUid || '').trim();
    const dedupeKey = checkoutId || paymentId;
    const dedupeStub = dedupeKey && env.RATE_LIMITER
        ? env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`yoco_evt:${dedupeKey}`))
        : null;
    const paymentDedupeStub = paymentId && paymentId !== dedupeKey && env.RATE_LIMITER
        ? env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`yoco_evt:${paymentId}`))
        : null;

    if (dedupeStub) {
        const statusRes = await (await dedupeStub.fetch('https://do/claim-status')).json();
        if (statusRes.burned) {
            if (checkoutId && env.API_KEYS_KV) {
                await env.API_KEYS_KV.delete(`yoco_co:${checkoutId}`).catch(() => {});
            }
            return {
                ok: true,
                duplicate: true,
                fulfilled: false,
                checkout_id: checkoutId || null,
                payment_id: paymentId || null,
            };
        }
    }
    if (paymentDedupeStub) {
        const payStatusRes = await (await paymentDedupeStub.fetch('https://do/claim-status')).json();
        if (payStatusRes.burned) {
            if (checkoutId && env.API_KEYS_KV) {
                await env.API_KEYS_KV.delete(`yoco_co:${checkoutId}`).catch(() => {});
            }
            return {
                ok: true,
                duplicate: true,
                fulfilled: false,
                checkout_id: checkoutId || null,
                payment_id: paymentId || null,
            };
        }
    }

    let pending = null;
    if (checkoutId && env.API_KEYS_KV) {
        pending = await env.API_KEYS_KV.get(`yoco_co:${checkoutId}`, { type: 'json' });
    }
    const src = pending || meta;
    const uid = String(src.uid || meta.uid || '').trim();
    const itemType = String(src.item_type || meta.item_type || '').trim();
    const itemId = String(src.item_id || meta.item_id || '').trim();
    const action = String(src.action || meta.action || 'purchase').trim();
    const expectedCents = Number(src.expected_amount_cents ?? meta.expected_amount_cents ?? 0);
    const metaKeyHash = String(src.key_hash || meta.key_hash || '').trim();

    if (!uid || !itemType || !itemId) {
        return { ok: false, status: 400, code: 'missing_order_metadata', message: 'Checkout metadata is missing required account/order fields.' };
    }
    if (expectedUid && uid !== expectedUid) {
        return { ok: false, status: 403, code: 'checkout_owner_mismatch', message: 'Checkout belongs to another account.' };
    }
    const paidCurrency = String(params?.paidCurrency || 'ZAR').toUpperCase();
    if (paidCurrency !== 'ZAR') {
        return { ok: false, status: 400, code: 'invalid_currency', message: 'Unsupported payment currency.' };
    }
    const paidAmountCents = Number(params?.paidAmountCents);
    if (!Number.isFinite(paidAmountCents) || paidAmountCents <= 0) {
        return { ok: false, status: 400, code: 'amount_mismatch', message: 'Paid amount must be a positive integer.' };
    }
    const minItemCents = itemType === 'credit_pack'
        ? Math.round(Number(CREDIT_PACKS[itemId]?.price_zar || 0) * 100)
        : 1000;
    if ((expectedCents > 0 && paidAmountCents < expectedCents) || (expectedCents <= 0 && paidAmountCents < minItemCents)) {
        return { ok: false, status: 400, code: 'amount_mismatch', message: 'Paid amount is less than expected checkout amount.' };
    }

    const uidMap = await env.API_KEYS_KV.get(`uid:${uid}`, { type: 'json' });
    let activeKeyHash = (uidMap && uidMap.key_hash) || metaKeyHash;
    let existing = activeKeyHash ? await env.API_KEYS_KV.get(`key:${activeKeyHash}`, { type: 'json' }) : null;
    if (!existing) {
        const fsUser = await firestoreGetUser(env, uid);
        if (fsUser && fsUser.active_key_hash) {
            const fallbackRec = await env.API_KEYS_KV.get(`key:${fsUser.active_key_hash}`, { type: 'json' });
            if (fallbackRec) {
                activeKeyHash = String(fsUser.active_key_hash);
                existing = fallbackRec;
            }
        }
    }
    if (!existing || !activeKeyHash) {
        return { ok: false, status: 404, code: 'account_key_not_found', message: 'Account API key not found for fulfillment.' };
    }

    const now = new Date();
    const nowMs = now.getTime();
    const nowIso = now.toISOString();
    const quoteCheck = calculateCheckoutQuote(existing, itemType, itemId, now);
    const itemLabel = pending?.item_label || meta.item_label || quoteCheck.item_label || itemId;
    const creditsToAdd = Number(pending?.credits_to_add ?? meta.credits_to_add ?? quoteCheck.credits_to_add ?? 0);

    if (itemType === 'plan') {
        const targetTier = PLAN_TIERS[itemId];
        if (!targetTier || !PURCHASABLE_PLANS.includes(itemId)) {
            return { ok: false, status: 400, code: 'invalid_plan', message: `Unknown plan '${itemId}'.` };
        }
    } else if (itemType === 'credit_pack') {
        if (!(itemId in CREDIT_PACKS)) {
            return { ok: false, status: 400, code: 'invalid_credit_pack', message: `Unknown credit pack '${itemId}'.` };
        }
    } else {
        return { ok: false, status: 400, code: 'invalid_item_type', message: `Unknown checkout item type '${itemType}'.` };
    }

    // Burn idempotency lock only after validation passes; rollback on transient write failure.
    let burnedPrimary = false;
    let burnedSecondary = false;
    if (dedupeStub) {
        const burnRes = await (await dedupeStub.fetch('https://do/claim-burn', { method: 'POST' })).json();
        if (!burnRes.burned) {
            if (checkoutId) {
                await env.API_KEYS_KV.delete(`yoco_co:${checkoutId}`).catch(() => {});
            }
            return {
                ok: true,
                duplicate: true,
                fulfilled: false,
                checkout_id: checkoutId || null,
                payment_id: paymentId || null,
            };
        }
        burnedPrimary = true;
    }
    if (paymentDedupeStub) {
        const payBurnRes = await (await paymentDedupeStub.fetch('https://do/claim-burn', { method: 'POST' })).json();
        if (!payBurnRes.burned) {
            if (burnedPrimary && dedupeStub) {
                await dedupeStub.fetch('https://do/claim-unburn', { method: 'POST' }).catch(() => {});
            }
            if (checkoutId) {
                await env.API_KEYS_KV.delete(`yoco_co:${checkoutId}`).catch(() => {});
            }
            return {
                ok: true,
                duplicate: true,
                fulfilled: false,
                checkout_id: checkoutId || null,
                payment_id: paymentId || null,
            };
        }
        burnedSecondary = true;
    }

    try {
        if (itemType === 'plan') {
            const targetTier = PLAN_TIERS[itemId];
            const prevDurationDays = PLAN_TIERS[existing.plan]?.duration_days || 30;
            const targetDurationDays = targetTier.duration_days || 30;
            const durationMs = targetDurationDays * 86400 * 1000;
            const prevExpMs = existing.pass_expires_at ? Date.parse(existing.pass_expires_at) : 0;
            let nextExpMs = nowMs + durationMs;
            if (action === 'renew' && !Number.isNaN(prevExpMs) && prevExpMs > nowMs) {
                nextExpMs = prevExpMs + durationMs;
            } else if (action === 'upgrade' && !Number.isNaN(prevExpMs) && prevExpMs > nowMs) {
                nextExpMs = prevDurationDays > targetDurationDays
                    ? (nowMs + durationMs)
                    : Math.max(prevExpMs, nowMs + durationMs);
            }
            existing.plan = itemId;
            existing.custom_quota = null;
            existing.custom_monthly_quota = null;
            existing.allow_credit_overage = true;
            existing.expires_at = null;
            existing.auto_expires = false;
            existing.pass_started_at = (action === 'purchase' || Number.isNaN(prevExpMs) || prevExpMs <= nowMs)
                ? nowIso
                : (existing.pass_started_at || nowIso);
            existing.pass_expires_at = new Date(nextExpMs).toISOString();
            existing.pass_paid_zar = Number(targetTier.price_zar || 0);
            existing.last_credit_note = `Purchase: ${itemLabel} (${action})`;
        } else if (itemType === 'credit_pack') {
            const stub = getKeyLimiterStub(env, activeKeyHash);
            const cResp = await stub.fetch('https://do/credits/adjust', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ delta: creditsToAdd, mode: 'add' }),
            });
            const cData = await cResp.json();
            existing.credits_mirror = Number(cData.credits_balance || 0);
            existing.credits_expires_at = new Date(nowMs + CREDIT_VALIDITY_DAYS * 86400 * 1000).toISOString();
            existing.last_credit_note = `Purchase: ${itemLabel}`;
            const tierNow = resolveTierConfig(existing, nowMs);
            if (existing.plan === 'free' || tierNow.pass_expired) {
                existing.plan = 'credits';
                existing.pass_started_at = null;
                existing.pass_expires_at = null;
                existing.pass_paid_zar = null;
            }
        }

        existing.updated_at = nowIso;
        await env.API_KEYS_KV.put(`key:${activeKeyHash}`, JSON.stringify(existing), buildKeyKvOptions(existing));
    } catch (writeErr) {
        if (burnedPrimary && dedupeStub) {
            await dedupeStub.fetch('https://do/claim-unburn', { method: 'POST' }).catch(() => {});
        }
        if (burnedSecondary && paymentDedupeStub) {
            await paymentDedupeStub.fetch('https://do/claim-unburn', { method: 'POST' }).catch(() => {});
        }
        return {
            ok: false,
            status: 500,
            code: 'fulfillment_write_failed',
            message: writeErr?.message || 'Failed to persist order fulfillment.',
        };
    }

    if (checkoutId) {
        await env.API_KEYS_KV.delete(`yoco_co:${checkoutId}`).catch(() => {});
    }

    const finalTier = resolveTierConfig(existing, nowMs);
    const finalPeriodKey = getPeriodKeyForMode(finalTier.billing_mode, now);
    const finalState = await getAuthoritativeState(env, activeKeyHash, finalPeriodKey, existing.credits_mirror || 0);
    const accountId = resolveAccountId(existing, activeKeyHash);
    const finalAmountCents = Number(paidAmountCents || expectedCents || 0);
    const receipt = {
        payment_id: paymentId || checkoutId,
        checkout_id: checkoutId || null,
        account_id: accountId,
        item_type: itemType,
        item_id: itemId,
        item_label: itemLabel,
        action,
        amount_cents: finalAmountCents,
        amount_zar: Number((finalAmountCents / 100).toFixed(2)),
        currency: 'ZAR',
        credits_added: creditsToAdd,
        status: 'succeeded',
        mode: String(params?.mode || 'live'),
        created_at: String(params?.createdDate || nowIso),
    };

    await Promise.all([
        appendKvPaymentReceipt(env, uid, receipt),
        firestoreUpsertUser(env, uid, formatUserSyncPayload(existing, activeKeyHash, finalTier, finalState)),
        firestoreWritePayment(env, uid, paymentId || checkoutId, receipt),
    ]);

    return {
        ok: true,
        duplicate: false,
        fulfilled: true,
        account_id: accountId,
        plan: existing.plan,
        effective_plan: finalTier.plan,
        pass_expires_at: existing.pass_expires_at || null,
        credits_balance: finalState.credits_balance,
        receipt,
    };
}

async function reconcileUserYocoCheckouts(env, uid, requestedCheckoutId = '') {
    const result = {
        checked: 0,
        fulfilled: [],
        duplicates: [],
        already_fulfilled: [],
        failed: [],
        pending: [],
        errors: [],
    };
    if (!env || !env.YOCO_SECRET_KEY || !env.API_KEYS_KV || !uid) {
        return result;
    }

    const candidateSet = new Set();
    const reqId = String(requestedCheckoutId || '').trim();
    if (reqId) candidateSet.add(reqId);

    const userPending = await env.API_KEYS_KV.get(`yoco_user_pending:${uid}`, { type: 'json' }).catch(() => null);
    if (userPending) {
        if (userPending.checkout_id) candidateSet.add(String(userPending.checkout_id).trim());
        if (Array.isArray(userPending.checkout_ids)) {
            for (const id of userPending.checkout_ids) {
                if (id) candidateSet.add(String(id).trim());
            }
        }
    }

    // Recover older checkouts created before userPending/sessionStorage tracking existed.
    if (candidateSet.size === 0 && typeof env.API_KEYS_KV.list === 'function') {
        try {
            const listed = await env.API_KEYS_KV.list({ prefix: 'yoco_co:', limit: 20 });
            const keys = Array.isArray(listed?.keys) ? listed.keys : [];
            const records = await Promise.all(
                keys.map((k) => env.API_KEYS_KV.get(k.name, { type: 'json' }).catch(() => null))
            );
            for (const rec of records) {
                if (rec && String(rec.uid || '').trim() === uid && rec.checkout_id) {
                    candidateSet.add(String(rec.checkout_id).trim());
                }
            }
        } catch (_) {
            // Ignore list errors on KV
        }
    }

    const candidates = Array.from(candidateSet).filter(Boolean).slice(0, 5);
    const resolvedIds = [];

    for (const coId of candidates) {
        result.checked += 1;
        try {
            const coMeta = await env.API_KEYS_KV.get(`yoco_co:${coId}`, { type: 'json' }).catch(() => null);
            if (coMeta && coMeta.uid && String(coMeta.uid).trim() !== uid) {
                result.errors.push({ checkout_id: coId, code: 'checkout_owner_mismatch' });
                continue;
            }
            const resp = await fetchWithTimeout(
                `${YOCO_CHECKOUTS_URL}/${encodeURIComponent(coId)}`,
                {
                    method: 'GET',
                    headers: {
                        Authorization: `Bearer ${String(env.YOCO_SECRET_KEY).trim()}`,
                    },
                },
                10000
            );
            const co = await resp.json().catch(() => ({}));
            if (!resp.ok || !co) {
                if (resp.status === 404 && coMeta && String(coMeta.uid || '').trim() === uid) {
                    resolvedIds.push(coId);
                    await env.API_KEYS_KV.delete(`yoco_co:${coId}`).catch(() => {});
                }
                result.errors.push({ checkout_id: coId, status: resp.status });
                continue;
            }

            const ownerUid = String(co?.metadata?.uid || coMeta?.uid || '').trim();
            if (ownerUid !== uid) {
                result.errors.push({ checkout_id: coId, code: 'checkout_owner_mismatch' });
                continue;
            }

            const coStatus = String(co.status || '').trim().toLowerCase();
            if (YOCO_SUCCESS_STATUSES.has(coStatus)) {
                const outcome = await fulfillYocoOrder(env, {
                    checkoutId: coId,
                    paymentId: String(co.paymentId || co.payment_id || co.id || coId),
                    paidAmountCents: Number(co.amount || 0),
                    paidCurrency: String(co.currency || 'ZAR'),
                    mode: String(co.mode || 'live'),
                    createdDate: co.createdDate,
                    metadata: co.metadata || {},
                    expectedUid: uid,
                });
                if (outcome.ok) {
                    resolvedIds.push(coId);
                    if (outcome.fulfilled) {
                        result.fulfilled.push(outcome);
                    } else if (outcome.duplicate) {
                        result.duplicates.push(coId);
                        const paymentsList = await listMergedPayments(env, uid);
                        const matchedReceipt = paymentsList.find(
                            (p) => (p && p.checkout_id && String(p.checkout_id) === coId)
                                || (p && outcome.payment_id && p.payment_id && String(p.payment_id) === String(outcome.payment_id))
                        ) || null;
                        result.already_fulfilled.push({ checkout_id: coId, receipt: matchedReceipt });
                    }
                } else {
                    result.errors.push({ checkout_id: coId, code: outcome.code, message: outcome.message });
                }
            } else if (YOCO_TERMINAL_FAIL_STATUSES.has(coStatus)) {
                resolvedIds.push(coId);
                await env.API_KEYS_KV.delete(`yoco_co:${coId}`).catch(() => {});
                result.failed.push({
                    checkout_id: coId,
                    status: coStatus,
                    item_type: coMeta?.item_type || co?.metadata?.item_type || null,
                    item_id: coMeta?.item_id || co?.metadata?.item_id || null,
                    item_label: coMeta?.item_label || co?.metadata?.item_label || null,
                    amount_zar: Number(co.amount || coMeta?.expected_amount_cents || 0) / 100,
                });
            } else {
                result.pending.push({ checkout_id: coId, status: coStatus || 'pending' });
            }
        } catch (err) {
            result.errors.push({ checkout_id: coId, message: err?.message || 'verify_failed' });
        }
    }

    if (resolvedIds.length > 0) {
        await untrackUserPendingCheckout(env, uid, resolvedIds);
    }

    return result;
}

function getHeaderCaseInsensitive(headers, name) {
    if (!headers) return '';
    if (typeof headers.get === 'function') {
        return headers.get(name) || '';
    }
    const target = name.toLowerCase();
    for (const [k, v] of Object.entries(headers)) {
        if (k.toLowerCase() === target) {
            return String(v || '');
        }
    }
    return '';
}

export async function verifyYocoWebhookSignature(rawBody, headers, secret, nowSec = Math.floor(Date.now() / 1000)) {
    try {
        const msgId = getHeaderCaseInsensitive(headers, 'webhook-id').trim();
        const msgTsStr = getHeaderCaseInsensitive(headers, 'webhook-timestamp').trim();
        const sigHeader = getHeaderCaseInsensitive(headers, 'webhook-signature').trim();
        if (!msgId || !msgTsStr || !sigHeader || !secret) {
            return false;
        }
        const msgTs = Number(msgTsStr);
        if (!Number.isFinite(msgTs) || Math.abs(nowSec - msgTs) > YOCO_WEBHOOK_TOLERANCE_SECONDS) {
            return false;
        }
        const cleanSecret = String(secret).trim();
        const rawSecretB64 = cleanSecret.startsWith('whsec_') ? cleanSecret.slice(6) : cleanSecret;
        const keyBytes = base64ToBytes(rawSecretB64);
        const hmacKey = await crypto.subtle.importKey(
            'raw',
            keyBytes,
            { name: 'HMAC', hash: 'SHA-256' },
            false,
            ['sign']
        );
        const signedContent = `${msgId}.${msgTsStr}.${String(rawBody || '')}`;
        const sigBuf = await crypto.subtle.sign('HMAC', hmacKey, new TextEncoder().encode(signedContent));
        const expectedB64 = bytesToBase64(new Uint8Array(sigBuf));

        for (const entry of sigHeader.split(/\s+/)) {
            const commaIdx = entry.indexOf(',');
            if (commaIdx <= 0) continue;
            const version = entry.slice(0, commaIdx);
            const sig = entry.slice(commaIdx + 1);
            if (version === 'v1' && await timingSafeEqualAsync(sig, expectedB64)) {
                return true;
            }
        }
        return false;
    } catch (_) {
        return false;
    }
}

function buildQuoteMapForRecord(record, now = new Date()) {
    const plans = {};
    for (const id of PURCHASABLE_PLANS) {
        plans[id] = calculateCheckoutQuote(record, 'plan', id, now);
    }
    const credit_packs = {};
    for (const id of Object.keys(CREDIT_PACKS)) {
        credit_packs[id] = calculateCheckoutQuote(record, 'credit_pack', id, now);
    }
    return { plans, credit_packs };
}

function formatUserSyncPayload(record, keyHash, tier, state) {
    return {
        uid: record.firebase_uid || null,
        account_id: resolveAccountId(record, keyHash),
        email: record.owner_email || null,
        name: record.owner_name || null,
        active_key_hash: keyHash,
        active_key_prefix: record.key_prefix,
        configured_plan: record.plan || 'free',
        effective_plan: tier ? tier.plan : record.plan || 'free',
        billing_mode: tier ? tier.billing_mode : 'weekly',
        pass_started_at: record.pass_started_at || null,
        pass_expires_at: record.pass_expires_at || null,
        pass_paid_zar: record.pass_paid_zar !== undefined && record.pass_paid_zar !== null ? Number(record.pass_paid_zar) : null,
        credits_balance: state ? Number(state.credits_balance || 0) : Number(record.credits_mirror || 0),
        credits_expires_at: record.credits_expires_at || null,
        updated_at: new Date().toISOString(),
        created_at: record.created_at || new Date().toISOString(),
    };
}

function computeRemainingForTier(tier, used, creditsBalance) {
    if (tier.billing_mode === 'credits') {
        return tier.credits_expired ? 0 : Math.max(0, Number(creditsBalance || 0));
    }
    if (tier.period_quota < 0) {
        return -1;
    }
    return Math.max(0, tier.period_quota - Number(used || 0));
}

function buildKeyKvOptions(record) {
    if (record && record.plan === 'free' && record.expires_at && !record.firebase_uid) {
        const expMs = Date.parse(record.expires_at);
        if (!Number.isNaN(expMs)) {
            return { expirationTtl: Math.max(60, Math.ceil((expMs - Date.now()) / 1000)) };
        }
        return { expirationTtl: FREE_KEY_TTL_SECONDS };
    }
    return undefined;
}

function getClientIp(request) {
    return (
        request.headers.get('CF-Connecting-IP') ||
        (request.headers.get('X-Forwarded-For') || '').split(',')[0] ||
        'unknown'
    ).trim();
}

function requireDemoOrigin(request, env, corsHeaders) {
    const origin = (request.headers.get('Origin') || '').trim();
    const allowedSet = getAllowedOrigins(env, false);
    if (!origin || !allowedSet.has(origin)) {
        return errorResponse(
            'Live demo endpoints are restricted to the D-TECH Playground. Request a Sandbox key for backend REST API access.',
            403,
            'demo_origin_required',
            {},
            {},
            corsHeaders
        );
    }
    return null;
}

async function serveCachedCatalog({ env, ctx, upstreamBase, search, reqId, corsHeaders, rpmLimit, rpmRemaining }) {
    const rawParams = new URLSearchParams(String(search || '').replace(/^\?/, ''));
    const canonParams = new URLSearchParams();
    for (const k of ['grade', 'subject']) {
        const v = (rawParams.get(k) || '').trim().toLowerCase();
        if (v) canonParams.set(k, v);
    }
    const canonQs = canonParams.toString();
    const canonSearch = canonQs ? `?${canonQs}` : '';

    const cache = typeof caches !== 'undefined' && caches.default ? caches.default : null;
    const cacheKey = new Request(`https://internal-cache.dtech/v1/catalog${canonSearch}`, { method: 'GET' });
    if (cache) {
        const cachedResp = await cache.match(cacheKey);
        if (cachedResp) {
            const hitHeaders = new Headers(cachedResp.headers);
            Object.entries(SECURITY_HEADERS).forEach(([k, v]) => hitHeaders.set(k, v));
            Object.entries(NO_STORE_HEADERS).forEach(([k, v]) => hitHeaders.set(k, v));
            Object.entries(corsHeaders).forEach(([k, v]) => hitHeaders.set(k, v));
            hitHeaders.set('X-DTech-Cache', 'HIT');
            if (rpmLimit !== null && rpmLimit !== undefined) {
                hitHeaders.set('X-RateLimit-Limit', String(rpmLimit));
                hitHeaders.set('X-RateLimit-Remaining', String(rpmRemaining));
            }
            return new Response(cachedResp.body, { status: cachedResp.status, headers: hitHeaders });
        }
    }

    try {
        const upstreamResp = await fetchWithTimeout(
            `${upstreamBase}/v1/catalog${canonSearch}`,
            {
                method: 'GET',
                headers: buildUpstreamHeaders(env, false, reqId),
            },
            UPSTREAM_CATALOG_TIMEOUT_MS
        );
        const bodyText = await upstreamResp.text();
        if (cache && upstreamResp.ok) {
            const cacheEntry = new Response(bodyText, {
                status: upstreamResp.status,
                headers: {
                    'Content-Type': upstreamResp.headers.get('Content-Type') || 'application/json; charset=utf-8',
                    'Cache-Control': `public, max-age=${CATALOG_CACHE_TTL_SECONDS}`,
                },
            });
            if (ctx && typeof ctx.waitUntil === 'function') {
                ctx.waitUntil(cache.put(cacheKey, cacheEntry));
            } else {
                await cache.put(cacheKey, cacheEntry);
            }
        }
        const outHeaders = {
            'Content-Type': upstreamResp.headers.get('Content-Type') || 'application/json; charset=utf-8',
            'X-DTech-Cache': 'MISS',
            ...SECURITY_HEADERS,
            ...NO_STORE_HEADERS,
            ...corsHeaders,
        };
        if (rpmLimit !== null && rpmLimit !== undefined) {
            outHeaders['X-RateLimit-Limit'] = String(rpmLimit);
            outHeaders['X-RateLimit-Remaining'] = String(rpmRemaining);
        }
        return new Response(bodyText, { status: upstreamResp.status, headers: outHeaders });
    } catch (err) {
        if (err && err.isTimeout) {
            return errorResponse('Catalog upstream timed out.', 504, 'gateway_timeout', {}, {}, corsHeaders);
        }
        return errorResponse(`Failed to reach catalog upstream: ${err.message}`, 502, 'upstream_unreachable', {}, {}, corsHeaders);
    }
}

function getUidLockStub(env, uid) {
    return env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`uid_lock:${uid}`));
}

async function acquireUidLock(env, uid, ttlMs = 15000) {
    if (!env || !env.RATE_LIMITER || !uid) return true;
    const resp = await getUidLockStub(env, uid).fetch('https://do/lock/acquire', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ttl_ms: ttlMs }),
    });
    const data = await resp.json().catch(() => ({}));
    return Boolean(data.acquired);
}

async function releaseUidLock(env, uid) {
    if (!env || !env.RATE_LIMITER || !uid) return;
    await getUidLockStub(env, uid).fetch('https://do/lock/release', { method: 'POST' }).catch(() => {});
}

function getKeyLimiterStub(env, keyHash) {
    return env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`key:${keyHash}`));
}

async function getAuthoritativeState(env, keyHash, periodKey, fallbackCredits = 0) {
    if (env && env.RATE_LIMITER) {
        const stub = getKeyLimiterStub(env, keyHash);
        const resp = await stub.fetch(
            `https://do/usage?period_key=${encodeURIComponent(periodKey)}&seed_used=0`
        );
        const data = await resp.json();
        return {
            used: Number(data.used || 0),
            credits_balance: Number(data.credits_balance ?? fallbackCredits ?? 0),
            credits_lifetime_added: Number(data.credits_lifetime_added || 0),
            credits_lifetime_used: Number(data.credits_lifetime_used || 0),
        };
    }
    const kvSeedRaw = env && env.API_KEYS_KV ? await env.API_KEYS_KV.get(`usage:${keyHash}:${periodKey}`) : '0';
    return {
        used: Number(kvSeedRaw || 0),
        credits_balance: Number(fallbackCredits || 0),
        credits_lifetime_added: 0,
        credits_lifetime_used: 0,
    };
}

async function authenticateApiKey(request, env, corsHeaders) {
    if (!env || !env.API_KEYS_KV) {
        return {
            ok: false,
            response: errorResponse(
                'Authentication service is temporarily unavailable.',
                503,
                'auth_unavailable',
                {},
                {},
                corsHeaders
            ),
        };
    }

    const rawKey = extractApiKey(request);
    if (!rawKey) {
        return {
            ok: false,
            response: errorResponse(
                'API key required. Pass your key via X-API-Key or Authorization: Bearer <key>.',
                401,
                'missing_api_key',
                {},
                {},
                corsHeaders
            ),
        };
    }

    const keyHash = await sha256Hex(rawKey);
    const record = await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' });
    if (!record) {
        return {
            ok: false,
            response: errorResponse('Invalid API key.', 401, 'invalid_api_key', {}, {}, corsHeaders),
        };
    }

    if (record.key_hash) {
        const hashMatches = await timingSafeEqualAsync(keyHash, record.key_hash);
        if (!hashMatches) {
            return {
                ok: false,
                response: errorResponse('Invalid API key.', 401, 'invalid_api_key', {}, {}, corsHeaders),
            };
        }
    }

    if (record.active === false) {
        return {
            ok: false,
            response: errorResponse('This API key has been suspended or revoked.', 403, 'key_revoked', {}, {}, corsHeaders),
        };
    }

    if (record.expires_at) {
        const expMs = Date.parse(record.expires_at);
        if (!Number.isNaN(expMs) && Date.now() > expMs) {
            return {
                ok: false,
                response: errorResponse(
                    `This API key expired on ${record.expires_at}.`,
                    403,
                    'key_expired',
                    {},
                    {},
                    corsHeaders
                ),
            };
        }
    }

    return { ok: true, keyHash, record, tier: resolveTierConfig(record) };
}

async function enforceDoRateAndQuota(env, auth, requestedCount) {
    if (!env || !env.RATE_LIMITER) {
        return {
            ok: false,
            response: errorResponse(
                'Rate limiter service is temporarily unavailable.',
                503,
                'rate_limiter_unavailable',
                {},
                {},
                auth.corsHeaders
            ),
        };
    }
    const now = new Date();
    const minKey = getMinuteKey(now);
    const periodKey = getPeriodKeyForMode(auth.tier.billing_mode, now);

    const stub = getKeyLimiterStub(env, auth.keyHash);
    const doResp = await stub.fetch('https://do/consume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            minute_key: minKey,
            rpm: auth.tier.rpm,
            billing_mode: auth.tier.billing_mode,
            period_key: periodKey,
            month_key: periodKey,
            period_quota: auth.tier.period_quota,
            monthly_quota: auth.tier.period_quota,
            requested_count: requestedCount,
            seed_used: 0,
            allow_credit_overage: auth.tier.allow_credit_overage,
            credits_expired: Boolean(auth.tier.credits_expired),
        }),
    });
    const res = await doResp.json();
    if (!res.allowed) {
        if (res.reason === 'rate_limited') {
            return {
                ok: false,
                response: errorResponse(
                    `Rate limit exceeded (${auth.tier.rpm} requests/minute for '${auth.tier.label}'). Please retry shortly.`,
                    429,
                    'rate_limited',
                    { limit_per_minute: auth.tier.rpm },
                    { 'Retry-After': '60', 'X-RateLimit-Limit': String(auth.tier.rpm), 'X-RateLimit-Remaining': '0' },
                    auth.corsHeaders
                ),
            };
        }
        if (res.reason === 'insufficient_credits') {
            const bal = Number(res.credits_balance || 0);
            const msg = res.credits_expired
                ? 'Your prepaid credits have expired. Top up credits or switch plans.'
                : `Insufficient prepaid credits (${bal} remaining, ${requestedCount} required). Top up credits or switch plans.`;
            return {
                ok: false,
                response: errorResponse(
                    msg,
                    429,
                    'insufficient_credits',
                    {
                        billing_mode: 'credits',
                        plan: auth.tier.plan,
                        credits_balance: bal,
                        credits_expired: Boolean(res.credits_expired),
                        required: requestedCount,
                    },
                    {
                        'X-Plan': auth.tier.plan,
                        'X-Billing-Mode': 'credits',
                        'X-Quota-Period': 'credits',
                        'X-Quota-Limit': String(auth.tier.period_quota),
                        'X-Quota-Used': String(Number(res.used || 0)),
                        'X-Quota-Remaining': String(bal),
                        'X-Credits-Balance': String(bal),
                    },
                    auth.corsHeaders
                ),
            };
        }
        if (res.reason === 'payg_cap_exceeded') {
            const rem = Number(res.remaining || 0);
            const curUsed = Number(res.used || 0);
            const bal = Number(res.credits_balance || 0);
            return {
                ok: false,
                response: errorResponse(
                    `Pay-As-You-Go safety cap exceeded (${curUsed}/${auth.tier.period_quota} questions used in ${periodKey}, ${rem} remaining).`,
                    429,
                    'payg_cap_exceeded',
                    {
                        billing_mode: 'payg',
                        period: periodKey,
                        plan: auth.tier.plan,
                        period_quota: auth.tier.period_quota,
                        used: curUsed,
                        remaining: rem,
                    },
                    {
                        'X-Plan': auth.tier.plan,
                        'X-Billing-Mode': 'payg',
                        'X-Quota-Period': periodKey,
                        'X-Quota-Limit': String(auth.tier.period_quota),
                        'X-Quota-Used': String(curUsed),
                        'X-Quota-Remaining': String(rem),
                        'X-Credits-Balance': String(bal),
                    },
                    auth.corsHeaders
                ),
            };
        }
        const rem = Number(res.remaining || 0);
        const curUsed = Number(res.used || 0);
        const bal = Number(res.credits_balance || 0);
        const periodWord = auth.tier.billing_mode === 'weekly' ? 'Weekly' : 'Monthly';
        return {
            ok: false,
            response: errorResponse(
                `${periodWord} quota exceeded (${curUsed}/${auth.tier.period_quota} questions used in ${periodKey}, ${rem} remaining, ${bal} overage credits available).`,
                429,
                'quota_exceeded',
                {
                    billing_mode: auth.tier.billing_mode,
                    period: periodKey,
                    plan: auth.tier.plan,
                    period_quota: auth.tier.period_quota,
                    monthly_quota: auth.tier.period_quota,
                    used: curUsed,
                    remaining: rem,
                    credits_balance: bal,
                },
                {
                    'X-Plan': auth.tier.plan,
                    'X-Billing-Mode': auth.tier.billing_mode,
                    'X-Quota-Period': periodKey,
                    'X-Quota-Limit': String(auth.tier.period_quota),
                    'X-Quota-Used': String(curUsed),
                    'X-Quota-Remaining': String(rem),
                    'X-Credits-Balance': String(bal),
                },
                auth.corsHeaders
            ),
        };
    }

    return {
        ok: true,
        periodKey,
        monthKey: periodKey,
        rpmRemaining: Number(res.rpm_remaining ?? 0),
        reservedUsed: Number(res.used ?? 0),
        creditsBalance: Number(res.credits_balance ?? 0),
        chargedQuota: Number(res.charged_quota ?? requestedCount),
        chargedCredits: Number(res.charged_credits ?? 0),
    };
}

async function handleAdminRequest(request, env, url) {
    const adminCors = evaluateCors(request, env, { isAdmin: true, allowAuthHeaders: false });
    const adminJson = (body, status = 200, extraHeaders = {}) =>
        jsonResponse(body, status, { ...NO_STORE_HEADERS, ...extraHeaders }, adminCors.headers);
    const adminError = (message, status, errorCode, extra = {}, extraHeaders = {}) =>
        errorResponse(message, status, errorCode, extra, extraHeaders, adminCors.headers);

    if (!adminCors.allowed) {
        return adminError('Cross-origin admin request forbidden.', 403, 'forbidden_admin_origin');
    }

    if (!env || !env.ADMIN_SECRET || !env.API_KEYS_KV) {
        return adminError('Admin service is currently unavailable.', 503, 'admin_not_configured');
    }

    const clientIp = (
        request.headers.get('CF-Connecting-IP') ||
        (request.headers.get('X-Forwarded-For') || '').split(',')[0] ||
        'unknown'
    ).trim();
    const ipHash = await sha256Hex(clientIp);
    const ipStub = env.RATE_LIMITER
        ? env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`admin_ip:${ipHash}`))
        : null;

    if (ipStub) {
        const chk = await (await ipStub.fetch('https://do/admin-fail-check', { method: 'POST' })).json();
        if (chk.locked) {
            return adminError(
                'Too many failed admin authentication attempts. Please retry later.',
                429,
                'admin_rate_limited',
                { retry_after_seconds: chk.retry_after_seconds },
                { 'Retry-After': String(chk.retry_after_seconds) }
            );
        }
    }

    const providedAdmin = request.headers.get('X-Admin-Secret') || '';
    if (!providedAdmin) {
        return adminError('Missing X-Admin-Secret header.', 401, 'missing_admin_secret');
    }

    const adminValid = await timingSafeEqualAsync(providedAdmin, env.ADMIN_SECRET);
    if (!adminValid) {
        if (ipStub) {
            const rec = await (
                await ipStub.fetch('https://do/admin-fail-record', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ max_failures: ADMIN_MAX_FAILURES, lockout_seconds: ADMIN_LOCKOUT_SECONDS }),
                })
            ).json();
            if (rec.locked) {
                return adminError(
                    'Too many failed admin authentication attempts. Please retry later.',
                    429,
                    'admin_rate_limited',
                    { retry_after_seconds: rec.retry_after_seconds },
                    { 'Retry-After': String(rec.retry_after_seconds) }
                );
            }
        }
        return adminError('Invalid X-Admin-Secret.', 403, 'invalid_admin_secret');
    }

    if (ipStub) {
        await ipStub.fetch('https://do/admin-fail-clear', { method: 'POST' });
    }

    const path = url.pathname;
    const now = new Date();
    const monthKey = getMonthKey(now);
    const weekKey = getIsoWeekKey(now);

    if (path === '/v1/admin/plans' && request.method === 'GET') {
        return adminJson({
            plans: PLAN_TIERS,
            credit_packs: CREDIT_PACKS,
            payg_pricing: PAYG_PRICING,
        });
    }

    if (path === '/v1/admin/keys' && request.method === 'GET') {
        const rawLimit = Number(url.searchParams.get('limit') || 40);
        const pageLimit = Number.isInteger(rawLimit) && rawLimit >= 1 && rawLimit <= 50 ? rawLimit : 40;
        const cursorParam = (url.searchParams.get('cursor') || '').trim() || undefined;
        const page = await env.API_KEYS_KV.list({ prefix: 'key:', limit: pageLimit, cursor: cursorParam });
        const listed = Array.isArray(page?.keys) ? page.keys.slice(0, pageLimit) : [];
        const rows = await Promise.all(
            listed.map(async (entry) => {
                const keyHash = entry.name.slice(4);
                const rec = await env.API_KEYS_KV.get(entry.name, { type: 'json' });
                if (!rec) return null;
                const tier = resolveTierConfig(rec);
                const periodKey = getPeriodKeyForMode(tier.billing_mode, now);
                const state = await getAuthoritativeState(env, keyHash, periodKey, rec.credits_mirror || 0);
                const remaining = computeRemainingForTier(tier, state.used, state.credits_balance);
                const payg = tier.billing_mode === 'payg'
                    ? calculatePaygCost(state.used, tier.payg_rate_zar)
                    : null;
                return {
                    account_id: resolveAccountId(rec, keyHash),
                    key_hash: keyHash,
                    key_prefix: rec.key_prefix,
                    owner_name: rec.owner_name,
                    owner_email: rec.owner_email || null,
                    plan: tier.plan,
                    configured_plan: tier.configured_plan,
                    pass_expired: tier.pass_expired,
                    pass_expires_at: rec.pass_expires_at || null,
                    credits_expires_at: rec.credits_expires_at || null,
                    plan_label: tier.label,
                    billing_mode: tier.billing_mode,
                    active: rec.active !== false,
                    period_quota: tier.period_quota,
                    monthly_quota: tier.monthly_quota,
                    custom_quota: rec.custom_quota ?? rec.custom_monthly_quota ?? null,
                    custom_monthly_quota: rec.custom_monthly_quota ?? rec.custom_quota ?? null,
                    allow_credit_overage: tier.allow_credit_overage,
                    payg_rate_zar: tier.payg_rate_zar,
                    max_count_per_request: tier.max_count,
                    rate_limit_per_min: tier.rpm,
                    used: state.used,
                    remaining,
                    credits_balance: state.credits_balance,
                    credits_expired: Boolean(tier.credits_expired),
                    credits_lifetime_added: state.credits_lifetime_added,
                    credits_lifetime_used: state.credits_lifetime_used,
                    last_credit_note: rec.last_credit_note || null,
                    payg,
                    period: periodKey,
                    created_at: rec.created_at,
                    expires_at: rec.expires_at || null,
                };
            })
        );
        const items = rows.filter(Boolean).sort((a, b) => String(b.created_at).localeCompare(String(a.created_at)));
        const totalCreditsOutstanding = items.reduce((acc, k) => acc + Number(k.credits_balance || 0), 0);
        const totalPaygEstZar = Number(
            items.reduce((acc, k) => acc + (k.payg ? Number(k.payg.estimated_zar || 0) : 0), 0).toFixed(2)
        );
        return adminJson({
            period: monthKey,
            week_period: weekKey,
            total: items.length,
            next_cursor: page && page.list_complete === false ? (page.cursor || null) : null,
            list_complete: page ? page.list_complete !== false : true,
            total_credits_outstanding: totalCreditsOutstanding,
            total_payg_est_zar: totalPaygEstZar,
            keys: items,
        });
    }

    if (path === '/v1/admin/keys' && request.method === 'POST') {
        const parsedBody = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES);
        if (!parsedBody.ok) {
            return adminError(parsedBody.error, parsedBody.status, parsedBody.code);
        }
        const body = parsedBody.data;
        const ownerName = String(body?.owner_name || '').trim();
        if (!ownerName) {
            return adminError("'owner_name' is required.", 400, 'missing_owner_name');
        }
        const plan = String(body?.plan || 'free').trim().toLowerCase();
        if (!(plan in PLAN_TIERS)) {
            return adminError(
                `Invalid plan '${plan}'. Choose one of: ${Object.keys(PLAN_TIERS).join(', ')}.`,
                400,
                'invalid_plan'
            );
        }

        const rawCustomQuota =
            body.custom_quota !== undefined && body.custom_quota !== null && body.custom_quota !== ''
                ? body.custom_quota
                : body.custom_monthly_quota;
        let customQuota = null;
        if (rawCustomQuota !== undefined && rawCustomQuota !== null && rawCustomQuota !== '') {
            customQuota = Number(rawCustomQuota);
            if (!Number.isInteger(customQuota) || customQuota < -1) {
                return adminError("'custom_quota' must be an integer >= -1.", 400, 'invalid_quota');
            }
        }

        let initialCredits = 0;
        if (body.initial_credits !== undefined && body.initial_credits !== null && body.initial_credits !== '') {
            initialCredits = Number(body.initial_credits);
            if (!Number.isInteger(initialCredits) || initialCredits < 0) {
                return adminError("'initial_credits' must be an integer >= 0.", 400, 'invalid_credit_delta');
            }
        }

        let paygRateZar = null;
        if (body.payg_rate_zar !== undefined && body.payg_rate_zar !== null && body.payg_rate_zar !== '') {
            paygRateZar = Number(body.payg_rate_zar);
            if (!Number.isFinite(paygRateZar) || paygRateZar < 0) {
                return adminError("'payg_rate_zar' must be a number >= 0.", 400, 'invalid_payg_rate');
            }
        }

        const billingMode = PLAN_TIERS[plan].billing_mode || 'monthly';
        const allowCreditOverage =
            body.allow_credit_overage !== undefined
                ? Boolean(body.allow_credit_overage)
                : (billingMode === 'monthly' || billingMode === 'weekly');

        const apiKey = generateApiKey();
        const keyHash = await sha256Hex(apiKey);
        const accountId = generateAccountId();
        let expiresAt = body.expires_at ? String(body.expires_at).trim() : null;
        let autoExpires = false;
        if (plan === 'free' && !expiresAt) {
            expiresAt = new Date(Date.now() + FREE_KEY_TTL_SECONDS * 1000).toISOString();
            autoExpires = true;
        }
        const record = {
            account_id: accountId,
            key_hash: keyHash,
            key_prefix: `${apiKey.slice(0, 15)}...`,
            owner_name: ownerName,
            owner_email: body.owner_email ? String(body.owner_email).trim() : null,
            plan,
            custom_quota: customQuota,
            custom_monthly_quota: customQuota,
            allow_credit_overage: allowCreditOverage,
            payg_rate_zar: paygRateZar,
            credits_mirror: initialCredits,
            last_credit_note: initialCredits > 0 ? (body.credit_note ? String(body.credit_note).trim() : 'Initial grant') : null,
            active: true,
            auto_expires: autoExpires,
            created_at: new Date().toISOString(),
            expires_at: expiresAt,
        };

        await env.API_KEYS_KV.put(`key:${keyHash}`, JSON.stringify(record), buildKeyKvOptions(record));

        let creditsBalance = initialCredits;
        let creditsLifetimeAdded = initialCredits;
        let creditsLifetimeUsed = 0;
        if (initialCredits > 0 && env.RATE_LIMITER) {
            const stub = getKeyLimiterStub(env, keyHash);
            const cResp = await stub.fetch('https://do/credits/adjust', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ delta: initialCredits, mode: 'add' }),
            });
            const cData = await cResp.json();
            creditsBalance = Number(cData.credits_balance ?? initialCredits);
            creditsLifetimeAdded = Number(cData.credits_lifetime_added ?? initialCredits);
            creditsLifetimeUsed = Number(cData.credits_lifetime_used ?? 0);
        }

        const tier = resolveTierConfig(record);

        let claimUrl = null;
        let claimPin = null;
        let claimExpiresAt = null;
        if (body.create_claim_link !== false) {
            const claimToken = generateClaimToken();
            const claimHash = await sha256Hex(claimToken);
            const requiresPin = body.require_claim_pin === true;
            claimPin = requiresPin ? generateClaimPin() : null;
            const pinHash = claimPin ? await sha256Hex(`${claimToken}:${claimPin}`) : null;
            const encrypted = await encryptClaimKey(apiKey, claimToken);
            claimExpiresAt = new Date(Date.now() + CLAIM_TTL_SECONDS * 1000).toISOString();
            const claimRecord = {
                account_id: accountId,
                owner_name: ownerName,
                key_prefix: record.key_prefix,
                plan: tier.plan,
                plan_label: tier.label,
                billing_mode: tier.billing_mode,
                period_quota: tier.period_quota,
                credits_balance: creditsBalance,
                expires_at: record.expires_at,
                requires_pin: requiresPin,
                pin_hash: pinHash,
                ciphertext_b64: encrypted.ciphertext_b64,
                iv_b64: encrypted.iv_b64,
                claim_expires_at: claimExpiresAt,
            };
            await env.API_KEYS_KV.put(`claim:${claimHash}`, JSON.stringify(claimRecord), { expirationTtl: CLAIM_TTL_SECONDS });
            claimUrl = `${CLAIM_PORTAL_URL}?t=${claimToken}`;
        }

        return adminJson(
            {
                message: 'API key created. Store api_key securely — it will not be shown again.',
                api_key: apiKey,
                key_hash: keyHash,
                ...record,
                claim_url: claimUrl,
                claim_pin: claimPin,
                claim_expires_at: claimExpiresAt,
                plan_label: tier.label,
                billing_mode: tier.billing_mode,
                period_quota: tier.period_quota,
                monthly_quota: tier.monthly_quota,
                credits_balance: creditsBalance,
                credits_lifetime_added: creditsLifetimeAdded,
                credits_lifetime_used: creditsLifetimeUsed,
                max_count_per_request: tier.max_count,
                rate_limit_per_min: tier.rpm,
            },
            201
        );
    }

    if (path === '/v1/admin/keys/credits' && request.method === 'POST') {
        const parsedBody = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES);
        if (!parsedBody.ok) {
            return adminError(parsedBody.error, parsedBody.status, parsedBody.code);
        }
        const body = parsedBody.data;
        const keyHash = String(body?.key_hash || '').trim();
        if (!keyHash) {
            return adminError("'key_hash' is required.", 400, 'missing_key_hash');
        }
        const existing = await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' });
        if (!existing) {
            return adminError('API key record not found.', 404, 'key_not_found');
        }

        let packSlug = null;
        let adjustMode = 'add';
        let creditDelta = 0;
        if (body.pack !== undefined && body.pack !== null && body.pack !== '') {
            packSlug = String(body.pack).trim().toLowerCase();
            if (!(packSlug in CREDIT_PACKS)) {
                return adminError(
                    `Invalid credit pack '${packSlug}'. Choose one of: ${Object.keys(CREDIT_PACKS).join(', ')}.`,
                    400,
                    'invalid_credit_pack'
                );
            }
            creditDelta = CREDIT_PACKS[packSlug].credits;
            adjustMode = 'add';
        } else if (body.delta !== undefined && body.delta !== null && body.delta !== '') {
            const parsedDelta = Number(body.delta);
            if (!Number.isInteger(parsedDelta)) {
                return adminError("'delta' must be an integer.", 400, 'invalid_credit_delta');
            }
            adjustMode = String(body.mode || 'add').trim().toLowerCase() === 'set' ? 'set' : 'add';
            if (adjustMode === 'set' && parsedDelta < 0) {
                return adminError("'delta' must be >= 0 when mode is 'set'.", 400, 'invalid_credit_delta');
            }
            creditDelta = parsedDelta;
        } else {
            return adminError("Specify either 'pack' or integer 'delta'.", 400, 'missing_credit_amount');
        }

        if (!env.RATE_LIMITER) {
            return adminError('Rate limiter service unavailable for credit wallet updates.', 503, 'rate_limiter_unavailable');
        }
        const stub = getKeyLimiterStub(env, keyHash);
        const cResp = await stub.fetch('https://do/credits/adjust', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ delta: creditDelta, mode: adjustMode }),
        });
        const result = await cResp.json();

        existing.credits_mirror = Number(result.credits_balance || 0);
        if ((adjustMode === 'add' && creditDelta > 0) || (adjustMode === 'set' && creditDelta > 0)) {
            existing.credits_expires_at = new Date(Date.now() + CREDIT_VALIDITY_DAYS * 86400 * 1000).toISOString();
        }
        if (body.note !== undefined) {
            existing.last_credit_note = String(body.note).trim() || null;
        } else if (packSlug) {
            existing.last_credit_note = `Top-up: ${CREDIT_PACKS[packSlug].label}`;
        }
        existing.updated_at = new Date().toISOString();
        await env.API_KEYS_KV.put(`key:${keyHash}`, JSON.stringify(existing), buildKeyKvOptions(existing));
        if (existing.firebase_uid) {
            const tierSync = resolveTierConfig(existing);
            const periodSync = getPeriodKeyForMode(tierSync.billing_mode, now);
            const stateSync = await getAuthoritativeState(env, keyHash, periodSync, existing.credits_mirror);
            await firestoreUpsertUser(env, existing.firebase_uid, formatUserSyncPayload(existing, keyHash, tierSync, stateSync));
        }

        return adminJson({
            key_hash: keyHash,
            pack: packSlug,
            mode: adjustMode,
            delta: creditDelta,
            note: existing.last_credit_note || null,
            credits_expires_at: existing.credits_expires_at || null,
            credits_balance: Number(result.credits_balance || 0),
            credits_lifetime_added: Number(result.credits_lifetime_added || 0),
            credits_lifetime_used: Number(result.credits_lifetime_used || 0),
        });
    }

    if (path === '/v1/admin/keys/update' && request.method === 'POST') {
        const parsedBody = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES);
        if (!parsedBody.ok) {
            return adminError(parsedBody.error, parsedBody.status, parsedBody.code);
        }
        const body = parsedBody.data;
        const keyHash = String(body?.key_hash || '').trim();
        if (!keyHash) {
            return adminError("'key_hash' is required.", 400, 'missing_key_hash');
        }
        const existing = await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' });
        if (!existing) {
            return adminError('API key record not found.', 404, 'key_not_found');
        }

        const prevPlan = existing.plan;
        const wasAutoExpires = existing.auto_expires === true;

        if (body.plan !== undefined) {
            const p = String(body.plan).trim().toLowerCase();
            if (!(p in PLAN_TIERS)) {
                return adminError(`Invalid plan '${p}'.`, 400, 'invalid_plan');
            }
            existing.plan = p;
            if (PURCHASABLE_PLANS.includes(p)) {
                if (body.pass_expires_at !== undefined) {
                    existing.pass_expires_at = body.pass_expires_at ? String(body.pass_expires_at).trim() : null;
                } else {
                    const existingPassExpMs = existing.pass_expires_at ? Date.parse(existing.pass_expires_at) : NaN;
                    if (p !== prevPlan || Number.isNaN(existingPassExpMs) || existingPassExpMs <= Date.now()) {
                        const durDays = Number(PLAN_TIERS[p].duration_days || 30);
                        existing.pass_started_at = new Date().toISOString();
                        existing.pass_expires_at = new Date(Date.now() + durDays * 86400 * 1000).toISOString();
                    }
                }
            } else {
                existing.pass_expires_at = null;
                existing.pass_started_at = null;
            }
        } else if (body.pass_expires_at !== undefined) {
            existing.pass_expires_at = body.pass_expires_at ? String(body.pass_expires_at).trim() : null;
        }
        if (body.active !== undefined) {
            existing.active = Boolean(body.active);
        }
        const rawCustomQuota = body.custom_quota !== undefined ? body.custom_quota : body.custom_monthly_quota;
        if (rawCustomQuota !== undefined) {
            if (rawCustomQuota === null || rawCustomQuota === '') {
                existing.custom_quota = null;
                existing.custom_monthly_quota = null;
            } else {
                const parsedCustom = Number(rawCustomQuota);
                if (!Number.isInteger(parsedCustom) || parsedCustom < -1) {
                    return adminError("'custom_quota' must be an integer >= -1.", 400, 'invalid_quota');
                }
                existing.custom_quota = parsedCustom;
                existing.custom_monthly_quota = parsedCustom;
            }
        }
        if (body.allow_credit_overage !== undefined) {
            existing.allow_credit_overage = Boolean(body.allow_credit_overage);
        }
        if (body.payg_rate_zar !== undefined) {
            if (body.payg_rate_zar === null || body.payg_rate_zar === '') {
                existing.payg_rate_zar = null;
            } else {
                const parsedRate = Number(body.payg_rate_zar);
                if (!Number.isFinite(parsedRate) || parsedRate < 0) {
                    return adminError("'payg_rate_zar' must be a number >= 0.", 400, 'invalid_payg_rate');
                }
                existing.payg_rate_zar = parsedRate;
            }
        }
        if (body.expires_at !== undefined) {
            existing.expires_at = body.expires_at ? String(body.expires_at).trim() : null;
            existing.auto_expires = false;
        } else if (prevPlan === 'free' && existing.plan !== 'free' && wasAutoExpires) {
            existing.expires_at = null;
            existing.auto_expires = false;
        } else if (existing.plan === 'free' && !existing.expires_at && !existing.firebase_uid) {
            existing.expires_at = new Date(Date.now() + FREE_KEY_TTL_SECONDS * 1000).toISOString();
            existing.auto_expires = true;
        }
        existing.updated_at = new Date().toISOString();
        await env.API_KEYS_KV.put(`key:${keyHash}`, JSON.stringify(existing), buildKeyKvOptions(existing));

        const tier = resolveTierConfig(existing);
        const periodKey = getPeriodKeyForMode(tier.billing_mode, now);

        if (body.reset_usage === true) {
            await env.API_KEYS_KV.delete(`usage:${keyHash}:${periodKey}`);
            if (env.RATE_LIMITER) {
                const stub = getKeyLimiterStub(env, keyHash);
                await stub.fetch('https://do/reset', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ period_key: periodKey }),
                });
            }
        }

        const state = await getAuthoritativeState(env, keyHash, periodKey, existing.credits_mirror || 0);
        if (existing.firebase_uid) {
            await firestoreUpsertUser(env, existing.firebase_uid, formatUserSyncPayload(existing, keyHash, tier, state));
        }
        const remaining = computeRemainingForTier(tier, state.used, state.credits_balance);
        const payg = tier.billing_mode === 'payg'
            ? calculatePaygCost(state.used, tier.payg_rate_zar)
            : null;
        return adminJson({
            key_hash: keyHash,
            account_id: resolveAccountId(existing, keyHash),
            ...existing,
            plan_label: tier.label,
            billing_mode: tier.billing_mode,
            period_quota: tier.period_quota,
            monthly_quota: tier.monthly_quota,
            used: state.used,
            remaining,
            credits_balance: state.credits_balance,
            credits_lifetime_added: state.credits_lifetime_added,
            credits_lifetime_used: state.credits_lifetime_used,
            payg,
            period: periodKey,
        });
    }

    if (path === '/v1/admin/keys' && request.method === 'DELETE') {
        let keyHash = url.searchParams.get('key_hash') || '';
        if (!keyHash) {
            const parsedBody = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES, { allowEmpty: true });
            if (!parsedBody.ok) {
                return adminError(parsedBody.error, parsedBody.status, parsedBody.code);
            }
            keyHash = String(parsedBody.data?.key_hash || '').trim();
        }
        if (!keyHash) {
            return adminError("'key_hash' is required.", 400, 'missing_key_hash');
        }
        const existingRec = await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' });
        const ops = [
            env.API_KEYS_KV.delete(`key:${keyHash}`),
            env.API_KEYS_KV.delete(`usage:${keyHash}:${monthKey}`),
            env.API_KEYS_KV.delete(`usage:${keyHash}:${weekKey}`),
        ];
        if (existingRec && existingRec.firebase_uid) {
            ops.push(env.API_KEYS_KV.delete(`uid:${existingRec.firebase_uid}`));
        }
        if (env.RATE_LIMITER) {
            ops.push(
                getKeyLimiterStub(env, keyHash).fetch('https://do/reset', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ reset_credits: true }),
                })
            );
        }
        await Promise.all(ops);
        return adminJson({ deleted: true, key_hash: keyHash });
    }

    // Unlimited In-Dev Curriculum Preview (admin-only, zero quota/billing consumption)
    if (path === '/v1/admin/indev/catalog' && request.method === 'GET') {
        const upstreamBase = getUpstreamBase(env);
        if (!isUpstreamConfigured(upstreamBase)) {
            return adminError('Upstream API origin is not configured.', 503, 'origin_not_configured');
        }
        try {
            const upstreamRes = await fetchWithTimeout(
                `${upstreamBase}/v1/catalog${url.search}`,
                {
                    method: 'GET',
                    headers: buildUpstreamHeaders(env, false, '', true),
                },
                UPSTREAM_CATALOG_TIMEOUT_MS
            );
            const rawText = await upstreamRes.text();
            let parsed = null;
            try {
                parsed = rawText ? JSON.parse(rawText) : {};
            } catch (_) {
                return adminError('Upstream origin returned invalid JSON.', 502, 'upstream_bad_json');
            }
            return adminJson(parsed, upstreamRes.status);
        } catch (err) {
            return adminError(
                err && err.isTimeout ? 'Upstream catalog request timed out.' : 'Failed to reach upstream origin.',
                err && err.isTimeout ? 504 : 502,
                err && err.isTimeout ? 'upstream_timeout' : 'upstream_unreachable'
            );
        }
    }

    if (path === '/v1/admin/indev/questions' && request.method === 'POST') {
        const parsedBody = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES);
        if (!parsedBody.ok) {
            return adminError(parsedBody.error, parsedBody.status, parsedBody.code);
        }
        const payload = parsedBody.data || {};
        const upstreamBase = getUpstreamBase(env);
        if (!isUpstreamConfigured(upstreamBase)) {
            return adminError('Upstream API origin is not configured.', 503, 'origin_not_configured');
        }
        const rawCount = payload.count === undefined || payload.count === null || payload.count === '' ? 10 : Number(payload.count);
        if (!Number.isInteger(rawCount) || rawCount < 1 || rawCount > ABSOLUTE_MAX_COUNT) {
            return adminError(`'count' must be an integer between 1 and ${ABSOLUTE_MAX_COUNT}.`, 400, 'invalid_count');
        }
        const forwardBody = { ...payload, count: rawCount };
        try {
            const upstreamRes = await fetchWithTimeout(
                `${upstreamBase}/v1/questions`,
                {
                    method: 'POST',
                    headers: buildUpstreamHeaders(env, true, '', true),
                    body: JSON.stringify(forwardBody),
                },
                UPSTREAM_QUESTIONS_TIMEOUT_MS
            );
            const rawText = await upstreamRes.text();
            let parsed = null;
            try {
                parsed = rawText ? JSON.parse(rawText) : {};
            } catch (_) {
                return adminError('Upstream origin returned invalid JSON.', 502, 'upstream_bad_json');
            }
            return adminJson(parsed, upstreamRes.status);
        } catch (err) {
            return adminError(
                err && err.isTimeout ? 'Upstream question generation timed out.' : 'Failed to reach upstream origin.',
                err && err.isTimeout ? 504 : 502,
                err && err.isTimeout ? 'upstream_timeout' : 'upstream_unreachable'
            );
        }
    }

    return adminError(`Unknown admin route '${path}'.`, 404, 'not_found');
}

async function handleFetch(request, env, ctx, reqId) {
    const url = new URL(request.url);
        const path = url.pathname;

        if (path.startsWith('/__/auth/') || path.startsWith('/__/firebase/')) {
            const method = String(request.method || 'GET').toUpperCase();
            if (!['GET', 'HEAD', 'POST', 'OPTIONS'].includes(method)) {
                return errorResponse(`Method ${method} not allowed.`, 405, 'method_not_allowed');
            }
            const fbOrigin = `https://${getFirebaseProjectId(env)}.firebaseapp.com`;
            const targetUrl = new URL(path + url.search, fbOrigin);
            const stripHeaders = [
                'host',
                'cookie',
                'cf-connecting-ip',
                'cf-ipcountry',
                'cf-ray',
                'cf-visitor',
                'x-forwarded-for',
                'x-forwarded-proto',
                'x-real-ip',
            ];
            const reqHeaders = new Headers(request.headers);
            for (const h of stripHeaders) {
                reqHeaders.delete(h);
            }
            try {
                const upstreamResp = await fetchWithTimeout(
                    targetUrl.toString(),
                    {
                        method,
                        headers: reqHeaders,
                        body: method === 'GET' || method === 'HEAD' ? undefined : request.body,
                        redirect: 'manual',
                    },
                    15000
                );
                const outHeaders = new Headers(upstreamResp.headers);
                const loc = outHeaders.get('Location');
                if (loc && loc.startsWith(`${fbOrigin}/`)) {
                    outHeaders.set('Location', `${url.origin}${loc.slice(fbOrigin.length)}`);
                }
                outHeaders.set('X-Content-Type-Options', 'nosniff');
                outHeaders.set('X-DTech-Auth-Proxy', '1');
                return new Response(upstreamResp.body, {
                    status: upstreamResp.status,
                    statusText: upstreamResp.statusText,
                    headers: outHeaders,
                });
            } catch (err) {
                return errorResponse(
                    `Failed to proxy Firebase Auth request: ${err?.message || 'upstream_error'}`,
                    502,
                    'auth_proxy_error'
                );
            }
        }

        const isAdminRoute = path.startsWith('/v1/admin/');
        const isMeRoute = path === '/v1/me' || path.startsWith('/v1/me/');
        const isAuthApiRoute = isMeRoute || path === '/v1/usage' || path === '/v1/catalog' || path === '/v1/questions';

        if (request.method === 'OPTIONS') {
            const cors = evaluateCors(request, env, {
                isAdmin: isAdminRoute,
                allowAuthHeaders: isAuthApiRoute,
            });
            if (!cors.allowed) {
                return new Response(null, { status: 403, headers: { ...SECURITY_HEADERS, ...NO_STORE_HEADERS, ...cors.headers } });
            }
            return new Response(null, { status: 204, headers: { ...SECURITY_HEADERS, ...cors.headers } });
        }

        if (isAdminRoute) {
            return handleAdminRequest(request, env, url);
        }

        if (path === '/v1/webhooks/yoco' && request.method === 'POST') {
            if (!env || !env.YOCO_WEBHOOK_SECRET || !env.API_KEYS_KV || !env.RATE_LIMITER) {
                return errorResponse('Yoco webhook handler is not configured.', 503, 'webhook_not_configured');
            }
            const lenHdr = Number(request.headers.get('Content-Length') || 0);
            if (Number.isFinite(lenHdr) && lenHdr > 65536) {
                return errorResponse('Webhook payload too large.', 413, 'payload_too_large');
            }
            const rawBody = await request.text();
            if (rawBody.length > 65536) {
                return errorResponse('Webhook payload too large.', 413, 'payload_too_large');
            }
            const sigValid = await verifyYocoWebhookSignature(rawBody, request.headers, env.YOCO_WEBHOOK_SECRET);
            if (!sigValid) {
                return errorResponse('Invalid webhook signature.', 401, 'invalid_webhook_signature');
            }
            let evt;
            try {
                evt = JSON.parse(rawBody);
            } catch (_) {
                return errorResponse('Invalid JSON payload.', 400, 'invalid_json');
            }
            const payload = evt && evt.payload ? evt.payload : {};
            const payloadStatus = String(payload?.status || '').trim().toLowerCase();
            if (evt?.type !== 'payment.succeeded' || !YOCO_SUCCESS_STATUSES.has(payloadStatus)) {
                return jsonResponse(
                    { received: true, ignored: true, event_type: evt?.type || null, status: payload?.status || null },
                    200,
                    NO_STORE_HEADERS
                );
            }

            const meta = payload.metadata && typeof payload.metadata === 'object' ? payload.metadata : {};
            const checkoutId = String(meta.checkoutId || '').trim();
            const paymentId = String(payload.id || evt.id || checkoutId || '').trim();
            const pendingBefore = checkoutId ? await env.API_KEYS_KV.get(`yoco_co:${checkoutId}`, { type: 'json' }).catch(() => null) : null;
            const resolvedUid = String(pendingBefore?.uid || meta.uid || '').trim();

            const outcome = await fulfillYocoOrder(env, {
                checkoutId,
                paymentId,
                paidAmountCents: Number(payload.amount || 0),
                paidCurrency: String(payload.currency || 'ZAR'),
                mode: String(payload.mode || 'live'),
                createdDate: evt.createdDate,
                metadata: meta,
            });
            if (!outcome.ok) {
                return errorResponse(outcome.message, outcome.status || 400, outcome.code || 'fulfillment_error');
            }
            if (checkoutId && resolvedUid) {
                await untrackUserPendingCheckout(env, resolvedUid, [checkoutId]);
            }
            if (outcome.duplicate) {
                return jsonResponse(
                    { received: true, duplicate: true, checkout_id: checkoutId || null, payment_id: paymentId },
                    200,
                    NO_STORE_HEADERS
                );
            }

            return jsonResponse(
                {
                    received: true,
                    fulfilled: true,
                    account_id: outcome.account_id,
                    plan: outcome.plan,
                    effective_plan: outcome.effective_plan,
                    pass_expires_at: outcome.pass_expires_at || null,
                    credits_balance: outcome.credits_balance,
                },
                200,
                NO_STORE_HEADERS
            );
        }

        const cors = evaluateCors(request, env, {
            isAdmin: false,
            allowAuthHeaders: isAuthApiRoute,
        });
        if (!cors.allowed) {
            return errorResponse('Cross-origin request forbidden.', 403, 'forbidden_origin', {}, {}, cors.headers);
        }

        const upstreamBase = getUpstreamBase(env);
        const authRequired = isAuthEnabled(env);

        // 1. Minimal root response (no route map, tier internals, or config flags)
        if ((path === '/' || path === '') && request.method === 'GET') {
            return jsonResponse(
                {
                    service: 'D-TECH CAPS Question API',
                    status: 'ok',
                    docs: 'https://quiz-api.dtech-services.co.za/docs.html',
                },
                200,
                { 'Cache-Control': 'public, max-age=60' },
                cors.headers
            );
        }

        // 1b. Public pricing metadata (sync source of truth; excludes internal-only unlimited tier)
        const publicPlans = Object.fromEntries(
            Object.entries(PLAN_TIERS).filter(([k]) => k !== 'unlimited')
        );
        if (path === '/v1/pricing' && request.method === 'GET') {
            return jsonResponse(
                {
                    plans: publicPlans,
                    credit_packs: CREDIT_PACKS,
                    payg: PAYG_PRICING,
                    demo: {
                        max_count: DEMO_MAX_COUNT,
                        rpm: DEMO_RPM,
                        daily_quota: DEMO_DAILY_QUOTA,
                    },
                },
                200,
                { 'Cache-Control': 'public, max-age=60' },
                cors.headers
            );
        }

        // 1c. Authenticated Self-Serve Developer Dashboard Routes (/v1/me/*)
        if (isMeRoute) {
            if (!env || !env.API_KEYS_KV) {
                return errorResponse('Account service is temporarily unavailable.', 503, 'auth_unavailable', {}, {}, cors.headers);
            }
            const fbAuth = await authenticateFirebaseUser(request, env, cors.headers);
            if (!fbAuth.ok) {
                return fbAuth.response;
            }
            const uid = fbAuth.uid;
            const now = new Date();
            const nowMs = now.getTime();
            const nowIso = now.toISOString();

            if (path === '/v1/me/overview' && request.method === 'GET') {
                let uidMap = await env.API_KEYS_KV.get(`uid:${uid}`, { type: 'json' });
                let keyHash = uidMap && uidMap.key_hash ? String(uidMap.key_hash) : null;
                let record = keyHash ? await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' }) : null;

                if (!record) {
                    const fsUser = await firestoreGetUser(env, uid);
                    if (fsUser && fsUser.active_key_hash) {
                        const fallbackRec = await env.API_KEYS_KV.get(`key:${fsUser.active_key_hash}`, { type: 'json' });
                        if (fallbackRec) {
                            keyHash = String(fsUser.active_key_hash);
                            record = fallbackRec;
                        }
                    }
                }

                if (!record || !keyHash) {
                    return jsonResponse(
                        {
                            provisioned: false,
                            user: { uid, email: fbAuth.email, name: fbAuth.name, email_verified: fbAuth.email_verified },
                            yoco_enabled: Boolean(env.YOCO_SECRET_KEY),
                            firestore_configured: isFirestoreConfigured(env),
                            plans: publicPlans,
                            credit_packs: CREDIT_PACKS,
                        },
                        200,
                        NO_STORE_HEADERS,
                        cors.headers
                    );
                }

                const requestedVerify = url.searchParams.get('verify') === '1';
                const hasTrackedPending = Boolean(await env.API_KEYS_KV.get(`yoco_user_pending:${uid}`, { type: 'json' }).catch(() => null));
                if (requestedVerify || hasTrackedPending) {
                    const reconcileRes = await reconcileUserYocoCheckouts(env, uid);
                    if (reconcileRes.fulfilled.length > 0) {
                        uidMap = await env.API_KEYS_KV.get(`uid:${uid}`, { type: 'json' });
                        keyHash = (uidMap && uidMap.key_hash ? String(uidMap.key_hash) : keyHash);
                        const refreshedRec = keyHash ? await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' }) : null;
                        if (refreshedRec) record = refreshedRec;
                    }
                }

                const tier = resolveTierConfig(record, nowMs);
                const periodKey = getPeriodKeyForMode(tier.billing_mode, now);
                const state = await getAuthoritativeState(env, keyHash, periodKey, record.credits_mirror || 0);
                const remaining = computeRemainingForTier(tier, state.used, state.credits_balance);
                const payg = tier.billing_mode === 'payg' ? calculatePaygCost(state.used, tier.payg_rate_zar) : null;
                const quotes = buildQuoteMapForRecord(record, now);
                const payments = await listMergedPayments(env, uid);
                const accountId = resolveAccountId(record, keyHash);

                return jsonResponse(
                    {
                        provisioned: true,
                        user: {
                            uid,
                            account_id: accountId,
                            email: fbAuth.email || record.owner_email || null,
                            name: fbAuth.name || record.owner_name || null,
                            email_verified: fbAuth.email_verified,
                        },
                        key: {
                            account_id: accountId,
                            key_prefix: record.key_prefix,
                            active: record.active !== false,
                            configured_plan: tier.configured_plan,
                            effective_plan: tier.plan,
                            plan_label: tier.label,
                            billing_mode: tier.billing_mode,
                            pass_expired: tier.pass_expired,
                            pass_started_at: record.pass_started_at || null,
                            pass_expires_at: record.pass_expires_at || null,
                            pass_paid_zar: record.pass_paid_zar !== undefined && record.pass_paid_zar !== null ? Number(record.pass_paid_zar) : null,
                            credits_expires_at: record.credits_expires_at || null,
                            allow_credit_overage: tier.allow_credit_overage,
                            last_credit_note: record.last_credit_note || null,
                            rotated_at: record.rotated_at || null,
                            created_at: record.created_at || null,
                        },
                        usage: {
                            period: tier.billing_mode === 'credits' ? 'credits' : periodKey,
                            next_reset_at: getNextResetIso(tier.billing_mode, now),
                            period_quota: tier.period_quota,
                            used: state.used,
                            remaining,
                        credits_balance: state.credits_balance,
                        credits_expired: tier.credits_expired,
                        credits_lifetime_added: state.credits_lifetime_added,
                        credits_lifetime_used: state.credits_lifetime_used,
                        payg,
                        max_count_per_request: tier.max_count,
                        rate_limit_per_min: tier.rpm,
                    },
                    quotes,
                    payments,
                    yoco_enabled: Boolean(env.YOCO_SECRET_KEY),
                    firestore_configured: isFirestoreConfigured(env),
                    plans: publicPlans,
                    credit_packs: CREDIT_PACKS,
                },
                200,
                NO_STORE_HEADERS,
                cors.headers
            );
        }

            if (path === '/v1/me/keys/create' && request.method === 'POST') {
                if (!fbAuth.email_verified) {
                    return errorResponse(
                        'Please verify your email address before generating your free API key. Check your inbox for the verification link, then refresh.',
                        403,
                        'email_not_verified',
                        { email: fbAuth.email || null },
                        {},
                        cors.headers
                    );
                }
                const parsedCreate = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES, { allowEmpty: true });
                if (!parsedCreate.ok) {
                    return errorResponse(parsedCreate.error, parsedCreate.status, parsedCreate.code, {}, {}, cors.headers);
                }
                const body = parsedCreate.data;
                if (!(await acquireUidLock(env, uid, 15000))) {
                    return errorResponse('Another key operation is already in progress. Please retry in a moment.', 409, 'operation_in_progress', {}, {}, cors.headers);
                }
                try {
                    const existingMap = await env.API_KEYS_KV.get(`uid:${uid}`, { type: 'json' });
                    if (existingMap && existingMap.key_hash) {
                        const existingRec = await env.API_KEYS_KV.get(`key:${existingMap.key_hash}`, { type: 'json' });
                        if (existingRec) {
                            return errorResponse(
                                'Your account already has an API key. Use key rotation to replace it.',
                                409,
                                'key_already_exists',
                                {},
                                {},
                                cors.headers
                            );
                        }
                    }

                    const ownerName = String(body?.owner_name || fbAuth.name || fbAuth.email || 'D-TECH Developer').trim();
                    const apiKey = generateApiKey();
                    const keyHash = await sha256Hex(apiKey);
                    const accountId = generateAccountId();
                    const record = {
                        account_id: accountId,
                        key_hash: keyHash,
                        key_prefix: `${apiKey.slice(0, 15)}...`,
                        owner_name: ownerName,
                        owner_email: fbAuth.email || null,
                        firebase_uid: uid,
                        plan: 'free',
                        custom_quota: null,
                        custom_monthly_quota: null,
                        allow_credit_overage: true,
                        payg_rate_zar: null,
                        credits_mirror: 0,
                        last_credit_note: null,
                        active: true,
                        auto_expires: false,
                        created_at: nowIso,
                        expires_at: null,
                    };

                    await Promise.all([
                        env.API_KEYS_KV.put(`key:${keyHash}`, JSON.stringify(record)),
                        env.API_KEYS_KV.put(`uid:${uid}`, JSON.stringify({ key_hash: keyHash, account_id: accountId, updated_at: nowIso })),
                    ]);
                    const tier = resolveTierConfig(record, nowMs);
                    await firestoreUpsertUser(env, uid, formatUserSyncPayload(record, keyHash, tier, { credits_balance: 0 }));

                    return jsonResponse(
                        {
                            message: 'Free account API key created (100 questions/week). Store it securely — it is shown once.',
                            api_key: apiKey,
                            account_id: accountId,
                            key_prefix: record.key_prefix,
                            plan: tier.plan,
                            plan_label: tier.label,
                            billing_mode: tier.billing_mode,
                            period_quota: tier.period_quota,
                            max_count_per_request: tier.max_count,
                            rate_limit_per_min: tier.rpm,
                        },
                        201,
                        NO_STORE_HEADERS,
                        cors.headers
                    );
                } finally {
                    await releaseUidLock(env, uid);
                }
            }

            if (path === '/v1/me/keys/rotate' && request.method === 'POST') {
                if (!env || !env.RATE_LIMITER) {
                    return errorResponse('Rate limiter service unavailable.', 503, 'rate_limiter_unavailable', {}, {}, cors.headers);
                }
                if (!fbAuth.email_verified) {
                    return errorResponse(
                        'Please verify your email address before replacing your API key.',
                        403,
                        'email_not_verified',
                        { email: fbAuth.email || null },
                        {},
                        cors.headers
                    );
                }

                const nowSec = Math.floor(nowMs / 1000);
                const authAge = fbAuth.auth_time > 0 ? Math.max(0, nowSec - fbAuth.auth_time) : Infinity;
                if (authAge > KEY_ROTATION_REAUTH_MAX_AGE_SECONDS) {
                    return errorResponse(
                        'For your security, please re-verify your account identity before replacing your API key.',
                        403,
                        'recent_auth_required',
                        {
                            max_age_seconds: KEY_ROTATION_REAUTH_MAX_AGE_SECONDS,
                            auth_age_seconds: Number.isFinite(authAge) ? authAge : null,
                        },
                        {},
                        cors.headers
                    );
                }

                const parsedRot = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES, { allowEmpty: true });
                if (!parsedRot.ok) {
                    return errorResponse(parsedRot.error, parsedRot.status, parsedRot.code, {}, {}, cors.headers);
                }
                const body = parsedRot.data;

                if (!(await acquireUidLock(env, uid, 15000))) {
                    return errorResponse('Another key operation is already in progress. Please retry in a moment.', 409, 'operation_in_progress', {}, {}, cors.headers);
                }
                try {
                    const existingMap = await env.API_KEYS_KV.get(`uid:${uid}`, { type: 'json' });
                    const oldHash = existingMap && existingMap.key_hash ? String(existingMap.key_hash) : null;
                    const existing = oldHash ? await env.API_KEYS_KV.get(`key:${oldHash}`, { type: 'json' }) : null;
                    if (!existing || !oldHash) {
                        return errorResponse('No existing API key found to rotate.', 404, 'key_not_found', {}, {}, cors.headers);
                    }
                    if (existing.active === false) {
                        return errorResponse('Suspended API keys cannot be rotated.', 403, 'key_revoked', {}, {}, cors.headers);
                    }

                    const accountId = resolveAccountId(existing, oldHash);
                    const confirmRevoke = body?.confirm_revoke === true;
                    const confirmRef = String(body?.confirm_account_id || '').trim().toUpperCase();
                    if (!confirmRevoke || confirmRef !== accountId) {
                        return errorResponse(
                            'Confirm permanent deactivation of your current key by entering your Account Ref.',
                            400,
                            'rotation_confirmation_required',
                            {},
                            {},
                            cors.headers
                        );
                    }

                    if (existing.rotated_at) {
                        const lastRotMs = Date.parse(existing.rotated_at);
                        if (!Number.isNaN(lastRotMs)) {
                            const elapsedSec = Math.floor((nowMs - lastRotMs) / 1000);
                            if (elapsedSec < KEY_ROTATION_COOLDOWN_SECONDS) {
                                const retryAfter = Math.max(1, KEY_ROTATION_COOLDOWN_SECONDS - elapsedSec);
                                return errorResponse(
                                    `API key was recently replaced. Please wait ${retryAfter} seconds before replacing it again.`,
                                    429,
                                    'rotation_cooldown',
                                    { retry_after_seconds: retryAfter },
                                    { 'Retry-After': String(retryAfter) },
                                    cors.headers
                                );
                            }
                        }
                    }

                    // Deactivate old key first so no in-flight requests spend quota/credits after snapshot
                    const deactivatedOld = { ...existing, active: false, updated_at: nowIso };
                    await env.API_KEYS_KV.put(`key:${oldHash}`, JSON.stringify(deactivatedOld), buildKeyKvOptions(deactivatedOld));

                    const weekKey = getIsoWeekKey(now);
                    const monthKey = getMonthKey(now);
                    const weekState = await getAuthoritativeState(env, oldHash, weekKey, 0);
                    const monthState = await getAuthoritativeState(env, oldHash, monthKey, 0);
                    const creditsBalance = Math.max(0, Number(weekState.credits_balance ?? monthState.credits_balance ?? 0));
                    const lifetimeAdded = Math.max(0, Number(weekState.credits_lifetime_added ?? monthState.credits_lifetime_added ?? 0));
                    const lifetimeUsed = Math.max(0, Number(weekState.credits_lifetime_used ?? monthState.credits_lifetime_used ?? 0));

                    const newKey = generateApiKey();
                    const newHash = await sha256Hex(newKey);
                    const newRecord = {
                        ...existing,
                        active: true,
                        account_id: accountId,
                        key_hash: newHash,
                        key_prefix: `${newKey.slice(0, 15)}...`,
                        firebase_uid: uid,
                        credits_mirror: creditsBalance,
                        rotated_at: nowIso,
                        updated_at: nowIso,
                    };

                    const newStub = getKeyLimiterStub(env, newHash);
                    if (weekState.used > 0) {
                        await newStub.fetch('https://do/reconcile', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ period_key: weekKey, month_key: weekKey, quota_delta: weekState.used, credit_refund: 0 }),
                        });
                    }
                    if (monthState.used > 0 && monthKey !== weekKey) {
                        await newStub.fetch('https://do/reconcile', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ period_key: monthKey, month_key: monthKey, quota_delta: monthState.used, credit_refund: 0 }),
                        });
                    }
                    if (creditsBalance > 0 || lifetimeAdded > 0 || lifetimeUsed > 0) {
                        await newStub.fetch('https://do/credits/adjust', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                                delta: creditsBalance,
                                mode: 'set',
                                lifetime_added: lifetimeAdded,
                                lifetime_used: lifetimeUsed,
                            }),
                        });
                    }

                    await Promise.all([
                        env.API_KEYS_KV.put(`key:${newHash}`, JSON.stringify(newRecord)),
                        env.API_KEYS_KV.put(`uid:${uid}`, JSON.stringify({ key_hash: newHash, account_id: accountId, updated_at: nowIso })),
                    ]);
                    await env.API_KEYS_KV.delete(`key:${oldHash}`);
                    await getKeyLimiterStub(env, oldHash).fetch('https://do/reset', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ reset_credits: true }),
                    });

                    const tier = resolveTierConfig(newRecord, nowMs);
                    const migratedUsed = tier.billing_mode === 'weekly' ? weekState.used : monthState.used;
                    await firestoreUpsertUser(env, uid, formatUserSyncPayload(newRecord, newHash, tier, { credits_balance: creditsBalance }));

                    return jsonResponse(
                        {
                            message: 'New API key generated. Your previous key has been permanently deactivated. Store this new key safely — it will never be shown again.',
                            api_key: newKey,
                            key_prefix: newRecord.key_prefix,
                            account_id: accountId,
                            migrated_credits: creditsBalance,
                            migrated_used: migratedUsed,
                        },
                        200,
                        NO_STORE_HEADERS,
                        cors.headers
                    );
                } finally {
                    await releaseUidLock(env, uid);
                }
            }

            if (path === '/v1/me/checkout' && request.method === 'POST') {
                if (!env.YOCO_SECRET_KEY) {
                    return errorResponse(
                        'Online checkout is temporarily unavailable. Please contact support to upgrade.',
                        503,
                        'payments_not_configured',
                        {},
                        {},
                        cors.headers
                    );
                }
                const parsedCheckout = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES);
                if (!parsedCheckout.ok) {
                    return errorResponse(parsedCheckout.error, parsedCheckout.status, parsedCheckout.code, {}, {}, cors.headers);
                }
                const body = parsedCheckout.data;

                const existingMap = await env.API_KEYS_KV.get(`uid:${uid}`, { type: 'json' });
                const keyHash = existingMap && existingMap.key_hash ? String(existingMap.key_hash) : null;
                const record = keyHash ? await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' }) : null;
                if (!record || !keyHash) {
                    return errorResponse('Please create your free API key before purchasing a plan or credit pack.', 400, 'account_not_provisioned', {}, {}, cors.headers);
                }

                const quote = calculateCheckoutQuote(record, body?.item_type, body?.item_id, now);
                if (!quote.ok) {
                    return errorResponse(quote.error || 'Invalid purchase selection.', 400, 'invalid_checkout_item', {}, {}, cors.headers);
                }
                if (quote.purchasable === false) {
                    const code = quote.action === 'blocked_unlimited' ? 'unlimited_plan_active' : 'downgrade_not_allowed';
                    return errorResponse(quote.error || 'Plan change not available while higher tier is active.', 400, code, { quote }, {}, cors.headers);
                }

                const reqOrigin = (request.headers.get('Origin') || '').trim();
                const allowedOrigins = getAllowedOrigins(env, false);
                const portalOrigin = allowedOrigins.has(reqOrigin) ? reqOrigin : 'https://quiz-api.dtech-services.co.za';
                const accountId = resolveAccountId(record, keyHash);
                const metadata = {
                    uid,
                    account_id: accountId,
                    key_hash: keyHash,
                    item_type: quote.item_type,
                    item_id: quote.item_id,
                    item_label: quote.item_label,
                    item_description: quote.checkout_description,
                    action: quote.action,
                    expected_amount_cents: String(quote.amount_cents),
                    credits_to_add: String(quote.credits_to_add || 0),
                };

                const yocoPayload = {
                    amount: quote.amount_cents,
                    currency: 'ZAR',
                    subtotalAmount: quote.full_price_cents,
                    totalDiscount: quote.discount_cents,
                    lineItems: [
                        {
                            displayName: quote.checkout_display_name,
                            description: `${quote.checkout_description} • Ref ${accountId}`,
                            quantity: 1,
                            pricingDetails: {
                                price: quote.full_price_cents,
                            },
                        },
                    ],
                    successUrl: `${portalOrigin}/dashboard.html?payment=success&item=${encodeURIComponent(quote.item_id)}&item_type=${encodeURIComponent(quote.item_type)}`,
                    cancelUrl: `${portalOrigin}/dashboard.html?payment=cancelled&item=${encodeURIComponent(quote.item_id)}&item_type=${encodeURIComponent(quote.item_type)}`,
                    failureUrl: `${portalOrigin}/dashboard.html?payment=failed&item=${encodeURIComponent(quote.item_id)}&item_type=${encodeURIComponent(quote.item_type)}`,
                    metadata,
                };

                let yocoResp;
                try {
                    yocoResp = await fetchWithTimeout(
                        YOCO_CHECKOUTS_URL,
                        {
                            method: 'POST',
                            headers: {
                                Authorization: `Bearer ${String(env.YOCO_SECRET_KEY).trim()}`,
                                'Content-Type': 'application/json',
                            },
                            body: JSON.stringify(yocoPayload),
                        },
                        12000
                    );
                } catch (yocoErr) {
                    return errorResponse(
                        yocoErr && yocoErr.isTimeout
                            ? 'Payment checkout timed out. Please try again.'
                            : 'Failed to reach payment checkout provider.',
                        yocoErr && yocoErr.isTimeout ? 504 : 502,
                        'yoco_checkout_unreachable',
                        {},
                        {},
                        cors.headers
                    );
                }
                const yocoData = await yocoResp.json().catch(() => ({}));
                if (!yocoResp.ok || !yocoData || !yocoData.id || !yocoData.redirectUrl) {
                    return errorResponse(
                        yocoData?.displayMessage || yocoData?.message || 'Failed to start checkout session. Please try again.',
                        502,
                        'yoco_checkout_failed',
                        {},
                        {},
                        cors.headers
                    );
                }

                const checkoutRecord = {
                    checkout_id: yocoData.id,
                    uid,
                    account_id: accountId,
                    key_hash: keyHash,
                    item_type: quote.item_type,
                    item_id: quote.item_id,
                    item_label: quote.item_label,
                    action: quote.action,
                    expected_amount_cents: quote.amount_cents,
                    credits_to_add: quote.credits_to_add,
                    created_at: nowIso,
                };
                await Promise.all([
                    env.API_KEYS_KV.put(`yoco_co:${yocoData.id}`, JSON.stringify(checkoutRecord), { expirationTtl: 86400 }),
                    trackUserPendingCheckout(env, uid, checkoutRecord),
                ]);

                return jsonResponse(
                    {
                        checkout_id: yocoData.id,
                        redirect_url: yocoData.redirectUrl,
                        quote,
                    },
                    200,
                    NO_STORE_HEADERS,
                    cors.headers
                );
            }

            if (path === '/v1/me/checkout/verify' && request.method === 'POST') {
                if (!env.YOCO_SECRET_KEY) {
                    return errorResponse(
                        'Online checkout verification is temporarily unavailable.',
                        503,
                        'payments_not_configured',
                        {},
                        {},
                        cors.headers
                    );
                }
                const rlVerify = await consumeEmailRateLimit(env, `checkout_verify:${uid}`, 10, 120);
                if (!rlVerify.allowed) {
                    return errorResponse(
                        'Too many checkout verification attempts. Please wait a moment and try again.',
                        429,
                        'rate_limited',
                        {},
                        { 'Retry-After': '60' },
                        cors.headers
                    );
                }
                const parsedVerify = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES, { allowEmpty: true });
                if (!parsedVerify.ok) {
                    return errorResponse(parsedVerify.error, parsedVerify.status, parsedVerify.code, {}, {}, cors.headers);
                }
                const body = parsedVerify.data;
                const requestedCheckoutId = body && body.checkout_id ? String(body.checkout_id).trim() : '';
                const summary = await reconcileUserYocoCheckouts(env, uid, requestedCheckoutId);
                return jsonResponse(
                    {
                        ok: true,
                        checked: summary.checked,
                        fulfilled_count: summary.fulfilled.length,
                        duplicate_count: summary.duplicates.length,
                        failed_count: summary.failed.length,
                        pending_count: summary.pending.length,
                        fulfilled: summary.fulfilled.map((f) => ({
                            plan: f.plan,
                            effective_plan: f.effective_plan,
                            pass_expires_at: f.pass_expires_at,
                            credits_balance: f.credits_balance,
                            receipt: f.receipt,
                        })),
                        already_fulfilled: summary.already_fulfilled,
                        failed: summary.failed,
                        pending: summary.pending,
                        errors: summary.errors,
                    },
                    200,
                    NO_STORE_HEADERS,
                    cors.headers
                );
            }

            if (path === '/v1/me/auth/send-verification' && request.method === 'POST') {
                if (!fbAuth.email) {
                    return errorResponse('No email address is associated with this account.', 400, 'missing_account_email', {}, {}, cors.headers);
                }
                if (fbAuth.email_verified === true) {
                    return jsonResponse({ sent: false, already_verified: true }, 200, NO_STORE_HEADERS, cors.headers);
                }
                if (!env.RESEND_API_KEY || !isFirestoreConfigured(env)) {
                    return errorResponse(
                        'Branded email sender is not configured yet.',
                        503,
                        'custom_email_not_configured',
                        { fallback_recommended: true },
                        {},
                        cors.headers
                    );
                }

                const rlEmail = await consumeEmailRateLimit(env, `email_verify:${uid}`, 3, 5);
                if (!rlEmail.allowed) {
                    return errorResponse(
                        'Too many verification email requests. Please wait a minute and check your inbox.',
                        429,
                        'email_rate_limited',
                        {},
                        { 'Retry-After': '60' },
                        cors.headers
                    );
                }

                const reqOrigin = (request.headers.get('Origin') || '').trim();
                const allowedOrigins = getAllowedOrigins(env, false);
                const portalOrigin = allowedOrigins.has(reqOrigin) ? reqOrigin : 'https://quiz-api.dtech-services.co.za';

                const linkRes = await generateFirebaseActionLink(env, 'VERIFY_EMAIL', fbAuth.email, portalOrigin);
                if (!linkRes.ok || !linkRes.link) {
                    return errorResponse(
                        linkRes.error || 'Could not generate verification link.',
                        503,
                        'email_provider_unavailable',
                        { fallback_recommended: true },
                        {},
                        cors.headers
                    );
                }

                const msg = buildBrandedAuthEmail({
                    kind: 'verify',
                    recipientName: fbAuth.name,
                    actionUrl: linkRes.link,
                });
                const sendRes = await sendResendEmail(env, {
                    to: fbAuth.email,
                    subject: msg.subject,
                    html: msg.html,
                    text: msg.text,
                });
                if (!sendRes.ok) {
                    return errorResponse(
                        sendRes.error || 'Failed to deliver verification email.',
                        503,
                        'email_provider_unavailable',
                        { fallback_recommended: true },
                        {},
                        cors.headers
                    );
                }

                return jsonResponse(
                    { sent: true, provider: 'resend', to: fbAuth.email, id: sendRes.id || null },
                    200,
                    NO_STORE_HEADERS,
                    cors.headers
                );
            }

            return errorResponse(`Unknown account route '${path}'.`, 404, 'not_found', {}, {}, cors.headers);
        }

        if (path === '/v1/auth/reset-password' && request.method === 'POST') {
            const originErr = requireDemoOrigin(request, env, cors.headers);
            if (originErr) {
                return originErr;
            }
            const parsedReset = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES);
            if (!parsedReset.ok) {
                return errorResponse(parsedReset.error, parsedReset.status, parsedReset.code, {}, {}, cors.headers);
            }
            const body = parsedReset.data;
            const email = String(body?.email || '').trim().toLowerCase();
            if (!email || email.length > 254 || !/^\S+@\S+\.\S+$/.test(email)) {
                return errorResponse('Please provide a valid email address.', 400, 'invalid_email', {}, {}, cors.headers);
            }
            if (!env || !env.RESEND_API_KEY || !isFirestoreConfigured(env)) {
                return errorResponse(
                    'Branded email sender is not configured yet.',
                    503,
                    'custom_email_not_configured',
                    { fallback_recommended: true },
                    {},
                    cors.headers
                );
            }

            const ipHash = await sha256Hex(getClientIp(request));
            const rlReset = await consumeEmailRateLimit(env, `email_reset_ip:${ipHash}`, 3, 15);
            if (!rlReset.allowed) {
                return errorResponse(
                    'Too many password reset requests. Please try again shortly.',
                    429,
                    'email_rate_limited',
                    {},
                    { 'Retry-After': '60' },
                    cors.headers
                );
            }
            const addrHash = await sha256Hex(email);
            const rlAddr = await consumeEmailRateLimit(env, `email_reset_addr:${addrHash}`, 2, 5);
            if (!rlAddr.allowed) {
                return errorResponse(
                    'Too many password reset requests for this email address. Please try again later.',
                    429,
                    'email_rate_limited',
                    {},
                    { 'Retry-After': '60' },
                    cors.headers
                );
            }

            const reqOrigin = (request.headers.get('Origin') || '').trim();
            const allowedOrigins = getAllowedOrigins(env, false);
            const portalOrigin = allowedOrigins.has(reqOrigin) ? reqOrigin : 'https://quiz-api.dtech-services.co.za';

            const linkRes = await generateFirebaseActionLink(env, 'PASSWORD_RESET', email, portalOrigin);
            if (linkRes.notFound) {
                // Avoid account enumeration and never send to non-existent addresses (keeps Resend bounce rate ~0%).
                return jsonResponse({ sent: true, provider: 'resend' }, 200, NO_STORE_HEADERS, cors.headers);
            }
            if (!linkRes.ok || !linkRes.link) {
                return errorResponse(
                    linkRes.error || 'Could not generate password reset link.',
                    503,
                    'email_provider_unavailable',
                    { fallback_recommended: true },
                    {},
                    cors.headers
                );
            }

            const msg = buildBrandedAuthEmail({
                kind: 'reset',
                recipientName: '',
                actionUrl: linkRes.link,
            });
            const sendRes = await sendResendEmail(env, {
                to: email,
                subject: msg.subject,
                html: msg.html,
                text: msg.text,
            });
            if (!sendRes.ok) {
                return errorResponse(
                    sendRes.error || 'Failed to deliver password reset email.',
                    503,
                    'email_provider_unavailable',
                    { fallback_recommended: true },
                    {},
                    cors.headers
                );
            }

            return jsonResponse({ sent: true, provider: 'resend' }, 200, NO_STORE_HEADERS, cors.headers);
        }

        // 2. Self-service usage inspection (authenticated, zero quota cost)
        if (path === '/v1/usage' && request.method === 'GET') {
            if (!authRequired && (!env || !env.API_KEYS_KV)) {
                return jsonResponse(
                    { auth_required: false, message: 'Authentication disabled.' },
                    200,
                    NO_STORE_HEADERS,
                    cors.headers
                );
            }
            const auth = await authenticateApiKey(request, env, cors.headers);
            if (!auth.ok) {
                return auth.response;
            }
            const periodKey = getPeriodKeyForMode(auth.tier.billing_mode);
            const state = await getAuthoritativeState(env, auth.keyHash, periodKey, auth.record.credits_mirror || 0);
            const remaining = computeRemainingForTier(auth.tier, state.used, state.credits_balance);
            const payg = auth.tier.billing_mode === 'payg'
                ? calculatePaygCost(state.used, auth.tier.payg_rate_zar)
                : null;
            return jsonResponse(
                {
                    auth_required: true,
                    account_id: resolveAccountId(auth.record, auth.keyHash),
                    key_prefix: auth.record.key_prefix,
                    owner_name: auth.record.owner_name,
                    plan: auth.tier.plan,
                    configured_plan: auth.tier.configured_plan,
                    pass_expired: auth.tier.pass_expired,
                    pass_expires_at: auth.record.pass_expires_at || null,
                    plan_label: auth.tier.label,
                    billing_mode: auth.tier.billing_mode,
                    active: auth.record.active !== false,
                    expires_at: auth.record.expires_at || null,
                    period: periodKey,
                    period_quota: auth.tier.period_quota,
                    monthly_quota: auth.tier.monthly_quota,
                    used: state.used,
                    remaining,
                    credits_balance: state.credits_balance,
                    credits_expired: auth.tier.credits_expired,
                    credits_expires_at: auth.record.credits_expires_at || null,
                    credits_lifetime_added: state.credits_lifetime_added,
                    credits_lifetime_used: state.credits_lifetime_used,
                    allow_credit_overage: auth.tier.allow_credit_overage,
                    payg,
                    max_count_per_request: auth.tier.max_count,
                    rate_limit_per_min: auth.tier.rpm,
                },
                200,
                NO_STORE_HEADERS,
                cors.headers
            );
        }

        // 2b. Encrypted Burn-After-Reading Claim Links (/v1/claim/info & /v1/claim)
        if ((path === '/v1/claim/info' || path === '/v1/claim') && request.method === 'POST') {
            if (!env || !env.API_KEYS_KV || !env.RATE_LIMITER) {
                return errorResponse('Claim service is temporarily unavailable.', 503, 'claim_unavailable', {}, {}, cors.headers);
            }
            const parsedClaim = await readJsonBodyWithLimit(request, MAX_POST_BODY_BYTES);
            if (!parsedClaim.ok) {
                return errorResponse(parsedClaim.error, parsedClaim.status, parsedClaim.code, {}, {}, cors.headers);
            }
            const body = parsedClaim.data;
            const token = String(body?.token || '').trim();
            if (!token || token.length < 16) {
                return errorResponse('Invalid claim token format.', 400, 'invalid_claim_token', {}, {}, cors.headers);
            }

            const claimHash = await sha256Hex(token);
            const kvKey = `claim:${claimHash}`;
            const claimStub = env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`claim:${claimHash}`));
            const [claimRec, claimStatus] = await Promise.all([
                env.API_KEYS_KV.get(kvKey, { type: 'json' }),
                claimStub.fetch('https://do/claim-status').then((r) => r.json()).catch(() => ({ burned: false })),
            ]);
            if (!claimRec || claimStatus.burned || (claimRec.claim_expires_at && Date.now() > Date.parse(claimRec.claim_expires_at))) {
                if (claimRec) {
                    await env.API_KEYS_KV.delete(kvKey);
                }
                return errorResponse(
                    'This claim link is invalid, expired, or has already been revealed.',
                    404,
                    'claim_not_found_or_used',
                    {},
                    {},
                    cors.headers
                );
            }

            if (path === '/v1/claim/info') {
                return jsonResponse(
                    {
                        valid: true,
                        account_id: claimRec.account_id,
                        owner_name: claimRec.owner_name,
                        key_prefix: claimRec.key_prefix,
                        plan: claimRec.plan,
                        plan_label: claimRec.plan_label,
                        billing_mode: claimRec.billing_mode,
                        period_quota: claimRec.period_quota,
                        credits_balance: claimRec.credits_balance,
                        expires_at: claimRec.expires_at || null,
                        requires_pin: Boolean(claimRec.requires_pin),
                        claim_expires_at: claimRec.claim_expires_at,
                    },
                    200,
                    NO_STORE_HEADERS,
                    cors.headers
                );
            }

            if (claimRec.requires_pin) {
                const providedPin = String(body?.pin || '').trim();
                const providedHash = providedPin ? await sha256Hex(`${token}:${providedPin}`) : '';
                const pinOk = Boolean(providedPin && claimRec.pin_hash && await timingSafeEqualAsync(providedHash, claimRec.pin_hash));
                if (!pinOk) {
                    if (claimStub) {
                        const failRes = await (
                            await claimStub.fetch('https://do/claim-pin-fail', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ max_failures: CLAIM_PIN_MAX_FAILURES }),
                            })
                        ).json();
                        if (failRes.locked) {
                            await env.API_KEYS_KV.delete(kvKey);
                            return errorResponse(
                                'Too many incorrect PIN attempts. This claim link has been destroyed for security.',
                                403,
                                'claim_locked',
                                {},
                                {},
                                cors.headers
                            );
                        }
                        return errorResponse(
                            `Incorrect PIN. ${failRes.remaining_attempts} attempt(s) remaining before this link self-destructs.`,
                            403,
                            'invalid_claim_pin',
                            { remaining_attempts: failRes.remaining_attempts },
                            {},
                            cors.headers
                        );
                    }
                    return errorResponse('Incorrect PIN.', 403, 'invalid_claim_pin', {}, {}, cors.headers);
                }
            }

            if (claimStub) {
                const burnRes = await (await claimStub.fetch('https://do/claim-burn', { method: 'POST' })).json();
                if (!burnRes.burned) {
                    await env.API_KEYS_KV.delete(kvKey);
                    return errorResponse(
                        'This claim link has already been used.',
                        404,
                        'claim_not_found_or_used',
                        {},
                        {},
                        cors.headers
                    );
                }
            }

            await env.API_KEYS_KV.delete(kvKey);

            let apiKey;
            try {
                apiKey = await decryptClaimKey(claimRec.ciphertext_b64, claimRec.iv_b64, token);
            } catch (_) {
                return errorResponse('Failed to decrypt claimed API key.', 500, 'claim_decrypt_failed', {}, {}, cors.headers);
            }

            return jsonResponse(
                {
                    api_key: apiKey,
                    account_id: claimRec.account_id,
                    owner_name: claimRec.owner_name,
                    key_prefix: claimRec.key_prefix,
                    plan: claimRec.plan,
                    plan_label: claimRec.plan_label,
                    billing_mode: claimRec.billing_mode,
                    period_quota: claimRec.period_quota,
                    credits_balance: claimRec.credits_balance,
                    expires_at: claimRec.expires_at || null,
                },
                200,
                NO_STORE_HEADERS,
                cors.headers
            );
        }

        if (!isUpstreamConfigured(upstreamBase)) {
            return errorResponse('API upstream service is currently unavailable.', 503, 'upstream_not_configured', {}, {}, cors.headers);
        }

        // 3. Public health check
        if (path === '/health' && (request.method === 'GET' || request.method === 'HEAD')) {
            try {
                const upstreamResp = await fetchWithTimeout(
                    `${upstreamBase}${path}`,
                    {
                        method: request.method,
                        headers: buildUpstreamHeaders(env, false, reqId),
                    },
                    UPSTREAM_HEALTH_TIMEOUT_MS
                );
                const outHeaders = new Headers(upstreamResp.headers);
                Object.entries(SECURITY_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
                Object.entries(cors.headers).forEach(([k, v]) => outHeaders.set(k, v));
                return new Response(upstreamResp.body, { status: upstreamResp.status, headers: outHeaders });
            } catch (err) {
                if (err && err.isTimeout) {
                    return errorResponse('Upstream health check timed out.', 504, 'gateway_timeout', {}, {}, cors.headers);
                }
                return errorResponse(`Failed to reach upstream: ${err.message}`, 502, 'upstream_unreachable', {}, {}, cors.headers);
            }
        }

        // 3b. Strict Origin-locked Instant Live Demo (/v1/demo/catalog & /v1/demo)
        if ((path === '/v1/demo/catalog' || path === '/v1/demo') && request.method === 'GET') {
            const originErr = requireDemoOrigin(request, env, cors.headers);
            if (originErr) {
                return originErr;
            }
            if (!env || !env.RATE_LIMITER) {
                return errorResponse('Rate limiter service is temporarily unavailable.', 503, 'rate_limiter_unavailable', {}, {}, cors.headers);
            }
            const ipHash = await sha256Hex(getClientIp(request));
            const demoStub = env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`demo_ip:${ipHash}`));
            const now = new Date();
            const minKey = getMinuteKey(now);
            const dayKey = getDayKey(now);

            if (path === '/v1/demo/catalog') {
                const rlData = await (
                    await demoStub.fetch('https://do/consume', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            minute_key: minKey,
                            rpm: DEMO_RPM,
                            billing_mode: 'monthly',
                            period_key: dayKey,
                            month_key: dayKey,
                            period_quota: DEMO_DAILY_QUOTA,
                            monthly_quota: DEMO_DAILY_QUOTA,
                            requested_count: 0,
                            seed_used: 0,
                            allow_credit_overage: false,
                        }),
                    })
                ).json();
                if (!rlData.allowed) {
                    return errorResponse(
                        `Demo rate limit exceeded (${DEMO_RPM} requests/minute). Please retry shortly.`,
                        429,
                        'rate_limited',
                        { limit_per_minute: DEMO_RPM },
                        { 'Retry-After': '60', 'X-RateLimit-Limit': String(DEMO_RPM), 'X-RateLimit-Remaining': '0' },
                        cors.headers
                    );
                }
                return serveCachedCatalog({
                    env,
                    ctx,
                    upstreamBase,
                    search: url.search,
                    reqId,
                    corsHeaders: cors.headers,
                    rpmLimit: DEMO_RPM,
                    rpmRemaining: Number(rlData.rpm_remaining ?? 0),
                });
            }

            const params = Object.fromEntries(url.searchParams.entries());
            const paramErr = validateQuestionParams(params);
            if (paramErr) {
                return errorResponse(paramErr, 400, 'invalid_parameters', {}, {}, cors.headers);
            }
            const requestedCount = params.count !== undefined && params.count !== '' ? Number(params.count) : 3;
            if (requestedCount > DEMO_MAX_COUNT) {
                return errorResponse(
                    `Live demo is capped at ${DEMO_MAX_COUNT} questions per request. Create a free developer account for up to 20 per request.`,
                    400,
                    'demo_count_limit_exceeded',
                    { max_count_per_request: DEMO_MAX_COUNT },
                    {},
                    cors.headers
                );
            }

            const safeQs = new URLSearchParams({
                grade: String(params.grade),
                subject: String(params.subject),
                topic: String(params.topic || 'all'),
                difficulty: String(params.difficulty || 'mixed'),
                count: String(requestedCount),
                mode: String(params.mode || 'mcq'),
                diagrams: String(params.diagrams || 'none'),
                fresh: 'false',
            });
            if (params.subtopic) {
                safeQs.set('subtopic', String(params.subtopic).slice(0, 80));
            }
            if (params.seed !== undefined && params.seed !== '' && Number.isInteger(Number(params.seed))) {
                safeQs.set('seed', String(Number(params.seed)));
            }

            const rlRes = await (
                await demoStub.fetch('https://do/consume', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        minute_key: minKey,
                        rpm: DEMO_RPM,
                        billing_mode: 'monthly',
                        period_key: dayKey,
                        month_key: dayKey,
                        period_quota: DEMO_DAILY_QUOTA,
                        monthly_quota: DEMO_DAILY_QUOTA,
                        requested_count: requestedCount,
                        seed_used: 0,
                        allow_credit_overage: false,
                    }),
                })
            ).json();

            if (!rlRes.allowed) {
                if (rlRes.reason === 'rate_limited') {
                    return errorResponse(
                        `Demo rate limit exceeded (${DEMO_RPM} requests/minute). Please retry shortly.`,
                        429,
                        'rate_limited',
                        { limit_per_minute: DEMO_RPM },
                        { 'Retry-After': '60', 'X-RateLimit-Limit': String(DEMO_RPM), 'X-RateLimit-Remaining': '0' },
                        cors.headers
                    );
                }
                const rem = Number(rlRes.remaining || 0);
                const curUsed = Number(rlRes.used || 0);
                return errorResponse(
                    `Daily Playground demo limit reached (${curUsed}/${DEMO_DAILY_QUOTA} questions used today, ${rem} remaining). Sign up free for 100 Qs/week or upgrade at quiz-api.dtech-services.co.za/dashboard.`,
                    429,
                    'demo_quota_exceeded',
                    {
                        billing_mode: 'demo',
                        period: dayKey,
                        plan: 'demo',
                        daily_quota: DEMO_DAILY_QUOTA,
                        used: curUsed,
                        remaining: rem,
                    },
                    {
                        'X-Plan': 'demo',
                        'X-Billing-Mode': 'demo',
                        'X-Quota-Period': dayKey,
                        'X-Quota-Limit': String(DEMO_DAILY_QUOTA),
                        'X-Quota-Used': String(curUsed),
                        'X-Quota-Remaining': String(rem),
                    },
                    cors.headers
                );
            }

            const rpmRemaining = Number(rlRes.rpm_remaining ?? 0);
            let reservedUsed = Number(rlRes.used ?? requestedCount);
            const reconcileDemo = async (quotaDelta) => {
                if (quotaDelta === 0) return reservedUsed;
                const d = await (
                    await demoStub.fetch('https://do/reconcile', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ period_key: dayKey, month_key: dayKey, quota_delta: quotaDelta }),
                    })
                ).json();
                return Number(d.used || 0);
            };

            try {
                const upstreamResp = await fetchWithTimeout(
                    `${upstreamBase}/v1/questions?${safeQs.toString()}`,
                    {
                        method: 'GET',
                        headers: buildUpstreamHeaders(env, false, reqId),
                    },
                    UPSTREAM_QUESTIONS_TIMEOUT_MS
                );
                const outHeaders = new Headers(upstreamResp.headers);
                Object.entries(SECURITY_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
                Object.entries(NO_STORE_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
                Object.entries(cors.headers).forEach(([k, v]) => outHeaders.set(k, v));
                outHeaders.set('X-DTech-Cache', 'BYPASS');

                if (upstreamResp.ok) {
                    let billedCount = requestedCount;
                    try {
                        const parsed = await upstreamResp.clone().json();
                        if (parsed && parsed.meta && typeof parsed.meta.count === 'number') {
                            billedCount = parsed.meta.count;
                        }
                    } catch (_) {}

                    let finalUsed = reservedUsed;
                    if (billedCount < requestedCount) {
                        const shortfall = Math.max(0, requestedCount - Math.max(0, billedCount));
                        finalUsed = await reconcileDemo(-shortfall);
                    }
                    const rem = Math.max(0, DEMO_DAILY_QUOTA - finalUsed);
                    outHeaders.set('X-Plan', 'demo');
                    outHeaders.set('X-Billing-Mode', 'demo');
                    outHeaders.set('X-Quota-Period', dayKey);
                    outHeaders.set('X-Quota-Limit', String(DEMO_DAILY_QUOTA));
                    outHeaders.set('X-Quota-Used', String(finalUsed));
                    outHeaders.set('X-Quota-Remaining', String(rem));
                    outHeaders.set('X-RateLimit-Limit', String(DEMO_RPM));
                    outHeaders.set('X-RateLimit-Remaining', String(rpmRemaining));
                } else {
                    await reconcileDemo(-requestedCount);
                    outHeaders.set('X-Plan', 'demo');
                    outHeaders.set('X-Billing-Mode', 'demo');
                }
                return new Response(upstreamResp.body, { status: upstreamResp.status, headers: outHeaders });
            } catch (err) {
                await reconcileDemo(-requestedCount);
                if (err && err.isTimeout) {
                    return errorResponse('Question engine timed out. Demo quota was not charged.', 504, 'gateway_timeout', {}, {}, cors.headers);
                }
                return errorResponse(`Failed to reach question engine upstream: ${err.message}`, 502, 'upstream_unreachable', {}, {}, cors.headers);
            }
        }

        // 4. Authenticated curriculum catalog (/v1/catalog) with atomic RPM protection
        if (path === '/v1/catalog' && request.method === 'GET') {
            let auth = null;
            let rl = null;
            if (authRequired) {
                auth = await authenticateApiKey(request, env, cors.headers);
                if (!auth.ok) {
                    return auth.response;
                }
                auth.corsHeaders = cors.headers;
                rl = await enforceDoRateAndQuota(env, auth, 0);
                if (!rl.ok) {
                    return rl.response;
                }
            }
            return serveCachedCatalog({
                env,
                ctx,
                upstreamBase,
                search: url.search,
                reqId,
                corsHeaders: cors.headers,
                rpmLimit: rl ? auth.tier.rpm : null,
                rpmRemaining: rl ? rl.rpmRemaining : null,
            });
        }

        // 5. Protected Question Generation (/v1/questions): Auth BEFORE body parsing & validation!
        if (path !== '/v1/questions') {
            return errorResponse(`Unknown route '${path}'.`, 404, 'not_found', {}, {}, cors.headers);
        }

        if (request.method !== 'GET' && request.method !== 'POST') {
            return errorResponse(`Method ${request.method} not allowed.`, 405, 'method_not_allowed', {}, {}, cors.headers);
        }

        let auth = null;
        if (authRequired) {
            auth = await authenticateApiKey(request, env, cors.headers);
            if (!auth.ok) {
                return auth.response;
            }
            auth.corsHeaders = cors.headers;
        }

        let params;
        let forwardBody = null;
        if (request.method === 'GET') {
            params = Object.fromEntries(url.searchParams.entries());
        } else {
            const lenHdr = Number(request.headers.get('Content-Length') || 0);
            if (lenHdr > MAX_POST_BODY_BYTES) {
                return errorResponse('Request payload too large.', 413, 'payload_too_large', {}, {}, cors.headers);
            }
            const rawBody = await request.text();
            if (rawBody.length > MAX_POST_BODY_BYTES) {
                return errorResponse('Request payload too large.', 413, 'payload_too_large', {}, {}, cors.headers);
            }
            try {
                params = JSON.parse(rawBody || '{}');
            } catch (_) {
                return errorResponse('Invalid JSON body.', 400, 'invalid_json', {}, {}, cors.headers);
            }
            if (!params || typeof params !== 'object' || Array.isArray(params)) {
                return errorResponse('Request body must be a JSON object.', 400, 'invalid_body', {}, {}, cors.headers);
            }
            forwardBody = rawBody;
        }

        const paramErr = validateQuestionParams(params);
        if (paramErr) {
            return errorResponse(paramErr, 400, 'invalid_parameters', {}, {}, cors.headers);
        }

        const requestedCount = params.count !== undefined && params.count !== null && params.count !== ''
            ? Number(params.count)
            : 20;
        if (!Number.isInteger(requestedCount) || requestedCount < 1 || requestedCount > ABSOLUTE_MAX_COUNT) {
            return errorResponse(`'count' must be an integer between 1 and ${ABSOLUTE_MAX_COUNT}.`, 400, 'invalid_parameters', {}, {}, cors.headers);
        }
        if (request.method === 'POST') {
            forwardBody = JSON.stringify({ ...params, count: requestedCount });
        }

        let rlState = null;
        if (auth) {
            if (requestedCount > auth.tier.max_count) {
                return errorResponse(
                    `Requested count (${requestedCount}) exceeds your '${auth.tier.label}' plan limit of ${auth.tier.max_count} questions per request.`,
                    400,
                    'plan_count_limit_exceeded',
                    { plan: auth.tier.plan, max_count_per_request: auth.tier.max_count },
                    {},
                    cors.headers
                );
            }
            rlState = await enforceDoRateAndQuota(env, auth, requestedCount);
            if (!rlState.ok) {
                return rlState.response;
            }
        }

        const reconcileUsage = async (quotaDelta, creditRefund = 0) => {
            if (!auth || !rlState || (quotaDelta === 0 && creditRefund === 0)) {
                return {
                    used: rlState ? rlState.reservedUsed : 0,
                    credits_balance: rlState ? rlState.creditsBalance : 0,
                };
            }
            const stub = getKeyLimiterStub(env, auth.keyHash);
            const r = await stub.fetch('https://do/reconcile', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    period_key: rlState.periodKey,
                    month_key: rlState.periodKey,
                    quota_delta: quotaDelta,
                    credit_refund: creditRefund,
                }),
            });
            const d = await r.json();
            return {
                used: Number(d.used || 0),
                credits_balance: Number(d.credits_balance ?? rlState.creditsBalance ?? 0),
            };
        };

        try {
            const upstreamResp = await fetchWithTimeout(
                `${upstreamBase}${path}${url.search}`,
                {
                    method: request.method,
                    headers: buildUpstreamHeaders(env, forwardBody !== null, reqId),
                    body: forwardBody,
                },
                UPSTREAM_QUESTIONS_TIMEOUT_MS
            );

            const outHeaders = new Headers(upstreamResp.headers);
            Object.entries(SECURITY_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
            Object.entries(NO_STORE_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
            Object.entries(cors.headers).forEach(([k, v]) => outHeaders.set(k, v));
            outHeaders.set('X-DTech-Cache', 'BYPASS');

            if (auth && upstreamResp.ok) {
                let billedCount = requestedCount;
                try {
                    const parsed = await upstreamResp.clone().json();
                    if (parsed && parsed.meta && typeof parsed.meta.count === 'number') {
                        billedCount = parsed.meta.count;
                    }
                } catch (_) {}

                let finalUsed = rlState.reservedUsed;
                let finalCreditsBalance = rlState.creditsBalance;
                let finalCreditsCharged = rlState.chargedCredits;

                if (billedCount < requestedCount) {
                    const shortfall = Math.max(0, requestedCount - Math.max(0, billedCount));
                    let quotaDelta = 0;
                    let creditRefund = 0;
                    if (auth.tier.billing_mode === 'credits') {
                        quotaDelta = -shortfall;
                        creditRefund = shortfall;
                    } else if (auth.tier.billing_mode === 'payg') {
                        quotaDelta = -shortfall;
                        creditRefund = 0;
                    } else {
                        // Refund overage credits first, then period quota
                        creditRefund = Math.min(shortfall, rlState.chargedCredits);
                        quotaDelta = -(shortfall - creditRefund);
                    }
                    const recState = await reconcileUsage(quotaDelta, creditRefund);
                    finalUsed = recState.used;
                    finalCreditsBalance = recState.credits_balance;
                    finalCreditsCharged = Math.max(0, rlState.chargedCredits - creditRefund);
                }

                const rem = computeRemainingForTier(auth.tier, finalUsed, finalCreditsBalance);
                const hdrPeriod = auth.tier.billing_mode === 'credits' ? 'credits' : rlState.periodKey;
                outHeaders.set('X-Plan', auth.tier.plan);
                outHeaders.set('X-Billing-Mode', auth.tier.billing_mode);
                outHeaders.set('X-Quota-Period', hdrPeriod);
                outHeaders.set('X-Quota-Limit', String(auth.tier.period_quota));
                outHeaders.set('X-Quota-Used', String(finalUsed));
                outHeaders.set('X-Quota-Remaining', String(rem));
                outHeaders.set('X-Credits-Balance', String(finalCreditsBalance));
                outHeaders.set('X-Credits-Charged', String(finalCreditsCharged));
                outHeaders.set('X-RateLimit-Limit', String(auth.tier.rpm));
                outHeaders.set('X-RateLimit-Remaining', String(rlState.rpmRemaining));
            } else if (auth) {
                await reconcileUsage(-rlState.chargedQuota, rlState.chargedCredits);
                outHeaders.set('X-Plan', auth.tier.plan);
                outHeaders.set('X-Billing-Mode', auth.tier.billing_mode);
            }

            return new Response(upstreamResp.body, {
                status: upstreamResp.status,
                headers: outHeaders,
            });
        } catch (err) {
            if (auth && rlState) {
                await reconcileUsage(-rlState.chargedQuota, rlState.chargedCredits);
            }
            if (err && err.isTimeout) {
                return errorResponse(
                    'Question engine timed out while generating questions. Your quota was not charged.',
                    504,
                    'gateway_timeout',
                    {},
                    {},
                    cors.headers
                );
            }
            return errorResponse(
                `Failed to reach question engine upstream: ${err.message}`,
                502,
                'upstream_unreachable',
                {},
                {},
                cors.headers
            );
        }
}

export default {
    async fetch(request, env, ctx) {
        const incomingRid = (request.headers.get('X-Request-Id') || '').trim();
        const reqId = /^[A-Za-z0-9._-]{1,64}$/.test(incomingRid)
            ? incomingRid
            : (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function'
                ? crypto.randomUUID()
                : `${Date.now()}-${Math.random().toString(16).slice(2, 10)}`);
        let resp;
        try {
            resp = await handleFetch(request, env, ctx, reqId);
        } catch (err) {
            console.error('[gateway] Unhandled exception:', err && err.stack ? err.stack : err);
            const cors = evaluateCors(request, env, { isAdmin: false, allowAuthHeaders: false });
            resp = errorResponse(
                'Internal gateway error.',
                500,
                'internal_error',
                {},
                {},
                cors.allowed ? cors.headers : { Vary: 'Origin' }
            );
        }
        const outHeaders = new Headers(resp.headers);
        if (!outHeaders.has('X-Request-Id')) {
            outHeaders.set('X-Request-Id', reqId);
        }
        return new Response(resp.body, {
            status: resp.status,
            statusText: resp.statusText,
            headers: outHeaders,
        });
    },

    async scheduled(event, env, ctx) {
        const upstreamBase = getUpstreamBase(env);
        if (!isUpstreamConfigured(upstreamBase)) {
            return;
        }
        ctx.waitUntil(
            (async () => {
                try {
                    const resp = await fetchWithTimeout(
                        `${upstreamBase}/health`,
                        {
                            method: 'GET',
                            headers: { Accept: 'application/json', 'User-Agent': 'DTech-HealthMonitor-Cron/1.0' },
                        },
                        UPSTREAM_HEALTH_TIMEOUT_MS
                    );
                    await resp.text().catch(() => '');
                    if (!resp.ok) {
                        console.error(`[gateway-cron] Origin /health returned HTTP ${resp.status}`);
                    }
                } catch (err) {
                    console.error('[gateway-cron] Origin /health check failed:', err?.message || err);
                }
            })()
        );
    },
};
