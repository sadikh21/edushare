/* ================================================================
   EduShare — validation.js
   Validation côté client des formulaires avant soumission
   ================================================================ */

document.addEventListener('DOMContentLoaded', function () {

  // Sélectionne tous les formulaires ayant data-validate
  document.querySelectorAll('form[data-validate]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      var valid = true;

      // Efface les anciennes erreurs JS
      form.querySelectorAll('.js-error').forEach(function (el) { el.remove(); });
      form.querySelectorAll('.form-control').forEach(function (el) {
        el.classList.remove('is-invalid');
      });

      // Valide chaque champ required
      form.querySelectorAll('[required]').forEach(function (field) {
        if (!field.value.trim()) {
          valid = false;
          field.classList.add('is-invalid');
          var label = form.querySelector('label[for="' + field.id + '"]');
          var nom = label ? label.textContent.replace('*','').trim() : field.name;
          var errDiv = document.createElement('div');
          errDiv.className = 'field-error js-error';
          errDiv.textContent = 'Le champ « ' + nom + ' » ne peut pas être vide.';
          field.parentNode.insertBefore(errDiv, field.nextSibling);
        }
      });

      // Valide volume_horaire max 120
      var vh = form.querySelector('[name="volume_horaire"]');
      if (vh && vh.value) {
        var vhVal = parseInt(vh.value, 10);
        if (vhVal < 1 || vhVal > 120) {
          valid = false;
          vh.classList.add('is-invalid');
          insertError(vh, 'Le volume horaire doit être entre 1 et 120 heures.');
        }
      }

      // Valide credits max 30
      var cr = form.querySelector('[name="credits"]');
      if (cr && cr.value) {
        var crVal = parseInt(cr.value, 10);
        if (crVal < 1 || crVal > 30) {
          valid = false;
          cr.classList.add('is-invalid');
          insertError(cr, 'Les crédits doivent être entre 1 et 30.');
        }
      }

      if (!valid) {
        e.preventDefault();
        // Scroll vers la première erreur
        var first = form.querySelector('.is-invalid');
        if (first) first.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });
  });

  function insertError(field, message) {
    // Evite les doublons
    if (field.nextSibling && field.nextSibling.classList && field.nextSibling.classList.contains('js-error')) return;
    var errDiv = document.createElement('div');
    errDiv.className = 'field-error js-error';
    errDiv.textContent = message;
    field.parentNode.insertBefore(errDiv, field.nextSibling);
  }
});
