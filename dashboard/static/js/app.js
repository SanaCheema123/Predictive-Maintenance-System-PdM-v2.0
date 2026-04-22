/* ============================================
   PdM Dashboard — app.js
   Handles: nav, charts, API polling, heatmap
============================================ */

const API = window.location.origin;

// Chart.js defaults
Chart.defaults.color = '#8b93a8';
Chart.defaults.borderColor = '#ffffff0f';
Chart.defaults.font.family = "'JetBrains Mono', monospace";
Chart.defaults.font.size = 11;

/* ---- Navigation ---- */
document.querySelectorAll('.nav-item').forEach(item => {
  item.addEventListener('click', () => {
    document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    item.classList.add('active');
    const page = item.dataset.page;
    document.getElementById('page-' + page).classList.add('active');
    if (page === 'machines') initMachineCharts();
    if (page === 'reports') initReportChart();
  });
});

/* ---- Clock ---- */
function updateClock() {
  document.getElementById('sysTime').textContent = new Date().toTimeString().slice(0, 8);
}
setInterval(updateClock, 1000);
updateClock();

/* ---- Simulated live data generators ---- */
function randBetween(min, max, decimals = 2) {
  return parseFloat((Math.random() * (max - min) + min).toFixed(decimals));
}

function makeTimeSeries(n, base, noise, spikes = []) {
  return Array.from({ length: n }, (_, i) => {
    let val = base + (Math.random() - 0.5) * noise;
    if (spikes.includes(i)) val += noise * 3;
    return parseFloat(val.toFixed(3));
  });
}

function makeTimeLabels(n, intervalMin = 1) {
  const now = Date.now();
  return Array.from({ length: n }, (_, i) => {
    const t = new Date(now - (n - i) * intervalMin * 60000);
    return t.toTimeString().slice(0, 5);
  });
}

/* ---- Shared chart options ---- */
function lineOpts(color, fill = false) {
  return {
    borderColor: color,
    backgroundColor: fill ? color + '18' : 'transparent',
    borderWidth: 2,
    pointRadius: 0,
    pointHoverRadius: 4,
    tension: 0.35,
    fill,
  };
}

/* ===== OVERVIEW CHARTS ===== */
let anomalyChart, faultChart;

function initOverviewCharts() {
  const labels = makeTimeLabels(48, 0.5);
  const scores = makeTimeSeries(48, 0.08, 0.06, [20, 21, 35]);
  const threshold = new Array(48).fill(0.25);

  // Anomaly chart
  const ctx1 = document.getElementById('anomalyChart').getContext('2d');
  anomalyChart = new Chart(ctx1, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Anomaly Score',
          data: scores,
          ...lineOpts('#00e5ff', true),
          segment: {
            borderColor: ctx => {
              const v = ctx.p1.parsed.y;
              return v > 0.25 ? '#ff1744' : '#00e5ff';
            }
          }
        },
        {
          label: 'Threshold',
          data: threshold,
          borderColor: '#ff174455',
          borderDash: [4, 4],
          borderWidth: 1,
          pointRadius: 0,
          fill: false
        }
      ]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: '#ffffff06' }, ticks: { maxTicksLimit: 8 } },
        y: { grid: { color: '#ffffff06' }, min: 0, max: 0.6, ticks: { callback: v => v.toFixed(2) } }
      }
    }
  });

  // Fault donut
  const ctx2 = document.getElementById('faultChart').getContext('2d');
  faultChart = new Chart(ctx2, {
    type: 'doughnut',
    data: {
      labels: ['Normal', 'Bearing', 'Gearbox', 'Rotor', 'Imbalance'],
      datasets: [{
        data: [78, 9, 6, 4, 3],
        backgroundColor: ['#00e676', '#ffca28', '#ff9100', '#ff1744', '#00e5ff'],
        borderColor: '#0f1218',
        borderWidth: 3,
        hoverOffset: 6
      }]
    },
    options: {
      responsive: true,
      cutout: '65%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: { boxWidth: 10, padding: 12, font: { size: 11 } }
        }
      }
    }
  });
}

/* ===== HEATMAP ===== */
const MACHINES = Array.from({ length: 24 }, (_, i) => `M-${String(i + 1).padStart(3, '0')}`);

function healthColor(score) {
  if (score >= 0.85) return { bg: '#00e67618', text: '#00e676', border: '#00e67633' };
  if (score >= 0.6)  return { bg: '#ffca2818', text: '#ffca28', border: '#ffca2833' };
  if (score >= 0.4)  return { bg: '#ff910018', text: '#ff9100', border: '#ff910033' };
  return { bg: '#ff174418', text: '#ff1744', border: '#ff174433' };
}

function buildHeatmap() {
  const grid = document.getElementById('heatmapGrid');
  grid.innerHTML = '';
  MACHINES.forEach(id => {
    const score = randBetween(0.3, 1.0, 2);
    const c = healthColor(score);
    const cell = document.createElement('div');
    cell.className = 'heat-cell';
    cell.style.background = c.bg;
    cell.style.color = c.text;
    cell.style.borderColor = c.border;
    cell.innerHTML = `<span class="cell-id">${id}</span><span class="cell-score">${(score * 100).toFixed(0)}%</span>`;
    cell.addEventListener('click', () => openMachineDetail(id));
    grid.appendChild(cell);
  });
}

function openMachineDetail(id) {
  document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelector('[data-page="machines"]').classList.add('active');
  document.getElementById('page-machines').classList.add('active');
  document.getElementById('machineSelect').value = id;
  document.getElementById('machineIdLabel').textContent = id;
  initMachineCharts();
}

/* ===== MACHINE DETAIL CHARTS ===== */
let vibChart, prChart, tmpChart, rulChart;

function initMachineCharts() {
  const labels = makeTimeLabels(60, 0.25);
  const vibData = makeTimeSeries(60, 1.4, 0.5);
  const tempData = makeTimeSeries(60, 72, 6);

  // Destroy previous
  [vibChart, prChart, tmpChart, rulChart].forEach(c => c && c.destroy());

  // Vibration
  const c1 = document.getElementById('vibrationChart').getContext('2d');
  vibChart = new Chart(c1, {
    type: 'line',
    data: {
      labels,
      datasets: [{ label: 'Vibration RMS (mm/s)', data: vibData, ...lineOpts('#00e5ff', true) }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: '#ffffff06' }, ticks: { maxTicksLimit: 8 } },
        y: { grid: { color: '#ffffff06' } }
      }
    }
  });

  // Fault probabilities bar
  const c2 = document.getElementById('probChart').getContext('2d');
  prChart = new Chart(c2, {
    type: 'bar',
    data: {
      labels: ['Normal', 'Bearing', 'Gearbox', 'Rotor', 'Stator', 'Imbalance'],
      datasets: [{
        data: [94, 3, 2, 1, 0, 0],
        backgroundColor: ['#00e676', '#ffca28', '#ff9100', '#ff1744', '#e040fb', '#00e5ff'],
        borderRadius: 5,
        borderSkipped: false
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: '#ffffff06' }, max: 100, ticks: { callback: v => v + '%' } },
        y: { grid: { color: '#ffffff06' } }
      }
    }
  });

  // Temperature
  const c3 = document.getElementById('tempChart').getContext('2d');
  tmpChart = new Chart(c3, {
    type: 'line',
    data: {
      labels,
      datasets: [{ label: '°C', data: tempData, ...lineOpts('#ff9100', true) }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: '#ffffff06' }, ticks: { maxTicksLimit: 6 } },
        y: { grid: { color: '#ffffff06' } }
      }
    }
  });

  // RUL forecast
  const rulLabels = Array.from({ length: 30 }, (_, i) => `+${i + 1}d`);
  const rulBase = Array.from({ length: 30 }, (_, i) => parseFloat((42 - i * 1.1 + Math.random() * 2).toFixed(1)));
  const rulLow  = rulBase.map(v => parseFloat((v - 5).toFixed(1)));
  const rulHigh = rulBase.map(v => parseFloat((v + 5).toFixed(1)));

  const c4 = document.getElementById('rulChart').getContext('2d');
  rulChart = new Chart(c4, {
    type: 'line',
    data: {
      labels: rulLabels,
      datasets: [
        { label: 'Upper CI', data: rulHigh, borderColor: '#00e5ff22', fill: false, pointRadius: 0, borderWidth: 1 },
        { label: 'RUL (days)', data: rulBase, ...lineOpts('#00e5ff', false), fill: { target: '-1', above: '#00e5ff11' } },
        { label: 'Lower CI', data: rulLow, borderColor: '#00e5ff22', fill: '-1', backgroundColor: '#00e5ff11', pointRadius: 0, borderWidth: 1 }
      ]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: '#ffffff06' }, ticks: { maxTicksLimit: 8 } },
        y: { grid: { color: '#ffffff06' }, title: { display: true, text: 'Days Remaining' } }
      }
    }
  });
}

/* ===== ALERTS ===== */
const MOCK_ALERTS = [
  { id: 'a1', level: 'critical', machine: 'M-007', message: 'Bearing fault probability exceeded 85% — immediate inspection required', time: '2 min ago', ack: false },
  { id: 'a2', level: 'warning',  machine: 'M-012', message: 'RUL dropped below 14 days — schedule maintenance window', time: '18 min ago', ack: false },
  { id: 'a3', level: 'warning',  machine: 'M-019', message: 'Anomaly score above threshold for 15+ consecutive windows', time: '1 hr ago', ack: false },
  { id: 'a4', level: 'info',     machine: 'M-003', message: 'Model drift detected — auto-retraining scheduled for 02:00 UTC', time: '3 hr ago', ack: true },
  { id: 'a5', level: 'info',     machine: 'M-021', message: 'Temperature reading normalised — alert cleared', time: '5 hr ago', ack: true },
];

function renderAlerts() {
  const list = document.getElementById('alertsList');
  list.innerHTML = MOCK_ALERTS.map(a => `
    <div class="alert-item ${a.level}" id="alert-${a.id}" style="opacity:${a.ack ? '0.45' : '1'}">
      <span class="alert-level">${a.level}</span>
      <span class="alert-machine">${a.machine}</span>
      <span class="alert-message">${a.message}</span>
      <span class="alert-time">${a.time}</span>
      ${!a.ack ? `<button class="alert-ack-btn" onclick="ackAlert('${a.id}')">Ack</button>` : '<span style="font-size:11px;color:#525b70;font-family:monospace">ACKED</span>'}
    </div>
  `).join('');
}

function ackAlert(id) {
  const a = MOCK_ALERTS.find(x => x.id === id);
  if (a) {
    a.ack = true;
    renderAlerts();
    const active = MOCK_ALERTS.filter(x => !x.ack).length;
    document.getElementById('alertBadge').textContent = active;
    document.getElementById('kpiAlerts').textContent = active;
  }
}

document.getElementById('ackAllBtn').addEventListener('click', () => {
  MOCK_ALERTS.forEach(a => a.ack = true);
  renderAlerts();
  document.getElementById('alertBadge').textContent = 0;
  document.getElementById('kpiAlerts').textContent = 0;
});

/* ===== REPORTS CHART ===== */
let accChart;
function initReportChart() {
  if (accChart) accChart.destroy();
  const labels = makeTimeLabels(30, 24 * 1440 / 30);
  const ctx = document.getElementById('accuracyChart').getContext('2d');
  accChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        { label: 'Fault Classification', data: makeTimeSeries(30, 0.93, 0.03), ...lineOpts('#00e676') },
        { label: 'Anomaly Detection', data: makeTimeSeries(30, 0.88, 0.04), ...lineOpts('#00e5ff') },
        { label: 'RUL MAE (inverted)', data: makeTimeSeries(30, 0.80, 0.05), ...lineOpts('#ffca28') },
      ]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'bottom', labels: { boxWidth: 10, padding: 16 } }
      },
      scales: {
        x: { grid: { color: '#ffffff06' }, ticks: { maxTicksLimit: 8 } },
        y: { grid: { color: '#ffffff06' }, min: 0.6, max: 1.0, ticks: { callback: v => (v * 100).toFixed(0) + '%' } }
      }
    }
  });
}

/* ===== PREDICT BUTTON (calls FastAPI) ===== */
document.getElementById('predictBtn').addEventListener('click', async () => {
  const machineId = document.getElementById('machineSelect').value;
  document.getElementById('machineIdLabel').textContent = machineId;

  // Generate mock sensor window (100 readings)
  const readings = makeTimeSeries(100, 1.4, 0.4);

  try {
    const [anomRes, faultRes, rulRes] = await Promise.all([
      fetch(`${API}/predict/anomaly`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ machine_id: machineId, sensor_readings: readings, sampling_rate_hz: 1000 })
      }).then(r => r.json()),
      fetch(`${API}/predict/fault`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ machine_id: machineId, sensor_readings: readings, sampling_rate_hz: 1000 })
      }).then(r => r.json()),
      fetch(`${API}/predict/rul`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ machine_id: machineId, sensor_readings: readings, sampling_rate_hz: 1000 })
      }).then(r => r.json()),
    ]);

    // Update meta row
    document.getElementById('machineRUL').textContent = rulRes.rul_days.toFixed(1) + ' days';
    document.getElementById('machineFault').textContent = faultRes.fault_class;
    document.getElementById('machineConf').textContent = (faultRes.confidence * 100).toFixed(0) + '%';
    document.getElementById('machineLastSeen').textContent = 'Just now';

    const isAnomaly = anomRes.is_anomaly;
    const chip = document.getElementById('machineStatus');
    chip.textContent = isAnomaly ? 'ANOMALY' : 'NORMAL';
    chip.className = 'meta-val status-chip ' + (isAnomaly ? 'red' : 'green');

  } catch (e) {
    // API not running — update with demo data
    document.getElementById('machineRUL').textContent = '42.0 days';
    document.getElementById('machineFault').textContent = 'Normal';
    document.getElementById('machineConf').textContent = '94%';
    document.getElementById('machineStatus').textContent = 'NORMAL';
    document.getElementById('machineStatus').className = 'meta-val status-chip green';
    document.getElementById('machineLastSeen').textContent = 'Just now';
  }
});

/* ===== REFRESH ===== */
document.getElementById('refreshBtn').addEventListener('click', () => {
  buildHeatmap();
  if (anomalyChart) {
    const newScores = makeTimeSeries(48, 0.08, 0.06, [20, 21, 35]);
    anomalyChart.data.datasets[0].data = newScores;
    anomalyChart.data.labels = makeTimeLabels(48, 0.5);
    anomalyChart.update();
  }
});

/* ===== EXPORT ===== */
document.getElementById('exportBtn').addEventListener('click', () => {
  const rows = [
    ['Machine', 'Anomaly Score', 'Fault Class', 'RUL (days)', 'Timestamp'],
    ...MACHINES.map(m => [m, randBetween(0.02, 0.3), 'normal', randBetween(20, 60, 1), new Date().toISOString()])
  ];
  const csv = rows.map(r => r.join(',')).join('\n');
  const blob = new Blob([csv], { type: 'text/csv' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url; a.download = 'pdm_report.csv'; a.click();
});

/* ===== INIT ===== */
initOverviewCharts();
buildHeatmap();
renderAlerts();

// Auto-refresh heatmap every 30s
setInterval(buildHeatmap, 30000);
