const API_BASE = "http://localhost:8000/api/sensor";
const POLL_INTERVAL_MS = 3000;

const SENSOR_META = {
  "temp-01": { label: "Temperatura", unit: "°C" },
  "hum-01": { label: "Umidade", unit: "%" },
  "lum-01": { label: "Luminosidade", unit: "lux" },
  "mot-01": { label: "Movimento", unit: "" },
};

const statusBadge = document.getElementById("api-status");
const refreshBtn = document.getElementById("refresh-btn");
const sensorCardsEl = document.getElementById("sensor-cards");
const readingsTbodyEl = document.getElementById("readings-tbody");
const lastUpdateEl = document.getElementById("last-update");
const chartCanvas = document.getElementById("sensor-chart");

let telemetryChart = null;

function formatValue(sensorId, rawValue) {
  const meta = SENSOR_META[sensorId] || { label: sensorId, unit: "" };

  if (sensorId === "mot-01") {
    return Number(rawValue) >= 1 ? "Movimento detectado" : "Sem movimento";
  }

  const num = Number(rawValue);
  const formatted = Number.isNaN(num) ? String(rawValue) : num.toFixed(1).replace(/\.0$/, "");
  return meta.unit ? `${formatted} ${meta.unit}` : formatted;
}

function formatSensorTitle(sensorId) {
  const meta = SENSOR_META[sensorId];
  return meta ? `${meta.label} (${sensorId})` : sensorId;
}

function formatTimestamp(isoString) {
  if (!isoString) return "-";
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return isoString;
  return date.toLocaleString("pt-BR");
}

function formatShortTime(isoString) {
  if (!isoString) return "";
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return isoString;
  return date.toLocaleTimeString("pt-BR");
}

function setApiStatus(state, text) {
  statusBadge.className = "status-badge";
  if (state === "ok") {
    statusBadge.classList.add("status-ok");
  } else if (state === "error") {
    statusBadge.classList.add("status-error");
  } else {
    statusBadge.classList.add("status-loading");
  }
  statusBadge.textContent = text;
}

function renderLatestCards(latestList) {
  const mapById = new Map();
  if (Array.isArray(latestList)) {
    for (const item of latestList) {
      mapById.set(item.sensorId, item);
    }
  }

  const orderedIds = Object.keys(SENSOR_META);
  for (const sid of mapById.keys()) {
    if (!orderedIds.includes(sid)) {
      orderedIds.push(sid);
    }
  }

  sensorCardsEl.innerHTML = orderedIds
    .map((sensorId) => {
      const item = mapById.get(sensorId);
      const title = formatSensorTitle(sensorId);
      const valueText = item ? formatValue(sensorId, item.value) : "Sem leitura";
      const timeText = item ? `Atualizado: ${formatTimestamp(item.timestamp)}` : "Aguardando dados";

      return `
        <article class="sensor-card">
          <span class="sensor-id">${title}</span>
          <strong class="sensor-value">${valueText}</strong>
          <span class="meta-text">${timeText}</span>
        </article>
      `;
    })
    .join("");
}

function renderHistoryChart(readingsList) {
  if (!chartCanvas || typeof Chart === "undefined") return;

  const ordered = Array.isArray(readingsList) ? [...readingsList].reverse() : [];
  const tempSeries = ordered.filter((r) => r.sensorId === "temp-01").slice(-12);
  const humSeries = ordered.filter((r) => r.sensorId === "hum-01").slice(-12);

  const labels = (tempSeries.length >= humSeries.length ? tempSeries : humSeries).map((r) =>
    formatShortTime(r.timestamp)
  );

  const tempValues = tempSeries.map((r) => Number(r.value));
  const humValues = humSeries.map((r) => Number(r.value));

  if (!telemetryChart) {
    telemetryChart = new Chart(chartCanvas.getContext("2d"), {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: "Temperatura (°C)",
            data: tempValues,
            borderColor: "#38bdf8",
            backgroundColor: "rgba(56, 189, 248, 0.15)",
            tension: 0.3,
          },
          {
            label: "Umidade (%)",
            data: humValues,
            borderColor: "#4ade80",
            backgroundColor: "rgba(74, 222, 128, 0.15)",
            tension: 0.3,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,
        plugins: {
          legend: {
            labels: { color: "#f8fafc" },
          },
        },
        scales: {
          x: {
            ticks: { color: "#94a3b8" },
            grid: { color: "rgba(148, 163, 184, 0.12)" },
          },
          y: {
            ticks: { color: "#94a3b8" },
            grid: { color: "rgba(148, 163, 184, 0.12)" },
          },
        },
      },
    });
    return;
  }

  telemetryChart.data.labels = labels;
  telemetryChart.data.datasets[0].data = tempValues;
  telemetryChart.data.datasets[1].data = humValues;
  telemetryChart.update();
}

function renderReadingsTable(readingsList) {
  if (!Array.isArray(readingsList) || readingsList.length === 0) {
    readingsTbodyEl.innerHTML = `
      <tr>
        <td colspan="4" class="empty-row">Nenhuma leitura encontrada no banco.</td>
      </tr>
    `;
    return;
  }

  const recentRows = readingsList.slice(0, 30);
  readingsTbodyEl.innerHTML = recentRows
    .map(
      (row) => `
        <tr>
          <td>${row.id}</td>
          <td>${formatSensorTitle(row.sensorId)}</td>
          <td>${formatValue(row.sensorId, row.value)}</td>
          <td>${formatTimestamp(row.timestamp)}</td>
        </tr>
      `
    )
    .join("");
}

async function fetchDashboardData() {
  try {
    const [latestRes, historyRes] = await Promise.all([
      fetch(`${API_BASE}/data/latest`),
      fetch(`${API_BASE}/data?limit=50`),
    ]);

    if (!latestRes.ok || !historyRes.ok) {
      throw new Error(`HTTP ${latestRes.status} / ${historyRes.status}`);
    }

    const [latestData, historyData] = await Promise.all([
      latestRes.json(),
      historyRes.json(),
    ]);

    renderLatestCards(latestData);
    renderHistoryChart(historyData);
    renderReadingsTable(historyData);

    setApiStatus("ok", "API online (:8000)");
    lastUpdateEl.textContent = `Última sincronização: ${new Date().toLocaleTimeString("pt-BR")}`;
  } catch (err) {
    setApiStatus("error", "API offline");
    lastUpdateEl.textContent = `Falha ao conectar em ${API_BASE} (${err.message})`;
  }
}

refreshBtn.addEventListener("click", fetchDashboardData);

fetchDashboardData();
setInterval(fetchDashboardData, POLL_INTERVAL_MS);