function riskBadgeClass(level) {
  return { low: "bg-success", medium: "bg-warning text-dark", high: "bg-danger" }[level] || "bg-secondary";
}

async function refreshLiveActivity() {
  const tbody = document.getElementById("liveTableBody");
  if (!tbody) return;

  try {
    const res = await fetch("/api/live-activity");
    if (!res.ok) return;
    const rows = await res.json();

    tbody.innerHTML = rows.map(r => `
      <tr>
        <td>${new Date(r.created_at).toLocaleString()}</td>
        <td>${r.user_id}</td>
        <td>${r.ip_address ?? "-"}</td>
        <td>${r.location ?? "-"}</td>
        <td>${r.risk_score}</td>
        <td><span class="badge ${riskBadgeClass(r.risk_level)}">${r.risk_level}</span></td>
        <td>${r.action_taken ?? "-"}</td>
      </tr>
    `).join("");
  } catch (err) {
    console.error("Failed to refresh live activity", err);
  }
}

document.addEventListener("DOMContentLoaded", function () {
  refreshLiveActivity();
  setInterval(refreshLiveActivity, 8000);
});
