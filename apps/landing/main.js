(function () {
  'use strict';

  var menuToggle = document.getElementById('menuToggle');
  var mobileNav = document.getElementById('mobileNav');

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

  function buildMailtoFromForm(data) {
    var subject = encodeURIComponent('Vault Node Evidence Pack Request');
    var body = encodeURIComponent(
      'Name: ' + data.name + '\n' +
      'Email: ' + data.email + '\n' +
      'Company: ' + data.company + '\n' +
      'Company type: ' + data.companyType + '\n' +
      'Use case: ' + data.useCase + '\n'
    );
    return 'mailto:hello@vaultnode.io?subject=' + subject + '&body=' + body;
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
    // Estimation model for planning conversations only:
    // - 18% baseline efficiency gain from cited evidence generation and reusable templates
    // - +0.4% gain per tracked control/regulation as workflow reuse increases
    // - capped at 45% to keep estimates conservative for regulated-team rollouts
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
