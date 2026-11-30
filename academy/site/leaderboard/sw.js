/* The October Challenge leaderboard has been retired. Phones that installed
   its service worker pick up this version, which removes itself and its
   caches so nothing old is ever served again. */
self.addEventListener("install", function () { self.skipWaiting(); });
self.addEventListener("activate", function (e) {
  e.waitUntil(
    caches.keys()
      .then(function (keys) {
        return Promise.all(keys.filter(function (k) { return k.indexOf("lotus-leaderboard-") === 0; })
          .map(function (k) { return caches.delete(k); }));
      })
      .then(function () { return self.registration.unregister(); })
  );
});
