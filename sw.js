'use strict';

// No fetch interception or offline cache: authentication and API requests
// continue through the browser's normal network handling.
self.addEventListener('install', event => {
  self.skipWaiting();
});
self.addEventListener('activate', event => {
  event.waitUntil(self.clients.claim());
});
