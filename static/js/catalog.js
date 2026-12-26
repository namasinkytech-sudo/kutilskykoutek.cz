/* Kutilský koutek – filtr na stránce sortimentu.
   Kategorie (druh výrobku): vždy je vybraná právě jedna, po načtení "Vše".
   Štítky (např. S osvětlením): přepínače, které se kombinují s kategorií. */
(function () {
  var catButtons = document.querySelectorAll('.filter-btn[data-tag]');
  var featButtons = document.querySelectorAll('.filter-btn[data-feature]');
  var cards = document.querySelectorAll('.product-card');
  var noMatch = document.getElementById('no-match');
  if (!catButtons.length && !featButtons.length) return;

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
})();
