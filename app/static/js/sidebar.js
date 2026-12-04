// Menú lateral desplegable en pantallas pequeñas.
(function () {
  var sidebar = document.getElementById('sidebar');
  var toggle = document.querySelector('[data-sidebar-open]');
  var backdrop = document.querySelector('.cam-sidebar-backdrop');
  if (!sidebar || !toggle) return;

  function abrir() {
    document.body.classList.add('cam-sidebar-open');
    toggle.setAttribute('aria-expanded', 'true');
    if (backdrop) backdrop.hidden = false;
    var primero = sidebar.querySelector('a, button');
    // Forzar el cálculo de estilos para que el menú ya sea visible al enfocar.
    void sidebar.offsetWidth;
    if (primero) primero.focus();
  }

  function cerrar() {
    if (!document.body.classList.contains('cam-sidebar-open')) return;
    document.body.classList.remove('cam-sidebar-open');
    toggle.setAttribute('aria-expanded', 'false');
    if (backdrop) backdrop.hidden = true;
    toggle.focus();
  }

  toggle.addEventListener('click', abrir);
  document.querySelectorAll('[data-sidebar-close]').forEach(function (el) {
    el.addEventListener('click', cerrar);
  });
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') cerrar();
  });
  window.matchMedia('(min-width: 992px)').addEventListener('change', function (mq) {
    if (mq.matches) cerrar();
  });
})();
