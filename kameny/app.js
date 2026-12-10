(function () {
  var BASE = '/kameny-zmizelych/';
  var norm = function (t) { return String(t).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); };
  var esc = function (t) { var d = document.createElement('div'); d.textContent = t; return d.innerHTML; };

  // mobilní menu
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
  if (btn && nav) btn.addEventListener('click', function () { var o = nav.classList.toggle('open'); btn.setAttribute('aria-expanded', o); });

  // video – YouTube (nocookie) až po kliknutí
  document.querySelectorAll('.video[data-yt]').forEach(function (v) {
    v.querySelector('button').addEventListener('click', function () {
      v.innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + encodeURIComponent(v.getAttribute('data-yt')) +
        '?autoplay=1&rel=0" title="Video" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>';
    });
  });

  // karty na stránce Místa: Místa s příběhem / Další místa
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.ptabs [role=tab]'));
  var showTab = function (id, focus) {
    tabs.forEach(function (t) {
      var on = t.getAttribute('aria-controls') === id;
      t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      if (on && focus) t.focus();
    });
  };
  if (tabs.length) {
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { showTab(t.getAttribute('aria-controls')); });
      t.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { var n = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length]; showTab(n.getAttribute('aria-controls'), true); }
      });
    });
    var fromHash = function () {
      var h = location.hash.slice(1); if (!h) return;
      var el = document.getElementById(h), panel = el && el.closest('[role=tabpanel]');
      if (panel) { showTab(panel.id); setTimeout(function () { el.scrollIntoView(); }, 0); }
    };
    window.addEventListener('hashchange', fromHash); fromHash();
  }

  // hledání (Místa, Jména A–Z, Transporty)
  var form = document.querySelector('[data-search]');
  if (form) {
    var input = form.querySelector('input'), info = form.querySelector('[data-search-info]'), def = info.textContent;
    var items = Array.prototype.slice.call(document.querySelectorAll('[data-list] [data-item]'));
    var groups = Array.prototype.slice.call(document.querySelectorAll('[data-list] [data-group]'));
    var empty = document.querySelector('[data-search-empty]');
    var run = function () {
      var q = norm(input.value.trim()), n = 0;
      items.forEach(function (it) { var ok = !q || it.getAttribute('data-text').indexOf(q) > -1; it.hidden = !ok; if (ok) n++; });
      groups.forEach(function (g) { g.hidden = !g.querySelector('[data-item]:not([hidden])'); });
      info.textContent = q ? 'Nalezeno: ' + n + ' z ' + items.length : def;
      if (empty) empty.hidden = n > 0;
      if (tabs.length) {
        if (q) tabs.forEach(function (t) { var pn = document.getElementById(t.getAttribute('aria-controls')); pn.hidden = !pn.querySelector('[data-item]:not([hidden])'); });
        else showTab((tabs.filter(function (t) { return t.getAttribute('aria-selected') === 'true'; })[0] || tabs[0]).getAttribute('aria-controls'));
      }
    };
    form.addEventListener('submit', function (e) { e.preventDefault(); });
    input.addEventListener('input', run);
    var q0 = new URLSearchParams(location.search).get('q');
    if (q0) { input.value = q0; run(); }
  }

  // mapy – Leaflet se načte jen tam, kde je mapa
  var maps = document.querySelectorAll('.map[data-points]');
  if (!maps.length) return;
  var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = BASE + 'vendor/leaflet/leaflet.css'; document.head.appendChild(css);
  var s = document.createElement('script'); s.src = BASE + 'vendor/leaflet/leaflet.js';
  s.onload = function () {
    var icon = L.divIcon({ className: '', html: '<div class="pin"></div>', iconSize: [22, 22], iconAnchor: [4, 26], popupAnchor: [7, -24] });
    maps.forEach(function (el) {
      var pts = JSON.parse(el.getAttribute('data-points'));
      var m = L.map(el, { scrollWheelZoom: false });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' }).addTo(m);
      var b = [];
      pts.forEach(function (p) {
        var html = '<div class="mpop">' + (p.img ? '<img src="' + esc(p.img) + '" alt="">' : '') +
          '<b>' + esc(p.title) + '</b><span>' + esc(p.addr) + ' · ' + esc(p.count) + '</span>' + p.names.map(esc).join(', ') +
          '<br><a class="btn btn--y" href="' + esc(p.href) + '">' + esc(p.btn || 'Číst příběhy') + '</a></div>';
        L.marker([p.lat, p.lng], { icon: icon, title: p.title, alt: p.title, keyboard: true }).addTo(m).bindPopup(html, { maxWidth: 264 });
        b.push([p.lat, p.lng]);
      });
      if (b.length === 1) m.setView(b[0], 17); else m.fitBounds(b, { padding: [30, 30], maxZoom: 16 });
    });
  };
  document.head.appendChild(s);
})();
