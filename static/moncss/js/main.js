/* ================================================================
   EduShare — main.js
   Comportements globaux : alertes, navbar active, utils
   ================================================================ */

document.addEventListener('DOMContentLoaded', function () {

  // ── 1. Fermeture automatique des alertes après 5 s ────────
  document.querySelectorAll('.alert').forEach(function (alert) {
    // Ajoute un bouton × de fermeture
    var closeBtn = document.createElement('button');
    closeBtn.innerHTML = '&times;';
    closeBtn.style.cssText = [
      'margin-left:auto', 'background:none', 'border:none',
      'font-size:18px', 'cursor:pointer', 'color:inherit',
      'opacity:.6', 'line-height:1', 'padding:0 4px'
    ].join(';');
    closeBtn.addEventListener('click', function () { fadeOut(alert); });
    alert.style.display = 'flex';
    alert.appendChild(closeBtn);

    // Disparaît automatiquement
    setTimeout(function () { fadeOut(alert); }, 5000);
  });

  function fadeOut(el) {
    el.style.transition = 'opacity .4s';
    el.style.opacity = '0';
    setTimeout(function () { el.style.display = 'none'; }, 400);
  }

  // ── 2. Lien actif dans la navbar ─────────────────────────
  var currentPath = window.location.pathname;
  document.querySelectorAll('.navbar-links a').forEach(function (link) {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  // ── 3. Confirmation avant suppression ────────────────────
  // Usage : ajouter data-confirm="Êtes-vous sûr ?" sur un lien ou bouton
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(el.dataset.confirm)) {
        e.preventDefault();
      }
    });
  });

  // ── 4. Tooltip simple (title natif amélioré) ─────────────
  // Rien à faire : les title="" HTML sont gérés nativement.

  // ── 5. Bouton "retour en haut" ────────────────────────────
  var scrollBtn = document.getElementById('scroll-top');
  if (scrollBtn) {
    window.addEventListener('scroll', function () {
      scrollBtn.style.display = window.scrollY > 300 ? 'flex' : 'none';
    });
    scrollBtn.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }
});
