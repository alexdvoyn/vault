(function () {
  'use strict';

  var menuToggle = document.getElementById('menuToggle');
  var mobileNav = document.getElementById('mobileNav');
  var topbar = document.getElementById('topbar');
  var heroShowcase = document.querySelector('.hero-logo-showcase');
  var prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function syncTopbarState() {
    if (!topbar) return;
    if (window.scrollY > 10) {
      topbar.classList.add('is-scrolled');
    } else {
      topbar.classList.remove('is-scrolled');
    }
  }

  syncTopbarState();
  window.addEventListener('scroll', syncTopbarState, { passive: true });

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
    heroShowcase.addEventListener('pointermove', function (event) {
      var rect = heroShowcase.getBoundingClientRect();
      var x = ((event.clientX - rect.left) / rect.width - 0.5) * 2;
      var y = ((event.clientY - rect.top) / rect.height - 0.5) * 2;
      heroShowcase.style.transform = 'perspective(900px) rotateX(' + (-y * 2).toFixed(2) + 'deg) rotateY(' + (x * 2.8).toFixed(2) + 'deg)';
    });

    heroShowcase.addEventListener('pointerleave', function () {
      heroShowcase.style.transform = '';
    });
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
