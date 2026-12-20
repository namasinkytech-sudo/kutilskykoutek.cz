/* Kutilský koutek – filtr kategorií na stránce sortimentu.
   Po načtení je vždy aktivní "Vše". */
(function () {
  var buttons = document.querySelectorAll('.filter-btn');
  var cards = document.querySelectorAll('.product-card');
  if (!buttons.length) return;

  buttons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var tag = btn.dataset.tag;
      buttons.forEach(function (b) { b.classList.toggle('active', b === btn); });
      cards.forEach(function (card) {
        var tags = (card.dataset.tags || '').split(' ');
        card.classList.toggle('is-hidden', tag !== 'all' && tags.indexOf(tag) === -1);
      });
    });
  });
})();
