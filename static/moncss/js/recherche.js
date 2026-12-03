/* ================================================================
   EduShare — recherche.js
   Recherche en direct dans la liste des enseignants / classes
   ================================================================ */

document.addEventListener('DOMContentLoaded', function () {

  var searchInput = document.getElementById('recherche-live');
  if (!searchInput) return;

  var rows = document.querySelectorAll('[data-searchable]');
  var countEl = document.getElementById('search-count');

  searchInput.addEventListener('input', function () {
    var query = normalize(this.value);
    var visible = 0;

    rows.forEach(function (row) {
      var text = normalize(row.dataset.searchable || row.textContent);
      var match = query === '' || text.includes(query);
      row.style.display = match ? '' : 'none';
      if (match) visible++;
    });

    if (countEl) {
      if (query === '') {
        countEl.textContent = rows.length + ' résultat(s)';
      } else {
        countEl.textContent = visible + ' résultat(s) pour « ' + searchInput.value + ' »';
      }
    }
  });

  // Normalise la chaîne : minuscules, sans accents
  function normalize(str) {
    return (str || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .trim();
  }
});
