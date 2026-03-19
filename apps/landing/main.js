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
    var subject = encodeURIComponent('Vault Node Demo Request');
    var body = encodeURIComponent(
      'Name: ' + data.name + '\n' +
      'Email: ' + data.email + '\n' +
      'Company: ' + data.company + '\n' +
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
        useCase: (document.getElementById('demoUseCase') || {}).value || ''
      };

      var href = buildMailtoFromForm(data);
      mailtoFallback.href = href;
      window.location.href = href;
    });
  }

  var roiUsers = document.getElementById('roiUsers');
  var roiRate = document.getElementById('roiRate');
  var roiHours = document.getElementById('roiHours');
  var roiResult = document.getElementById('roiResult');

  function updateRoi() {
    if (!roiUsers || !roiRate || !roiHours || !roiResult) return;

    var users = Number(roiUsers.value) || 0;
    var rate = Number(roiRate.value) || 0;
    var hours = Number(roiHours.value) || 0;
    var monthly = users * rate * hours * 4;

    roiResult.textContent = new Intl.NumberFormat('de-DE', {
      style: 'currency',
      currency: 'EUR',
      maximumFractionDigits: 0
    }).format(monthly);
  }

  [roiUsers, roiRate, roiHours].forEach(function (el) {
    if (el) el.addEventListener('input', updateRoi);
  });

  updateRoi();
})();
