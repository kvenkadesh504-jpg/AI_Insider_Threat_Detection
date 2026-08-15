document.addEventListener("DOMContentLoaded", function () {
  const form = document.getElementById("loginForm");

  // 1. Fetch Real Public IP & Network Geolocation from IP API
  fetch('https://ipapi.co/json/')
    .then(res => res.json())
    .then(data => {
      if (data.ip) {
        const ipInput = document.getElementById('public_ip');
        if (ipInput) ipInput.value = data.ip;
      }
      if (data.latitude && data.longitude) {
        const latInput = document.getElementById('client_lat');
        const lonInput = document.getElementById('client_lon');
        const locInput = document.getElementById('client_location');

        if (latInput && !latInput.value) latInput.value = data.latitude;
        if (lonInput && !lonInput.value) lonInput.value = data.longitude;
        if (locInput && !locInput.value) {
          const locStr = [data.city, data.region, data.country_name].filter(Boolean).join(', ');
          locInput.value = locStr || 'Live Network Location';
        }
      }
    })
    .catch(() => {
      fetch('https://api.ipify.org?format=json')
        .then(r => r.json())
        .then(d => {
          if (d.ip) {
            const ipInput = document.getElementById('public_ip');
            if (ipInput) ipInput.value = d.ip;
          }
        }).catch(() => {});
    });

  // 2. Request High-Precision Browser HTML5 GPS Coordinates + Street/Road Reverse Geocoding
  if ("geolocation" in navigator) {
    navigator.geolocation.getCurrentPosition(
      function (position) {
        const lat = position.coords.latitude;
        const lon = position.coords.longitude;

        const latInput = document.getElementById('client_lat');
        const lonInput = document.getElementById('client_lon');
        const locInput = document.getElementById('client_location');

        if (latInput) latInput.value = lat;
        if (lonInput) lonInput.value = lon;

        // Reverse Geocode via OpenStreetMap Nominatim for exact Street, Road & House details
        fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}&addressdetails=1`)
          .then(res => res.json())
          .then(geoData => {
            if (geoData && geoData.address) {
              const addr = geoData.address;
              const street = [addr.house_number, addr.road || addr.street || addr.residential || addr.pedestrian].filter(Boolean).join(' ');
              const area = addr.suburb || addr.neighbourhood || addr.village || addr.quarter || addr.hamlet;
              const city = addr.city || addr.town || addr.municipality || addr.county;
              const state = addr.state;
              const country = addr.country;

              const fullAddressParts = [street, area, city, state, country].filter(Boolean);
              const fullAddress = fullAddressParts.length > 0 ? fullAddressParts.join(', ') : geoData.display_name;

              if (locInput && fullAddress) {
                locInput.value = fullAddress;
              }
            }
          })
          .catch(() => {
            if (locInput && (!locInput.value || locInput.value.includes('Local'))) {
              locInput.value = `Live GPS (${lat.toFixed(4)}, ${lon.toFixed(4)})`;
            }
          });
      },
      function (error) {
        console.log("Browser Geolocation note:", error.message);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
  }

  if (!form) return;
  form.addEventListener("submit", function () {
    const btn = form.querySelector('button[type="submit"]');
    if (btn) {
      btn.disabled = true;
      btn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Signing in...';
    }
  });
});
