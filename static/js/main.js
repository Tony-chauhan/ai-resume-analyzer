/* ═══════════════════════════════════════════════════════
   AI Resume Analyzer — Main JavaScript
   Developed by: Dharmender Chauhan | Sqrock IT Solution
═══════════════════════════════════════════════════════ */

'use strict';

/* ── Theme toggle ──────────────────────────────────────────────────────── */
(function initTheme() {
  const root   = document.documentElement;
  const btn    = document.getElementById('themeToggle');
  const icon   = document.getElementById('themeIcon');

  /* theme_v2 key — ignores any old 'dark' cached from the previous dark-themed version */
  const stored = localStorage.getItem('theme_v2') || 'light';

  function applyTheme(t) {
    root.setAttribute('data-theme', t);
    if (icon) {
      icon.className = t === 'dark' ? 'fas fa-moon' : 'fas fa-sun';
    }
    localStorage.setItem('theme_v2', t);
  }

  applyTheme(stored);

  if (btn) {
    btn.addEventListener('click', () => {
      const current = root.getAttribute('data-theme');
      applyTheme(current === 'dark' ? 'light' : 'dark');
    });
  }
})();

/* ── Auto-dismiss flash messages ───────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash-alert').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity 0.5s, transform 0.5s';
      el.style.opacity = '0';
      el.style.transform = 'translateX(20px)';
      setTimeout(() => el.remove(), 500);
    }, 4500);
  });
});

/* ── Password visibility toggle ────────────────────────────────────────── */
function togglePwd(fieldId, iconId) {
  const field = document.getElementById(fieldId);
  const icon  = document.getElementById(iconId);
  if (!field) return;
  if (field.type === 'password') {
    field.type = 'password' === 'password' ? 'text' : 'password';
    field.type = 'text';
    if (icon) icon.className = 'fas fa-eye-slash';
  } else {
    field.type = 'password';
    if (icon) icon.className = 'fas fa-eye';
  }
}

/* ── Animate count-up numbers ──────────────────────────────────────────── */
function animateCountUp(el, target, duration = 1000) {
  let start = 0;
  const step = target / (duration / 16);
  const timer = setInterval(() => {
    start += step;
    el.textContent = Math.min(Math.round(start), target);
    if (start >= target) clearInterval(timer);
  }, 16);
}

/* ── Observe and animate score numbers on scroll ──────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el     = entry.target;
        const target = parseInt(el.getAttribute('data-target') || el.textContent, 10);
        if (!isNaN(target)) animateCountUp(el, target);
        observer.unobserve(el);
      }
    });
  }, { threshold: 0.5 });

  document.querySelectorAll('.ring-num, .mini-score, .stat-value').forEach(el => {
    const val = parseInt(el.textContent, 10);
    if (!isNaN(val) && val > 0) {
      el.setAttribute('data-target', val);
      el.textContent = '0';
      observer.observe(el);
    }
  });
});

/* ── Navbar scroll effect ──────────────────────────────────────────────── */
window.addEventListener('scroll', () => {
  const nav = document.getElementById('mainNav');
  if (!nav) return;
  const dark = document.documentElement.getAttribute('data-theme') === 'dark';
  if (window.scrollY > 50) {
    nav.classList.add('scrolled');
    nav.style.background = dark ? 'rgba(28,28,30,0.97)' : 'rgba(242,242,247,0.97)';
  } else {
    nav.classList.remove('scrolled');
    nav.style.background = '';
  }
}, { passive: true });

/* ── Smooth scroll for anchor links ────────────────────────────────────── */
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});

/* ── Job description toggle on index page ──────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  const toggleBtn  = document.getElementById('toggleJD');
  const jdBox      = document.getElementById('jdBox');
  const jdChevron  = document.getElementById('jdChevron');

  if (toggleBtn && jdBox) {
    toggleBtn.addEventListener('click', () => {
      const isOpen = jdBox.style.display !== 'none';
      jdBox.style.display = isOpen ? 'none' : 'block';
      if (jdChevron) {
        jdChevron.style.transform = isOpen ? '' : 'rotate(180deg)';
        jdChevron.style.transition = 'transform 0.3s';
      }
    });
  }
});

/* ── Expose togglePwd globally (called from inline onclick) ─────────────── */
window.togglePwd = togglePwd;
