/**
 * AI Analytics charts — loads once, then polls every 8 seconds and updates
 * the existing Chart.js instances in place (no page reload, no flicker).
 */
let riskPieChart = null;
let riskTrendChart = null;

async function loadRiskDistribution() {
  try {
    const res = await fetch("/ai/api/risk-distribution");
    const dist = await res.json();
    return [dist.low, dist.medium, dist.high];
  } catch (e) {
    console.error("Failed to load risk distribution", e);
    return null;
  }
}

async function loadRiskTrend() {
  try {
    const res = await fetch("/ai/api/risk-trend");
    const trend = await res.json();
    return { labels: trend.map(t => t.date), data: trend.map(t => t.avg_risk_score) };
  } catch (e) {
    console.error("Failed to load risk trend", e);
    return null;
  }
}

async function initCharts() {
  const pieCtx = document.getElementById("riskPieChart");
  const trendCtx = document.getElementById("riskTrendChart");
  if (!pieCtx || !trendCtx) return;

  const distData = await loadRiskDistribution();
  riskPieChart = new Chart(pieCtx, {
    type: "doughnut",
    data: {
      labels: ["Low", "Medium", "High"],
      datasets: [{ data: distData || [0, 0, 0], backgroundColor: ["#198754", "#ffc107", "#dc3545"] }],
    },
    options: { responsive: true, plugins: { legend: { position: "bottom" } } },
  });

  const trend = await loadRiskTrend();
  riskTrendChart = new Chart(trendCtx, {
    type: "line",
    data: {
      labels: trend ? trend.labels : [],
      datasets: [{
        label: "Avg Risk Score",
        data: trend ? trend.data : [],
        borderColor: "#3949ab",
        backgroundColor: "rgba(57,73,171,0.15)",
        tension: 0.3,
        fill: true,
      }],
    },
    options: { responsive: true, animation: { duration: 400 }, scales: { y: { min: 0, max: 100 } } },
  });
}

async function refreshCharts() {
  if (riskPieChart) {
    const distData = await loadRiskDistribution();
    if (distData) {
      riskPieChart.data.datasets[0].data = distData;
      riskPieChart.update();
    }
  }
  if (riskTrendChart) {
    const trend = await loadRiskTrend();
    if (trend) {
      riskTrendChart.data.labels = trend.labels;
      riskTrendChart.data.datasets[0].data = trend.data;
      riskTrendChart.update();
    }
  }
}

document.addEventListener("DOMContentLoaded", async function () {
  await initCharts();
  setInterval(refreshCharts, 8000);
});
