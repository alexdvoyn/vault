(function () {
  'use strict';

  var prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var topbar = document.getElementById('topbar');
  var progressLine = document.getElementById('progressLine');
  var motionCloud = document.getElementById('motionCloud');
  var heroCycle = document.getElementById('heroCycle');
  var cyclePhrases = ['for DORA', 'for AML/CDD', 'for GDPR', 'for SOC 2'];
  var MOTION_DOT_COUNT = 24;
  var HERO_PHRASE_ANIMATION_MS = 550;
  var HERO_PHRASE_SWAP_DELAY_MS = HERO_PHRASE_ANIMATION_MS / 2;

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  /* ── Topbar + progress line ──────────────────────────────────────────── */
  function updateTopbarAndProgress() {
    var scrollTop = window.scrollY || 0;
    var docHeight = Math.max(document.body.scrollHeight, document.documentElement.scrollHeight) - window.innerHeight;
    var progress = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;

    if (topbar) {
      topbar.classList.toggle('is-scrolled', scrollTop > 8);
    }

    if (progressLine) {
      progressLine.style.width = clamp(progress, 0, 100).toFixed(2) + '%';
    }
  }

  updateTopbarAndProgress();
  window.addEventListener('scroll', updateTopbarAndProgress, { passive: true });

  /* ── Mouse-follow spotlight ──────────────────────────────────────────── */
  if (!prefersReducedMotion) {
    var spotX = 50;
    var spotY = 20;
    var targetX = 50;
    var targetY = 20;

    document.addEventListener('pointermove', function (event) {
      targetX = (event.clientX / window.innerWidth) * 100;
      targetY = (event.clientY / window.innerHeight) * 100;
    });

    function animateSpot() {
      spotX += (targetX - spotX) * 0.04;
      spotY += (targetY - spotY) * 0.04;
      document.body.style.setProperty('--spot-x', spotX.toFixed(2) + '%');
      document.body.style.setProperty('--spot-y', spotY.toFixed(2) + '%');
      window.requestAnimationFrame(animateSpot);
    }
    window.requestAnimationFrame(animateSpot);
  }

  /* ── Motion cloud dots ───────────────────────────────────────────────── */
  if (motionCloud && !prefersReducedMotion) {
    var hues = [
      '250, 204, 21',
      '56, 189, 248',
      '167, 139, 250'
    ];

    for (var i = 0; i < MOTION_DOT_COUNT; i += 1) {
      var dot = document.createElement('span');
      var size = 4 + Math.random() * 22;
      var left = Math.random() * 100;
      var top = 5 + Math.random() * 85;
      var duration = 5 + Math.random() * 10;
      var delay = Math.random() * 8;
      var hue = hues[Math.floor(Math.random() * hues.length)];

      dot.className = 'motion-dot';
      dot.style.width = size.toFixed(2) + 'px';
      dot.style.height = size.toFixed(2) + 'px';
      dot.style.left = left.toFixed(2) + '%';
      dot.style.top = top.toFixed(2) + '%';
      dot.style.background = 'radial-gradient(circle, rgba(' + hue + ', 0.5), rgba(' + hue + ', 0))';
      dot.style.animationDuration = duration.toFixed(2) + 's';
      dot.style.animationDelay = delay.toFixed(2) + 's';
      motionCloud.appendChild(dot);
    }
  }

  /* ── Dashboard typing animation ──────────────────────────────────────── */
  var dashTypedText = document.getElementById('dashTypedText');
  var typingLines = [
    'Finding: ICT risk management framework documented in\nict-policy-v3.pdf (Section 4.2, pp. 12-15).\n\n',
    'Evidence: Risk register maps 23 controls to DORA Art. 6\nrequirements. Last review: 2024-11-14.\n\n',
    'Citation: "All critical ICT systems undergo quarterly\nresilience testing per Board-approved schedule."\n— ict-policy-v3.pdf, §4.2.3'
  ];

  if (dashTypedText && !prefersReducedMotion) {
    var fullText = typingLines.join('');
    var charIndex = 0;
    var typingSpeed = 24;

    function typeNext() {
      if (charIndex < fullText.length) {
        dashTypedText.textContent = fullText.slice(0, charIndex + 1);
        charIndex += 1;
        window.setTimeout(typeNext, typingSpeed);
      } else {
        window.setTimeout(function () {
          charIndex = 0;
          dashTypedText.textContent = '';
          typeNext();
        }, 3500);
      }
    }

    window.setTimeout(typeNext, 600);
  } else if (dashTypedText) {
    dashTypedText.textContent = typingLines.join('');
  }

  /* ── Hero phrase cycling ─────────────────────────────────────────────── */
  var cycleIndex = 0;
  if (heroCycle && !prefersReducedMotion) {
    window.setInterval(function () {
      cycleIndex = (cycleIndex + 1) % cyclePhrases.length;
      heroCycle.animate([
        { opacity: 1, transform: 'translateY(0)', filter: 'blur(0)' },
        { opacity: 0, transform: 'translateY(10px)', filter: 'blur(4px)' },
        { opacity: 1, transform: 'translateY(0)', filter: 'blur(0)' }
      ], {
        duration: HERO_PHRASE_ANIMATION_MS,
        easing: 'cubic-bezier(0.16, 1, 0.3, 1)'
      });
      window.setTimeout(function () {
        heroCycle.textContent = cyclePhrases[cycleIndex];
      }, HERO_PHRASE_SWAP_DELAY_MS);
    }, 2800);
  }

  /* ── Scroll-triggered reveals ────────────────────────────────────────── */
  var revealTargets = document.querySelectorAll(
    '.section h2, .section .card, .section .section-intro, .section .disclaimer, .faq-list details, .addons, .footer-inner > *'
  );

  if (revealTargets.length) {
    revealTargets.forEach(function (el) {
      el.classList.add('fx-reveal');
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
        { threshold: 0.12, rootMargin: '0px 0px -6% 0px' }
      );

      revealTargets.forEach(function (el) {
        revealObserver.observe(el);
      });
    }
  }

  /* ── Parallax ────────────────────────────────────────────────────────── */
  var parallaxEls = document.querySelectorAll('[data-parallax]');
  function updateParallax() {
    if (!parallaxEls.length || prefersReducedMotion) return;
    var mid = window.innerHeight / 2;
    parallaxEls.forEach(function (el) {
      var speed = Number(el.getAttribute('data-parallax')) || 6;
      var rect = el.getBoundingClientRect();
      var distance = rect.top + rect.height / 2 - mid;
      var shift = clamp((-distance / window.innerHeight) * speed, -18, 18);
      el.style.setProperty('--parallax-y', shift.toFixed(2) + 'px');
    });
  }
  updateParallax();
  window.addEventListener('scroll', updateParallax, { passive: true });
  window.addEventListener('resize', updateParallax);

  /* ── Animated counters ───────────────────────────────────────────────── */
  var countEls = document.querySelectorAll('[data-count]');
  if (countEls.length) {
    function runCounter(el) {
      var target = Number(el.getAttribute('data-count')) || 0;
      var startTime = performance.now();
      var duration = 1400;

      function frame(now) {
        var progress = clamp((now - startTime) / duration, 0, 1);
        var eased = 1 - Math.pow(1 - progress, 4);
        var value = target * eased;
        if (target % 1 === 0) {
          el.textContent = String(Math.round(value));
        } else {
          el.textContent = value.toFixed(2).replace(/\.00$/, '');
        }
        if (progress < 1) window.requestAnimationFrame(frame);
      }

      window.requestAnimationFrame(frame);
    }

    if (prefersReducedMotion || !('IntersectionObserver' in window)) {
      countEls.forEach(function (el) {
        el.textContent = el.getAttribute('data-count');
      });
    } else {
      var countObserver = new IntersectionObserver(function (entries, observer) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          runCounter(entry.target);
          observer.unobserve(entry.target);
        });
      }, { threshold: 0.65 });

      countEls.forEach(function (el) {
        countObserver.observe(el);
      });
    }
  }

  /* ── Modal ───────────────────────────────────────────────────────────── */
  var demoModal = document.getElementById('demoModal');
  var closeDemoModal = document.getElementById('closeDemoModal');
  var openDemoButtons = document.querySelectorAll('[data-open-demo]');
  var demoForm = document.getElementById('demoForm');
  var mailtoFallback = document.getElementById('mailtoFallback');
  var lastActiveElement = null;

  function openModal() {
    if (!demoModal) return;
    lastActiveElement = document.activeElement;
    demoModal.hidden = false;
    document.body.style.overflow = 'hidden';
    var firstInput = demoModal.querySelector('input, select, textarea, button');
    if (firstInput) firstInput.focus();
  }

  function closeModal() {
    if (!demoModal) return;
    demoModal.hidden = true;
    document.body.style.overflow = '';
    if (lastActiveElement && typeof lastActiveElement.focus === 'function') {
      lastActiveElement.focus();
    }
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

  /* ── ROI calculator ──────────────────────────────────────────────────── */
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
