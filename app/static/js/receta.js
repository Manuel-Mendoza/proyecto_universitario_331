(function () {
  var contenedor = document.getElementById('receta-lineas');
  var boton = document.getElementById('receta-agregar');
  var pesoCampo = document.getElementById('peso_actual');
  if (!contenedor || !boton) return;

  var urlDosis = contenedor.dataset.dosisUrl;
  var temporizador = null;

  function lineas() {
    return contenedor.querySelectorAll('.receta-linea');
  }

  function actualizarQuitar() {
    var todas = lineas();
    todas.forEach(function (linea) {
      linea.querySelector('.receta-quitar').disabled = todas.length === 1;
    });
  }

  function escribirSiAutomatico(campo, valor) {
    if (campo.value === '' || campo.dataset.auto === 'true') {
      campo.value = valor;
      campo.dataset.auto = 'true';
    }
  }

  function sugerirLinea(linea) {
    var medicamento = linea.querySelector('select[name="medicamento"]').value;
    var ayuda = linea.querySelector('.receta-dosis-ayuda');
    var dosis = linea.querySelector('input[name="dosis_calculada_re"]');
    var frecuencia = linea.querySelector('input[name="frecuencias_horas_re"]');
    var peso = pesoCampo ? pesoCampo.value.trim() : '';

    if (!medicamento) {
      ayuda.textContent = '';
      return;
    }
    if (!peso) {
      ayuda.textContent = 'Ingresa el peso actual en la pestaña Datos para sugerir la dosis.';
      return;
    }

    var parametros = new URLSearchParams({ medicamento: medicamento, peso: peso });
    fetch(urlDosis + '?' + parametros.toString())
      .then(function (respuesta) {
        return respuesta.json().then(function (datos) {
          return { ok: respuesta.ok, datos: datos };
        });
      })
      .then(function (resultado) {
        var datos = resultado.datos;
        if (!resultado.ok) {
          ayuda.textContent = datos.error;
          return;
        }
        if (datos.dosis) {
          var eraAutomatica = dosis.value === '' || dosis.dataset.auto === 'true';
          escribirSiAutomatico(dosis, datos.dosis);
          ayuda.textContent = eraAutomatica
            ? 'Sugerido: ' + datos.dosis + ' (' + datos.detalle + '). Puedes modificarla.'
            : 'Sugerencia: ' + datos.dosis + ' (' + datos.detalle + '). Se mantiene la dosis escrita.';
        } else {
          ayuda.textContent = datos.mensaje;
        }
        escribirSiAutomatico(frecuencia, datos.frecuencia);
      })
      .catch(function () {
        ayuda.textContent = 'No se pudo calcular la dosis.';
      });
  }

  function sugerirTodas() {
    lineas().forEach(sugerirLinea);
  }

  boton.addEventListener('click', function () {
    var nueva = lineas()[0].cloneNode(true);
    nueva.querySelectorAll('input').forEach(function (campo) {
      campo.value = '';
      campo.dataset.auto = '';
    });
    nueva.querySelectorAll('select').forEach(function (campo) {
      campo.selectedIndex = 0;
    });
    nueva.querySelectorAll('.receta-dosis-ayuda').forEach(function (ayuda) {
      ayuda.textContent = '';
    });
    contenedor.appendChild(nueva);
    actualizarQuitar();
    nueva.querySelector('select').focus();
  });

  contenedor.addEventListener('click', function (evento) {
    var quitar = evento.target.closest('.receta-quitar');
    if (!quitar || quitar.disabled) return;
    quitar.closest('.receta-linea').remove();
    actualizarQuitar();
  });

  contenedor.addEventListener('change', function (evento) {
    if (evento.target.name === 'medicamento') {
      sugerirLinea(evento.target.closest('.receta-linea'));
    }
  });

  contenedor.addEventListener('input', function (evento) {
    if (evento.target.classList.contains('receta-auto')) {
      evento.target.dataset.auto = 'false';
    }
  });

  if (pesoCampo) {
    pesoCampo.addEventListener('input', function () {
      clearTimeout(temporizador);
      temporizador = setTimeout(sugerirTodas, 300);
    });
  }

  actualizarQuitar();
})();
