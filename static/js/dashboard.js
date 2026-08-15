function riskBadgeClass(level) {
  return { low: "bg-success", medium: "bg-warning text-dark", high: "bg-danger" }[level] || "bg-secondary";
}

function formatReasonsJS(reasonsJson) {
  if (!reasonsJson) return "Normal login profile";
  try {
    const reasons = typeof reasonsJson === 'string' ? JSON.parse(reasonsJson) : reasonsJson;
    if (Array.isArray(reasons) && reasons.length > 0) {
      return reasons.map(r => r.reason || r).join("; ");
    }
  } catch (e) {}
  return "Normal login profile";
}

async function refreshLiveActivity() {
  const tbody = document.getElementById("liveTableBody");
  if (!tbody) return;

  try {
    const res = await fetch("/api/live-activity");
    if (!res.ok) return;
    const rows = await res.json();

    tbody.innerHTML = rows.map(r => {
      const whyText = formatReasonsJS(r.risk_reasons);
      return `
        <tr>
          <td class="mono">${new Date(r.created_at).toLocaleString()}</td>
          <td class="mono">${r.user_id}</td>
          <td class="mono">${r.ip_address ?? "-"}</td>
          <td>${r.location ?? "-"}</td>
          <td class="mono">${r.risk_score}</td>
          <td><span class="badge ${riskBadgeClass(r.risk_level)}">${r.risk_level}</span></td>
          <td>${r.action_taken ?? "-"}</td>
          <td><span class="small text-secondary" title="${whyText.replace(/"/g, '&quot;')}">${whyText}</span></td>
        </tr>
      `;
    }).join("");
  } catch (err) {
    console.error("Failed to refresh live activity", err);
  }
}

document.addEventListener("DOMContentLoaded", function () {
  refreshLiveActivity();
  setInterval(refreshLiveActivity, 8000);
});

