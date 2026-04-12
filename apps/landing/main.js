(function () {
  'use strict';

  var menuToggle = document.getElementById('menuToggle');
  var mobileNav = document.getElementById('mobileNav');
  var topbar = document.getElementById('topbar');
  var heroShowcase = document.querySelector('.hero-logo-showcase');
  var prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var TILT_PERSPECTIVE = 900;
  var TILT_X_MULTIPLIER = 2;
  var TILT_Y_MULTIPLIER = 2.8;
  var REVEAL_BATCH_SIZE = 8;
  var REVEAL_THRESHOLD = 0.16;
  var REVEAL_ROOT_MARGIN = '0px 0px -6% 0px';

  function updateTopbarOnScroll() {
    if (!topbar) return;
    if (window.scrollY > 10) {
      topbar.classList.add('is-scrolled');
    } else {
      topbar.classList.remove('is-scrolled');
    }
  }

  updateTopbarOnScroll();
  window.addEventListener('scroll', updateTopbarOnScroll, { passive: true });

  if (menuToggle && mobileNav) {
    menuToggle.addEventListener('click', function () {
      var isExpanded = menuToggle.getAttribute('aria-expanded') === 'true';
      menuToggle.setAttribute('aria-expanded', String(!isExpanded));
      mobileNav.hidden = isExpanded;
    });

    mobileNav.querySelectorAll('a, button').forEach(function (el) {
      el.addEventListener('click', function () {
        mobileNav.hidden = true;
        menuToggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  var demoModal = document.getElementById('demoModal');
  var closeDemoModal = document.getElementById('closeDemoModal');
  var openDemoButtons = document.querySelectorAll('[data-open-demo]');
  var demoForm = document.getElementById('demoForm');
  var mailtoFallback = document.getElementById('mailtoFallback');

  function openModal() {
    if (!demoModal) return;
    demoModal.hidden = false;
    var firstInput = demoModal.querySelector('input, select, textarea, button');
    if (firstInput) firstInput.focus();
  }

  function closeModal() {
    if (!demoModal) return;
    demoModal.hidden = true;
  }

  openDemoButtons.forEach(function (button) {
    button.addEventListener('click', openModal);
  });

  if (closeDemoModal) {
    closeDemoModal.addEventListener('click', closeModal);
  }

  if (demoModal) {
    demoModal.addEventListener('click', function (event) {
      if (event.target === demoModal) closeModal();
    });
  }

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
      closeModal();
    }
  });

  if (heroShowcase && !prefersReducedMotion) {
    var showcaseRect = null;
    var rafId = null;
    var tiltX = 0;
    var tiltY = 0;

    function cacheShowcaseRect() {
      showcaseRect = heroShowcase.getBoundingClientRect();
    }

    cacheShowcaseRect();
    window.addEventListener('resize', cacheShowcaseRect);
    heroShowcase.addEventListener('pointerenter', cacheShowcaseRect);

    function renderTilt() {
      heroShowcase.style.transform = 'perspective(' + TILT_PERSPECTIVE + 'px) rotateX(' + tiltX.toFixed(2) + 'deg) rotateY(' + tiltY.toFixed(2) + 'deg)';
      rafId = null;
    }

    heroShowcase.addEventListener('pointermove', function (event) {
      if (!showcaseRect) cacheShowcaseRect();
      var x = ((event.clientX - showcaseRect.left) / showcaseRect.width - 0.5) * 2;
      var y = ((event.clientY - showcaseRect.top) / showcaseRect.height - 0.5) * 2;
      tiltX = -y * TILT_X_MULTIPLIER;
      tiltY = x * TILT_Y_MULTIPLIER;
      if (rafId === null) {
        rafId = window.requestAnimationFrame(renderTilt);
      }
    });

    heroShowcase.addEventListener('pointerleave', function () {
      if (rafId !== null) {
        window.cancelAnimationFrame(rafId);
        rafId = null;
      }
      heroShowcase.style.transform = '';
    });
  }

  var revealTargets = document.querySelectorAll(
    '.section h2, .section .card, .section .section-intro, .section .disclaimer, .faq-list details, .addons, .footer-inner > *'
  );

  if (revealTargets.length) {
    revealTargets.forEach(function (el, index) {
      el.classList.add('fx-reveal');
      el.classList.add('fx-reveal-delay-' + String(index % REVEAL_BATCH_SIZE));
    });

    if (prefersReducedMotion || !('IntersectionObserver' in window)) {
      revealTargets.forEach(function (el) {
        el.classList.add('is-visible');
      });
    } else {
      var revealObserver = new IntersectionObserver(
        function (entries, observer) {
          entries.forEach(function (entry) {
            if (!entry.isIntersecting) return;
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          });
        },
        { threshold: REVEAL_THRESHOLD, rootMargin: REVEAL_ROOT_MARGIN }
      );

      revealTargets.forEach(function (el) {
        revealObserver.observe(el);
      });
    }
  }

  function buildMailtoFromForm(data) {
    var subject = encodeURIComponent('LemonVault Evidence Pack Request');
    var body = encodeURIComponent(
      'Name: ' + data.name + '\n' +
      'Email: ' + data.email + '\n' +
      'Company: ' + data.company + '\n' +
      'Company type: ' + data.companyType + '\n' +
      'Use case: ' + data.useCase + '\n'
    );
    return 'mailto:hello@lemonvault.io?subject=' + subject + '&body=' + body;
  }

  if (demoForm && mailtoFallback) {
    demoForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var data = {
        name: (document.getElementById('demoName') || {}).value || '',
        email: (document.getElementById('demoEmail') || {}).value || '',
        company: (document.getElementById('demoCompany') || {}).value || '',
        companyType: (document.getElementById('demoCompanyType') || {}).value || '',
        useCase: (document.getElementById('demoUseCase') || {}).value || ''
      };

      var href = buildMailtoFromForm(data);
      mailtoFallback.href = href;
      window.location.href = href;
    });
  }

  var reviewHours = document.getElementById('reviewHours');
  var trackedControls = document.getElementById('trackedControls');
  var hourlyCost = document.getElementById('hourlyCost');
  var timeSavedResult = document.getElementById('timeSavedResult');
  var monthlySavingsResult = document.getElementById('monthlySavingsResult');

  function updateRoi() {
    if (!reviewHours || !trackedControls || !hourlyCost || !timeSavedResult || !monthlySavingsResult) return;

    var cycleHours = Number(reviewHours.value) || 0;
    var controls = Number(trackedControls.value) || 0;
    var rate = Number(hourlyCost.value) || 0;
    // Preliminary planning heuristic (not a contractual performance claim):
    // - 18% baseline gain for evidence-pack drafting/citation assembly
    // - +0.4% per tracked control as evidence reuse scales
    // - capped at 45% to avoid overstating expected savings
    var efficiencyGain = Math.min(0.45, 0.18 + controls * 0.004);
    var hoursSaved = cycleHours * efficiencyGain;
    var monthlySavings = hoursSaved * rate;

    timeSavedResult.textContent = new Intl.NumberFormat('de-DE', {
      maximumFractionDigits: 1
    }).format(hoursSaved) + ' hours';

    monthlySavingsResult.textContent = new Intl.NumberFormat('de-DE', {
      style: 'currency',
      currency: 'EUR',
      maximumFractionDigits: 0
    }).format(monthlySavings);
  }

  [reviewHours, trackedControls, hourlyCost].forEach(function (el) {
    if (el) el.addEventListener('input', updateRoi);
  });

  updateRoi();
})();
