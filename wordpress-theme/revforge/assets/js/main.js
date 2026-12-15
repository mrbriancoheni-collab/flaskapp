(function() {
  'use strict';

  // Nav scroll effect
  const header = document.getElementById('site-header');
  if (header) {
    window.addEventListener('scroll', function() {
      header.classList.toggle('scrolled', window.scrollY > 10);
    }, { passive: true });
  }

  // Mobile hamburger
  const hamburger = document.getElementById('hamburger');
  const mobileNav = document.getElementById('mobile-nav');
  if (hamburger && mobileNav) {
    hamburger.addEventListener('click', function() {
      const open = mobileNav.classList.toggle('open');
      hamburger.classList.toggle('active', open);
      hamburger.setAttribute('aria-expanded', open);
      mobileNav.setAttribute('aria-hidden', !open);
      document.body.style.overflow = open ? 'hidden' : '';
    });
  }

  // Pricing toggle
  const monthlyBtn = document.getElementById('pricing-monthly');
  const annualBtn  = document.getElementById('pricing-annual');
  const saveBadges = document.querySelectorAll('.save-badge');
  const prices     = document.querySelectorAll('[data-monthly]');

  function setPricing(mode) {
    prices.forEach(function(el) {
      el.textContent = mode === 'annual' ? el.dataset.annual : el.dataset.monthly;
    });
    saveBadges.forEach(function(b) { b.classList.toggle('visible', mode === 'annual'); });
    if (monthlyBtn) monthlyBtn.classList.toggle('active', mode === 'monthly');
    if (annualBtn)  annualBtn.classList.toggle('active', mode === 'annual');
  }

  if (monthlyBtn) monthlyBtn.addEventListener('click', function() { setPricing('monthly'); });
  if (annualBtn)  annualBtn.addEventListener('click', function() { setPricing('annual'); });

  // Smooth scroll
  document.querySelectorAll('a[href^="#"]').forEach(function(a) {
    a.addEventListener('click', function(e) {
      const id = a.getAttribute('href').slice(1);
      const el = document.getElementById(id);
      if (el) {
        e.preventDefault();
        el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  // Mobile slider dot indicators
  function initSlider(gridEl) {
    var cards = Array.from(gridEl.children);
    if (cards.length < 2) return;

    var dots = document.createElement('div');
    dots.className = 'slider-dots';
    gridEl.parentNode.insertBefore(dots, gridEl.nextSibling);

    cards.forEach(function(_, i) {
      var btn = document.createElement('button');
      btn.className = 'slider-dot' + (i === 0 ? ' active' : '');
      btn.setAttribute('aria-label', 'Slide ' + (i + 1));
      btn.addEventListener('click', function() {
        var gap = parseInt(window.getComputedStyle(gridEl).columnGap || window.getComputedStyle(gridEl).gap) || 16;
        gridEl.scrollTo({ left: i * (cards[0].offsetWidth + gap), behavior: 'smooth' });
      });
      dots.appendChild(btn);
    });

    gridEl.addEventListener('scroll', function() {
      var gap = parseInt(window.getComputedStyle(gridEl).columnGap || window.getComputedStyle(gridEl).gap) || 16;
      var idx = Math.round(gridEl.scrollLeft / (cards[0].offsetWidth + gap));
      dots.querySelectorAll('.slider-dot').forEach(function(d, i) {
        d.classList.toggle('active', i === Math.min(idx, cards.length - 1));
      });
    }, { passive: true });
  }

  if (window.matchMedia('(max-width: 640px)').matches) {
    document.querySelectorAll('.agents-grid, .testimonials-grid').forEach(initSlider);
  }

})();
