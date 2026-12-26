/* Kutilský koutek – filtr a řazení na stránce sortimentu.
   Kategorie (druh výrobku): vždy je vybraná právě jedna, po načtení "Vše".
   Štítky (např. S osvětlením): přepínače, které se kombinují s kategorií.
   Řazení: výchozí pořadí, cena (od nejnižší / nejvyšší), název A–Z / Z–A. */
(function () {
  var catButtons = document.querySelectorAll('.filter-btn[data-tag]');
  var featButtons = document.querySelectorAll('.filter-btn[data-feature]');
  var sortSelect = document.getElementById('sort-select');
  var grid = document.getElementById('products-grid');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.product-card'));
  var noMatch = document.getElementById('no-match');
  if (!catButtons.length && !featButtons.length && !sortSelect) return;

  var activeTag = 'all';
  var activeFeatures = {};

  function apply() {
    var required = Object.keys(activeFeatures);
    var shown = 0;
    cards.forEach(function (card) {
      var tags = (card.dataset.tags || '').split(' ');
      var ok = (activeTag === 'all' || tags.indexOf(activeTag) !== -1) &&
        required.every(function (f) { return tags.indexOf(f) !== -1; });
      card.classList.toggle('is-hidden', !ok);
      if (ok) shown++;
    });
    if (noMatch) noMatch.classList.toggle('is-hidden', shown > 0);
  }

  /* Řazení: výrobky bez ceny ("Cena na dotaz") jdou při řazení podle ceny vždy na konec.
     Při shodě rozhoduje výchozí pořadí. */
  function byOrder(a, b) { return Number(a.dataset.order) - Number(b.dataset.order); }

  function priceOf(card) {
    var v = card.dataset.price;
    return v === '' || v === undefined ? null : Number(v);
  }

  function comparator(mode) {
    if (mode === 'price-asc' || mode === 'price-desc') {
      var dir = mode === 'price-asc' ? 1 : -1;
      return function (a, b) {
        var pa = priceOf(a), pb = priceOf(b);
        if (pa === null && pb === null) return byOrder(a, b);
        if (pa === null) return 1;
        if (pb === null) return -1;
        return pa === pb ? byOrder(a, b) : (pa - pb) * dir;
      };
    }
    if (mode === 'title-asc' || mode === 'title-desc') {
      var d = mode === 'title-asc' ? 1 : -1;
      return function (a, b) {
        var r = (a.dataset.title || '').localeCompare(b.dataset.title || '', 'cs', { sensitivity: 'base' });
        return r === 0 ? byOrder(a, b) : r * d;
      };
    }
    return byOrder;
  }

  function sortCards() {
    var sorted = cards.slice().sort(comparator(sortSelect ? sortSelect.value : 'default'));
    sorted.forEach(function (card) { grid.insertBefore(card, noMatch); });
  }

  catButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      activeTag = btn.dataset.tag;
      catButtons.forEach(function (b) { b.classList.toggle('active', b === btn); });
      apply();
    });
  });

  featButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var on = !btn.classList.contains('active');
      btn.classList.toggle('active', on);
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (on) { activeFeatures[btn.dataset.feature] = true; } else { delete activeFeatures[btn.dataset.feature]; }
      apply();
    });
  });

  if (sortSelect && grid) {
    sortSelect.addEventListener('change', sortCards);
    /* Prohlížeč může po návratu na stránku obnovit zvolenou hodnotu, bez změny pořadí. */
    if (sortSelect.value !== 'default') sortCards();
  }
})();
