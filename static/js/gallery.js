/* Kutilský koutek – galerie a lightbox na detailu výrobku. */
(function () {
  var data = document.getElementById('gallery-data');
  if (!data) return;
  var images = JSON.parse(data.textContent);
  var mainImg = document.querySelector('.product-main-img');
  var current = 0;
  var lb, lbImg, lbPrev, lbNext, lbCounter;

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    e.className = cls;
    if (html) e.innerHTML = html;
    return e;
  }

  function build() {
    lb = el('div', 'lightbox');
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    var close = el('button', 'lightbox__close', '&times;');
    close.setAttribute('aria-label', 'Zavřít');
    lbPrev = el('button', 'lightbox__prev', '&#8249;');
    lbPrev.setAttribute('aria-label', 'Předchozí');
    lbNext = el('button', 'lightbox__next', '&#8250;');
    lbNext.setAttribute('aria-label', 'Další');
    lbImg = el('img', 'lightbox__img');
    lbImg.alt = mainImg ? mainImg.alt : '';
    lbCounter = el('div', 'lightbox__counter');
    close.addEventListener('click', hide);
    lbPrev.addEventListener('click', function () { show(current - 1); });
    lbNext.addEventListener('click', function () { show(current + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) hide(); });
    [close, lbPrev, lbImg, lbNext, lbCounter].forEach(function (c) { lb.appendChild(c); });
    document.body.appendChild(lb);
  }

  function show(i) {
    if (i < 0 || i >= images.length) return;
    current = i;
    lbImg.src = images[i];
    lbPrev.classList.toggle('is-hidden', i === 0);
    lbNext.classList.toggle('is-hidden', i === images.length - 1);
    lbCounter.textContent = images.length > 1 ? (i + 1) + ' / ' + images.length : '';
  }

  function open(i) {
    if (!lb) build();
    document.body.style.overflow = 'hidden';
    lb.classList.add('is-open');
    show(i);
  }

  function hide() {
    lb.classList.remove('is-open');
    document.body.style.overflow = '';
  }

  document.addEventListener('keydown', function (e) {
    if (!lb || !lb.classList.contains('is-open')) return;
    if (e.key === 'Escape') hide();
    if (e.key === 'ArrowLeft') show(current - 1);
    if (e.key === 'ArrowRight') show(current + 1);
  });

  if (mainImg) mainImg.addEventListener('click', function () { open(current); });
  document.querySelectorAll('.product-gallery img').forEach(function (img) {
    img.addEventListener('click', function () {
      var i = parseInt(img.dataset.index, 10);
      if (mainImg) { mainImg.src = images[i]; }
      current = i;
      open(i);
    });
  });
})();
