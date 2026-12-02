(function () {
  var datos = {
    mes: [
      { enfermedad: 'Otitis externa', consultas: 8 },
      { enfermedad: 'Dermatitis alérgica', consultas: 6 },
      { enfermedad: 'Gastroenteritis', consultas: 5 },
      { enfermedad: 'Parvovirosis', consultas: 4 },
      { enfermedad: 'Sarna', consultas: 2 }
    ],
    semestre: [
      { enfermedad: 'Parvovirosis', consultas: 31 },
      { enfermedad: 'Dermatitis alérgica', consultas: 27 },
      { enfermedad: 'Otitis externa', consultas: 24 },
      { enfermedad: 'Gastroenteritis', consultas: 19 },
      { enfermedad: 'Sarna', consultas: 11 }
    ],
    anio: [
      { enfermedad: 'Dermatitis alérgica', consultas: 58 },
      { enfermedad: 'Parvovirosis', consultas: 52 },
      { enfermedad: 'Otitis externa', consultas: 47 },
      { enfermedad: 'Gastroenteritis', consultas: 38 },
      { enfermedad: 'Sarna', consultas: 22 }
    ]
  };

  var canvas = document.getElementById('top-diseases-chart');
  var selector = document.getElementById('diseases-period');
  var cuerpo = document.getElementById('top-diseases-body');
  var vacio = document.getElementById('top-diseases-empty');

  if (!canvas || !selector || !cuerpo || !vacio || !window.Chart) {
    return;
  }

  var colorPrimario = getComputedStyle(document.documentElement).getPropertyValue('--primary').trim();

  var grafico = new Chart(canvas, {
    type: 'bar',
    data: {
      labels: [],
      datasets: [{
        label: 'Consultas',
        data: [],
        backgroundColor: colorPrimario,
        borderRadius: 6
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { x: { beginAtZero: true, ticks: { precision: 0 } } }
    }
  });

  function actualizar() {
    var filas = datos[selector.value] || [];

    grafico.data.labels = filas.map(function (fila) { return fila.enfermedad; });
    grafico.data.datasets[0].data = filas.map(function (fila) { return fila.consultas; });
    grafico.update();

    cuerpo.replaceChildren(...filas.map(function (fila) {
      var tr = document.createElement('tr');
      var celdaNombre = document.createElement('td');
      var celdaConsultas = document.createElement('td');
      celdaNombre.textContent = fila.enfermedad;
      celdaConsultas.textContent = fila.consultas;
      tr.appendChild(celdaNombre);
      tr.appendChild(celdaConsultas);
      return tr;
    }));

    vacio.hidden = filas.length > 0;
    canvas.hidden = filas.length === 0;
  }

  selector.addEventListener('change', actualizar);
  actualizar();
})();
