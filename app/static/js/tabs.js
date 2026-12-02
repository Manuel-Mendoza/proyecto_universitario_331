(function () {
  var PREFIJO_HASH = 'pestana-';

  function configurarPestanas(raiz) {
    var pestanas = Array.prototype.slice.call(raiz.querySelectorAll('[role="tab"]'));
    if (!pestanas.length) return;

    var paneles = pestanas.map(function (pestana) {
      return document.getElementById(pestana.getAttribute('aria-controls'));
    });

    function activar(indice, opciones) {
      var foco = opciones && opciones.foco;
      var actualizarHash = !opciones || opciones.actualizarHash !== false;

      pestanas.forEach(function (pestana, i) {
        var activa = i === indice;
        pestana.classList.toggle('active', activa);
        pestana.setAttribute('aria-selected', String(activa));
        pestana.tabIndex = activa ? 0 : -1;
        paneles[i].hidden = !activa;
      });

      if (foco) pestanas[indice].focus();
      if (actualizarHash) {
        history.replaceState(null, '', '#' + PREFIJO_HASH + pestanas[indice].dataset.tab);
      }
    }

    var hashActual = location.hash.slice(1);
    var inicial = pestanas.findIndex(function (pestana) {
      return PREFIJO_HASH + pestana.dataset.tab === hashActual;
    });
    activar(inicial < 0 ? 0 : inicial, { actualizarHash: false });

    var movimientos = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };

    pestanas.forEach(function (pestana, i) {
      pestana.addEventListener('click', function () {
        activar(i);
      });

      pestana.addEventListener('keydown', function (evento) {
        var siguiente = null;
        if (evento.key in movimientos) {
          siguiente = (i + movimientos[evento.key] + pestanas.length) % pestanas.length;
        } else if (evento.key === 'Home') {
          siguiente = 0;
        } else if (evento.key === 'End') {
          siguiente = pestanas.length - 1;
        }
        if (siguiente === null) return;

        evento.preventDefault();
        activar(siguiente, { foco: true });
      });
    });
  }

  document.querySelectorAll('[data-tabs]').forEach(configurarPestanas);
})();
