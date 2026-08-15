// Base Map Layers
const darkLayer = L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
  attribution: '&copy; OpenStreetMap &copy; CARTO',
  subdomains: 'abcd',
  maxZoom: 19
});

const satelliteLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
  attribution: '&copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community',
  maxZoom: 19
});

const streetLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap contributors',
  maxZoom: 19
});

const baseMaps = {
  "<span style='color:#00f2fe;font-weight:600;'>🌑 SOC Dark Mode</span>": darkLayer,
  "<span style='color:#ffb800;font-weight:600;'>🛰️ Satellite Building View</span>": satelliteLayer,
  "<span style='color:#32d68a;font-weight:600;'>🗺️ OpenStreet Building Map</span>": streetLayer
};

const map = L.map('threatMap', { 
  worldCopyJump: true,
  layers: [darkLayer]
}).setView([20, 78], 3);

// Add Layer Switcher Control to top-right corner
L.control.layers(baseMaps, null, { position: 'topright' }).addTo(map);

let markersMap = {};
let threatEvents = [];
let boundsGroup = L.featureGroup();

function clearMarkers() {
  Object.values(markersMap).forEach(m => map.removeLayer(m));
  markersMap = {};
  boundsGroup.clearLayers();
}

function focusThreat(id, lat, lon) {
  // Highlight active item in side list
  document.querySelectorAll('.attack-card-item').forEach(el => el.classList.remove('active-threat'));
  const activeEl = document.getElementById(`attack-item-${id}`);
  if (activeEl) {
    activeEl.classList.add('active-threat');
    activeEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  // Smoothly fly to exact coordinates on the map and open popup (Zoom 16 for Building View)
  if (lat != null && lon != null) {
    map.flyTo([lat, lon], 16, { animate: true, duration: 1.5 });
    const targetMarker = markersMap[id];
    if (targetMarker) {
      setTimeout(() => {
        targetMarker.openPopup();
      }, 1400);
    }
  }
}

function renderAttackList(events) {
  const container = document.getElementById('attackListContainer');
  const badge = document.getElementById('attackListBadge');
  const totalCount = document.getElementById('totalThreatCount');

  if (!container) return;

  if (badge) badge.textContent = events.length;
  if (totalCount) totalCount.textContent = events.length;

  if (events.length === 0) {
    container.innerHTML = `<div class="text-center text-muted py-5"><i class="bi bi-shield-check fs-1 text-success"></i><p class="mt-2">No threats captured yet.</p></div>`;
    return;
  }

  container.innerHTML = events.map(ev => {
    const riskBadgeClass = ev.risk_level === 'high' ? 'bg-danger text-light' : ev.risk_level === 'medium' ? 'bg-warning text-light' : 'bg-success text-light';
    const borderClass = ev.risk_level === 'high' ? 'border-danger' : ev.risk_level === 'medium' ? 'border-warning' : 'border-success';
    const formattedTime = new Date(ev.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    const formattedDate = new Date(ev.created_at).toLocaleDateString([], { month: 'short', day: 'numeric' });

    return `
      <div class="attack-card-item ${borderClass}" id="attack-item-${ev.id}" onclick="focusThreat(${ev.id}, ${ev.lat}, ${ev.lon})">
        <div class="d-flex justify-content-between align-items-center mb-1">
          <span class="badge ${riskBadgeClass} px-2 py-1">${ev.risk_level.toUpperCase()}</span>
          <span class="text-muted extra-small"><i class="bi bi-clock"></i> ${formattedDate} ${formattedTime}</span>
        </div>
        <div class="d-flex justify-content-between align-items-center">
          <div class="fw-bold mono-code text-cyan fs-6"><i class="bi bi-pc-display text-info"></i> ${ev.ip_address}</div>
          <span class="badge bg-dark border border-secondary text-secondary small">${ev.action_taken ? ev.action_taken.toUpperCase() : 'LOGGED'}</span>
        </div>
        <div class="text-light small mt-1">
          <i class="bi bi-building text-danger me-1"></i> <strong>${ev.location ?? 'Unknown'}</strong>
        </div>
        <div class="d-flex justify-content-between align-items-center mt-1 pt-1 border-top border-secondary-subtle extra-small text-muted">
          <span class="mono-code text-info"><i class="bi bi-crosshair"></i> ${ev.lat ? ev.lat.toFixed(4) : 'N/A'}, ${ev.lon ? ev.lon.toFixed(4) : 'N/A'}</span>
          <span class="fw-semibold text-warning">Risk: ${ev.risk_score}</span>
        </div>
      </div>
    `;
  }).join('');
}

function filterAttackList() {
  const query = document.getElementById('attackSearch').value.toLowerCase();
  const filtered = threatEvents.filter(ev =>
    (ev.ip_address && ev.ip_address.toLowerCase().includes(query)) ||
    (ev.location && ev.location.toLowerCase().includes(query)) ||
    (ev.risk_level && ev.risk_level.toLowerCase().includes(query))
  );
  renderAttackList(filtered);
}

function createRadarIcon(riskLevel) {
  const riskClass = riskLevel === 'high' ? 'radar-high' : riskLevel === 'medium' ? 'radar-medium' : 'radar-low';
  return L.divIcon({
    className: 'custom-radar-icon',
    html: `
      <div class="radar-marker-wrap ${riskClass}">
        <div class="radar-marker-pulse"></div>
        <div class="radar-marker-dot"></div>
      </div>
    `,
    iconSize: [20, 20],
    iconAnchor: [10, 10],
    popupAnchor: [0, -10]
  });
}

async function refreshThreatMap() {
  try {
    const res = await fetch('/ai/api/threat-locations');
    if (!res.ok) return;
    threatEvents = await res.json();

    clearMarkers();
    let hasValidCoords = false;

    threatEvents.forEach(ev => {
      if (ev.lat == null || ev.lon == null) return;

      hasValidCoords = true;
      const icon = createRadarIcon(ev.risk_level);
      const marker = L.marker([ev.lat, ev.lon], { icon }).addTo(map);
      boundsGroup.addLayer(marker);

      marker.bindPopup(`
        <div style="min-width:220px;">
          <h6 class="m-0 text-danger fw-bold"><i class="bi bi-building"></i> ${ev.location ?? 'Unknown'}</h6>
          <hr class="my-1 border-secondary">
          <div class="small">
            <strong>Attacker IP:</strong> <code class="text-info fs-6 mono-code">${ev.ip_address}</code><br>
            <strong>GPS Coordinates:</strong> <code class="mono-code">${ev.lat.toFixed(4)}°, ${ev.lon.toFixed(4)}°</code><br>
            <strong>Risk Score:</strong> <span class="badge ${ev.risk_level === 'high' ? 'bg-danger' : ev.risk_level === 'medium' ? 'bg-warning text-light' : 'bg-success'}">${ev.risk_score} (${ev.risk_level.toUpperCase()})</span><br>
            <strong>Action Taken:</strong> <code>${ev.action_taken ? ev.action_taken.toUpperCase() : 'MONITORED'}</code><br>
            <small class="text-muted"><i class="bi bi-clock"></i> ${new Date(ev.created_at).toLocaleString()}</small>
          </div>
        </div>
      `);

      marker.on('click', () => {
        focusThreat(ev.id, ev.lat, ev.lon);
      });

      markersMap[ev.id] = marker;
    });

    renderAttackList(threatEvents);

    if (hasValidCoords && !window.hasUserZoomed) {
      map.fitBounds(boundsGroup.getBounds(), { padding: [40, 40], maxZoom: 14 });
      window.hasUserZoomed = true;
    }

  } catch (err) {
    console.error('Failed to refresh threat map', err);
  }
}

document.addEventListener("DOMContentLoaded", function () {
  refreshThreatMap();
  setInterval(refreshThreatMap, 10000);
});
