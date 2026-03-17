/* Vault Node – Landing page JS
   Handles: nav scroll, mobile menu, tabs, ROI calculator */

(function () {
  'use strict';

  // ── Nav scroll shadow ───────────────────────────────────────────────────────
  const nav = document.getElementById('nav');
  if (nav) {
    window.addEventListener('scroll', function () {
      nav.classList.toggle('scrolled', window.scrollY > 10);
    }, { passive: true });
  }

  // ── Mobile menu toggle ──────────────────────────────────────────────────────
  const toggle = document.getElementById('mobileToggle');
  const menu   = document.getElementById('mobileMenu');

  if (toggle && menu) {
    toggle.addEventListener('click', function () {
      const isOpen = !menu.hidden;
      menu.hidden = isOpen;
      toggle.setAttribute('aria-expanded', String(!isOpen));
    });

    // Close when clicking a link
    menu.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () {
        menu.hidden = true;
        toggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  // ── Tab switcher ────────────────────────────────────────────────────────────
  document.querySelectorAll('.tabs').forEach(function (tabGroup) {
    const tabs   = tabGroup.querySelectorAll('[role="tab"]');
    const panels = tabGroup.closest('section, .container')
                            ? tabGroup.closest('section, .container').querySelectorAll('[role="tabpanel"]')
                            : [];

    tabs.forEach(function (tab, idx) {
      tab.addEventListener('click', function () {
        tabs.forEach(function (t) {
          t.classList.remove('active');
          t.setAttribute('aria-selected', 'false');
        });
        panels.forEach(function (p) {
          p.classList.remove('active');
          p.hidden = true;
        });
        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');
        if (panels[idx]) {
          panels[idx].classList.add('active');
          panels[idx].hidden = false;
        }
      });
    });
  });

  // ── ROI Calculator ──────────────────────────────────────────────────────────
  const roiUsers  = document.getElementById('roiUsers');
  const roiRate   = document.getElementById('roiRate');
  const roiHours  = document.getElementById('roiHours');
  const roiResult = document.getElementById('roiResult');

  function calcROI() {
    if (!roiUsers || !roiRate || !roiHours || !roiResult) return;
    var users  = parseFloat(roiUsers.value)  || 0;
    var rate   = parseFloat(roiRate.value)   || 0;
    var hours  = parseFloat(roiHours.value)  || 0;
    var monthly = users * rate * hours * 4; // 4 weeks
    roiResult.textContent = '€' + Math.round(monthly).toLocaleString('de-DE');
  }

  if (roiUsers) {
    [roiUsers, roiRate, roiHours].forEach(function (el) {
      el.addEventListener('input', calcROI);
    });
    calcROI();
  }

})();
