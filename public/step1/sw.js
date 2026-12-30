// 앱으로 설치되기 위한 최소 서비스워커 (저장·캐시 없음, 항상 최신 화면을 불러옴)
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function () {});
