const CACHE_PREFIX = 'dtech-app-shell-v';
const INITIAL_CACHE_NAME = CACHE_PREFIX + '1';
const ASSETS_TO_CACHE = [
  '/',
  '/index.html',
  '/login.html',
  '/signup.html',
  '/dashboard.html',
  '/offline.html',
  '/quiz.html',
  '/subjects.html',
  '/bullet.html',
  '/bullet_settings.html',
  '/bullet_leaderboard.html',
  '/hall_of_fame.html',
  '/test_run_grades.html',
  '/test_run_subjects.html',
  '/test_run_quiz.html',
  '/weekly_quiz.html',
  '/profile.html',
  '/ecosystem.html',
  '/public_profile.html',
  '/store.html',
  '/stats.html',
  '/leaderboard.html',
  '/global_leaderboard.html',
  '/privacy.html',
  '/terms.html',
  '/delete_account.html',
  '/app.webmanifest',
  '/dtech_cosmetics.js',
  '/shared_nav.js',
  '/dtech_diagrams.js',
  '/security.js',
  '/offline_engine.js',
  '/firebase_config.js',
  '/register_sw.js',
  '/update_timer.js',
  '/map.json',
  '/logo.png'
];

const CDN_ASSETS_TO_CACHE = [
  'https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js',
  'https://cdn.jsdelivr.net/npm/canvas-confetti@1.6.0/dist/confetti.browser.min.js',
  'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css',
  'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js',
  'https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js'
];

async function cacheCdnAssetsBestEffort(cache) {
  await Promise.all(
    CDN_ASSETS_TO_CACHE.map(async (cdnUrl) => {
      try {
        const res = await fetch(cdnUrl, { mode: 'cors' });
        if (res && res.ok) {
          await cache.put(cdnUrl, res);
        }
      } catch (_) {}
    })
  );
}

let cachedActiveCacheName = null;
let isUpdating = false;

// Force a fresh read of the cache keys to avoid stale memoization during lifecycle transitions
async function getActiveCacheName(forceRefresh = false) {
  if (cachedActiveCacheName && !forceRefresh) return cachedActiveCacheName;

  const cacheNames = await caches.keys();
  // Filter for our main caches and sort descending
  const mainCaches = cacheNames.filter(name => name.startsWith(CACHE_PREFIX) && !name.includes('temp'));
  if (mainCaches.length > 0) {
    mainCaches.sort((a, b) => {
      const numA = parseInt(a.replace(CACHE_PREFIX, '')) || 0;
      const numB = parseInt(b.replace(CACHE_PREFIX, '')) || 0;
      return numB - numA;
    });
    cachedActiveCacheName = mainCaches[0];
    return cachedActiveCacheName;
  }
  cachedActiveCacheName = INITIAL_CACHE_NAME;
  return cachedActiveCacheName;
}

self.addEventListener('install', (event) => {
  // We only run a basic install for the very first time the SW registers.
  // Subsequent updates are handled entirely by the UPDATE_CACHE atomic process.
  // This prevents standard SW updates from non-atomically overwriting or destroying dynamic caches.
  event.waitUntil(
    (async () => {
      const cacheNames = await caches.keys();
      const hasExistingCache = cacheNames.some(name => name.startsWith(CACHE_PREFIX) && !name.includes('temp'));

      if (!hasExistingCache) {
        const cache = await caches.open(INITIAL_CACHE_NAME);
        await cache.addAll(ASSETS_TO_CACHE);
        await cacheCdnAssetsBestEffort(cache);
      }
      await self.skipWaiting();
    })()
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      // Clear memoization to ensure we read the latest state
      cachedActiveCacheName = null;
      await self.clients.claim();
      // We intentionally do NOT delete old caches here.
      // Cache cleanup is exclusively handled by the atomic UPDATE_CACHE process.
    })()
  );
});

// Cache-first strategy for static assets
self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);

  const isCdnAsset = url.origin === 'https://cdn.jsdelivr.net' || url.origin === 'https://cdnjs.cloudflare.com';

  // We only cache same-origin requests and whitelisted CDNs, except datasets/APIs
  if (url.origin !== location.origin && !isCdnAsset) return;
  if (url.pathname.startsWith('/api/')) return;
  if (url.pathname.startsWith('/dataset/')) return;

  // Network-first for manifest.json & version.json so updates never serve stale metadata
  if (url.pathname === '/manifest.json' || url.pathname === '/version.json') {
    event.respondWith(
      fetch(event.request, { cache: 'no-store' })
        .then(async (netRes) => {
          if (netRes && netRes.ok) {
            const activeCacheName = await getActiveCacheName();
            const cache = await caches.open(activeCacheName);
            cache.put(event.request, netRes.clone());
          }
          return netRes;
        })
        .catch(async () => {
          const cached = await caches.match(event.request, { ignoreSearch: true });
          if (cached) return cached;
          return new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } });
        })
    );
    return;
  }

  event.respondWith(
    (async () => {
      const activeCacheName = await getActiveCacheName();
      const cachedResponse = await caches.match(event.request, { ignoreSearch: true });

      // 1. & 4. If in cache, serve IMMEDIATELY (Offline navigation guard)
      if (cachedResponse) {
        return cachedResponse;
      }

      // If NOT in cache, attempt network
      return fetch(event.request).then((networkResponse) => {
        // 1. Cache immediately on success (Never lose a page / asset)
        if (networkResponse && networkResponse.status === 200 && (networkResponse.type === 'basic' || networkResponse.type === 'cors')) {
          const responseToCache = networkResponse.clone();
          caches.open(activeCacheName).then((cache) => {
            cache.put(event.request, responseToCache);
          });
        }
        return networkResponse;
      }).catch(async () => {
        // 5. Smart Retry & Fallback (if network fails and it wasn't in cache)
        if (event.request.destination === 'document' || url.pathname.endsWith('.html')) {
          const cache = await caches.open(activeCacheName);

          const offlineCache = await cache.match('/offline.html');
          if (offlineCache) return offlineCache;

          const dashboardCache = await cache.match('/dashboard.html');
          if (dashboardCache) return dashboardCache;

          return new Response(
            '<html><body><h2>Offline</h2><p>Please connect to the internet.</p><button onclick="window.location.reload()">Retry</button></body></html>',
            { headers: { 'Content-Type': 'text/html' } }
          );
        }
        throw new Error('Network and cache failed');
      });
    })()
  );
});

// 3. & 6. Atomic Cache Update
self.addEventListener('message', (event) => {
  if (event.data === 'UPDATE_CACHE') {
    if (isUpdating) {
        console.log('[SW] Update already in progress. Ignoring duplicate trigger.');
        return;
    }
    isUpdating = true;

    event.waitUntil(
      (async () => {
        let newCacheName = null;
        let tempCacheName = null;
        let promotionSuccessful = false;
        try {
          // Force refresh active cache name to ensure we are updating from the latest state
          const activeCacheName = await getActiveCacheName(true);
          const currentVersion = parseInt(activeCacheName.replace(CACHE_PREFIX, '')) || 0;
          const nextVersion = currentVersion + 1;
          newCacheName = CACHE_PREFIX + nextVersion;
          tempCacheName = 'dtech-app-shell-temp-' + Date.now();

          const tempCache = await caches.open(tempCacheName);

          // Download all static assets into a temporary cache
          await Promise.all(ASSETS_TO_CACHE.map(async (asset) => {
            const response = await fetch(asset, { cache: 'no-store' });
            if (!response.ok) throw new Error('Failed to fetch ' + asset);
            if (response.type === 'opaque') throw new Error('Opaque response for ' + asset);

            // Protect against captive portals serving HTML instead of JS/CSS
            const contentType = response.headers.get('content-type');
            if (!asset.endsWith('.html') && asset !== '/' && !asset.endsWith('.png')) {
              if (contentType && contentType.includes('text/html')) {
                throw new Error('Captive portal detected for ' + asset);
              }
            }
            await tempCache.put(asset, response);
          }));

          // Verify everything was downloaded
          const tempCachedRequests = await tempCache.keys();
          const tempCachedUrls = tempCachedRequests.map(req => new URL(req.url).pathname);
          const allDownloaded = ASSETS_TO_CACHE.every(asset => {
             const normalizedAsset = asset === '/' ? '/' : asset;
             return tempCachedUrls.includes(normalizedAsset);
          });

          if (!allDownloaded) throw new Error('Not all assets downloaded');

          // Explicitly verify critical files exist
          const criticalFiles = ['/', '/login.html', '/offline_engine.js', '/register_sw.js'];
          for (const file of criticalFiles) {
            if (!tempCachedUrls.includes(file)) {
              throw new Error('Critical file missing from temp cache: ' + file);
            }
          }

          // Atomic promotion: create the new versioned cache
          const newCache = await caches.open(newCacheName);

          // 1. Copy over verified static assets
          for (const request of tempCachedRequests) {
            const response = await tempCache.match(request);
            await newCache.put(request, response);
          }

          // Best-effort refresh of CDN libraries for offline LaTeX & UI
          await cacheCdnAssetsBestEffort(newCache);

          // 2. Carry over any dynamic/runtime cached pages from the old cache
          const oldCache = await caches.open(activeCacheName);
          const oldRequests = await oldCache.keys();
          for (const oldReq of oldRequests) {
            const urlPath = new URL(oldReq.url).pathname;
            const normalizedPath = urlPath === '/' ? '/' : urlPath;
            if (!ASSETS_TO_CACHE.includes(normalizedPath)) {
               const oldResponse = await oldCache.match(oldReq);
               if (oldResponse) await newCache.put(oldReq, oldResponse);
            }
          }

          promotionSuccessful = true;
          cachedActiveCacheName = newCacheName; // Update active cache reference instantly

          // Clean up old caches and the temp cache
          const cacheNames = await caches.keys();
          await Promise.all(
            cacheNames.map((name) => {
              if (name !== newCacheName && name.startsWith(CACHE_PREFIX)) {
                return caches.delete(name);
              }
            })
          );

          await caches.delete(tempCacheName);
          console.log('[SW] Atomic update complete. Promoted to ' + newCacheName);

        } catch (error) {
          console.error('[SW] Atomic update failed, retaining old cache:', error);
          // Cleanup temp caches and incomplete new caches if failed
          if (tempCacheName) await caches.delete(tempCacheName);
          if (newCacheName && !promotionSuccessful) {
             await caches.delete(newCacheName);
          }

          // Failsafe cleanup of any orphaned temp caches
          const cacheNames = await caches.keys();
          for (const name of cacheNames) {
            if (name.includes('temp')) {
              await caches.delete(name);
            }
          }
        } finally {
            isUpdating = false;
        }
      })()
    );
  } else if (event.data && typeof event.data === 'object' && event.data.type === 'START_OFFLINE_SYNC') {
    const grade = event.data.grade || 'grade12';
    const subjectsCsv = event.data.subjects || '';
    event.waitUntil(runBackgroundDatasetSync(grade, subjectsCsv));
  }
});

let swSyncInProgress = false;

function _openSwOfflineDb() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open('dtech_offline_db', 1);
    req.onupgradeneeded = (e) => {
      const db = e.target.result;
      if (!db.objectStoreNames.contains('manifest')) db.createObjectStore('manifest', { keyPath: 'id' });
      if (!db.objectStoreNames.contains('datasets')) {
        const ds = db.createObjectStore('datasets', { keyPath: 'path' });
        ds.createIndex('grade', 'grade', { unique: false });
        ds.createIndex('subject', 'subject', { unique: false });
      }
      if (!db.objectStoreNames.contains('user')) db.createObjectStore('user', { keyPath: 'id' });
      if (!db.objectStoreNames.contains('sync_queue')) {
        const sq = db.createObjectStore('sync_queue', { keyPath: 'id', autoIncrement: true });
        sq.createIndex('status', 'status', { unique: false });
      }
      if (!db.objectStoreNames.contains('metadata')) db.createObjectStore('metadata', { keyPath: 'key' });
    };
    req.onsuccess = (e) => resolve(e.target.result);
    req.onerror = (e) => reject(e.target.error);
  });
}

function _idbGetAll(db, storeName) {
  return new Promise((resolve, reject) => {
    const tx = db.transaction([storeName], 'readonly');
    const req = tx.objectStore(storeName).getAll();
    req.onsuccess = () => resolve(req.result || []);
    req.onerror = () => reject(req.error);
  });
}

function _idbPut(db, storeName, val) {
  return new Promise((resolve, reject) => {
    const tx = db.transaction([storeName], 'readwrite');
    const req = tx.objectStore(storeName).put(val);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function runBackgroundDatasetSync(grade, subjectsCsv = '') {
  if (swSyncInProgress) return;
  swSyncInProgress = true;
  const channel = typeof BroadcastChannel !== 'undefined' ? new BroadcastChannel('dtech-offline-sync') : null;
  try {
    const subjectSet = subjectsCsv
      ? new Set(subjectsCsv.split(',').map(s => s.trim()).filter(Boolean))
      : null;
    const res = await fetch('/manifest.json?t=' + Date.now(), { cache: 'no-store' });
    if (!res.ok) return;
    const remoteManifest = await res.json();
    const targets = remoteManifest.datasets.filter(ds => {
      if (ds.grade === '') return true;
      if (ds.grade !== grade) return false;
      return !subjectSet || subjectSet.has(ds.subject);
    });
    const db = await _openSwOfflineDb();
    const existing = await _idbGetAll(db, 'datasets');
    const existingMap = new Map(existing.map(x => [x.path, x.hash]));
    let done = 0;
    const total = targets.length;

    for (const ds of targets) {
      if (existingMap.get(ds.path) === ds.hash) {
        done++;
        if (channel) channel.postMessage({ type: 'progress', current: done, total });
        continue;
      }
      const shortHash = (ds.hash || '').slice(0, 10);
      const fileRes = await fetch(`${ds.path}${shortHash ? '?h=' + shortHash : ''}`, { cache: 'no-store' });
      if (!fileRes.ok) throw new Error(`HTTP ${fileRes.status} for ${ds.path}`);
      const buf = await fileRes.arrayBuffer();
      if (self.crypto && self.crypto.subtle && ds.hash) {
        const hashBuf = await self.crypto.subtle.digest('SHA-256', buf);
        const hashHex = Array.from(new Uint8Array(hashBuf)).map(b => b.toString(16).padStart(2, '0')).join('');
        if (hashHex !== ds.hash) throw new Error(`Hash mismatch for ${ds.path}`);
      }
      const data = JSON.parse(new TextDecoder('utf-8').decode(buf));
      await _idbPut(db, 'datasets', {
        path: ds.path,
        grade: ds.grade,
        subject: ds.subject,
        hash: ds.hash,
        data: data,
        updatedAt: Date.now()
      });
      done++;
      if (channel) channel.postMessage({ type: 'progress', current: done, total });
    }
    await _idbPut(db, 'manifest', { id: 'latest', version: remoteManifest.version, downloadedGrade: grade });
    if (channel) channel.postMessage({ type: 'complete', total });
  } catch (err) {
    console.warn('[SW] Background dataset sync paused:', err);
  } finally {
    if (channel) channel.close();
    swSyncInProgress = false;
  }
}
