// Almacenar datos por sensor
let tempDatasets = {}; // { sensor_1: {  [ {x: timestamp, y: 24.5} ], color: '...' }, ... }
let humDatasets = {};
const MAX_POINTS = 30;

// Crear gráficos
const tempCtx = document.getElementById('tempChart').getContext('2d');
const humCtx = document.getElementById('humChart').getContext('2d');

const tempChart = new Chart(tempCtx, {
  type: 'line',
  data: { datasets: [] },
  options: {
    responsive: true,
    animation: false,
    plugins: {
      title: { display: true, text: '🌡️ Temperatura por Sensor (°C)' }
    },
    scales: {
      x: { display: true, title: { display: true, text: 'Tiempo' } },
      y: { beginAtZero: false, min: 15, max: 35, title: { display: true, text: '°C' } }
    }
  }
});

const humChart = new Chart(humCtx, {
  type: 'line',
  data: { datasets: [] },
  options: {
    responsive: true,
    animation: false,
    plugins: {
      title: { display: true, text: '💧 Humedad por Sensor (%)' }
    },
    scales: {
      x: { display: true, title: { display: true, text: 'Tiempo' } },
      y: { beginAtZero: false, min: 30, max: 70, title: { display: true, text: '%' } }
    }
  }
});

// Generar colores consistentes por sensor
const sensorColors = {};
function getColor(sensorId) {
  if (!sensorColors[sensorId]) {
    const colors = [
      '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40'
    ];
    const index = Object.keys(sensorColors).length;
    sensorColors[sensorId] = colors[index % colors.length];
  }
  return sensorColors[sensorId];
}

// Agregar punto a un dataset
function addPoint(chart, datasets, sensorId, value) {
  const now = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  
  if (!datasets[sensorId]) {
    datasets[sensorId] = {
      data: [],
      color: getColor(sensorId),
      dataset: {
        label: sensorId,
        data: [],
        borderColor: getColor(sensorId),
        backgroundColor: getColor(sensorId) + '20',
        fill: false,
        tension: 0.2
      }
    };
    chart.data.datasets.push(datasets[sensorId].dataset);
  }

  // Agregar nuevo punto
  datasets[sensorId].data.push({ x: now, y: parseFloat(value) });
  if (datasets[sensorId].data.length > MAX_POINTS) {
    datasets[sensorId].data.shift();
  }

  // Actualizar dataset
  datasets[sensorId].dataset.data = [...datasets[sensorId].data];
}

// Limpiar todos los datasets
function clearCharts() {
  tempDatasets = {};
  humDatasets = {};
  tempChart.data.datasets = [];
  humChart.data.datasets = [];
  tempChart.update('none');
  humChart.update('none');
}

// Obtener y mostrar datos
async function fetchAndDisplay() {
  try {
    // Consultar Prometheus
    const [tempRes, humRes] = await Promise.all([
      fetch('http://localhost:9090/api/v1/query?query=sensor_temperature'),
      fetch('http://localhost:9090/api/v1/query?query=sensor_humidity')
    ]);

    const sensors = {};

    // Procesar temperatura
    const t = await tempRes.json();
    if (t.status === 'success') {
      t.data.result.forEach(m => {
        const id = m.metric.sensor_id;
        if (!sensors[id]) sensors[id] = {};
        sensors[id].temperature = m.value[1];
      });
    }

    // Procesar humedad
    const h = await humRes.json();
    if (h.status === 'success') {
      h.data.result.forEach(m => {
        const id = m.metric.sensor_id;
        if (!sensors[id]) sensors[id] = {};
        sensors[id].humidity = m.value[1];
      });
    }

    // Si no hay sensores, reiniciar
    if (Object.keys(sensors).length === 0) {
      clearCharts();
      return;
    }

    // Agregar puntos
    for (const [id, data] of Object.entries(sensors)) {
      if (data.temperature !== undefined) {
        addPoint(tempChart, tempDatasets, id, data.temperature);
      }
      if (data.humidity !== undefined) {
        addPoint(humChart, humDatasets, id, data.humidity);
      }
    }

    tempChart.update('none');
    humChart.update('none');

  } catch (err) {
    console.error('❌ Error al cargar datos:', err);
  }
}

// Iniciar
fetchAndDisplay();
setInterval(fetchAndDisplay, 5000);