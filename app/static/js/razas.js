// Muestra solo las razas de la especie elegida.
(function () {
  var especie = document.getElementById('id_especie');
  var raza = document.getElementById('id_raza');
  if (!especie || !raza) return;

  function filtrar() {
    var seleccion = especie.value;
    raza.disabled = !seleccion;
    Array.prototype.forEach.call(raza.options, function (opcion) {
      if (!opcion.value) return;
      var visible = opcion.dataset.especie === seleccion;
      opcion.hidden = !visible;
      opcion.disabled = !visible;
    });
    var actual = raza.options[raza.selectedIndex];
    if (actual && actual.value && actual.disabled) raza.value = '';
  }

  especie.addEventListener('change', filtrar);
  filtrar();
})();
