/* ================================================================
   EduShare — dashboard.js
   Animation des compteurs de statistiques
   ================================================================ */

document.addEventListener('DOMContentLoaded', function () {

  // ── Animation des chiffres ────────────────────────────────
  document.querySelectorAll('.stat-number[data-target]').forEach(function (el) {
    var target = parseInt(el.dataset.target, 10);
    var duration = 800;
    var step = Math.ceil(target / (duration / 16));
    var current = 0;

    el.textContent = '0';

    var timer = setInterval(function () {
      current += step;
      if (current >= target) {
        current = target;
        clearInterval(timer);
      }
      el.textContent = current.toLocaleString('fr-FR');
    }, 16);
  });

  // ── Barre de progression (optionnel) ─────────────────────
  document.querySelectorAll('.progress-bar[data-width]').forEach(function (bar) {
    setTimeout(function () {
      bar.style.width = bar.dataset.width + '%';
    }, 100);
  });
});
