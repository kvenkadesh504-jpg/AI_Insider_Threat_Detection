import time
from datetime import datetime
from collections import defaultdict, deque

from flask import request
from user_agents import parse as parse_ua

from utils.ip_utils import get_client_ip, resolve_geo, haversine_distance

_request_log = defaultdict(lambda: deque(maxlen=200))


def track_request_frequency(ip: str) -> int:
    now = time.time()
    window = _request_log[ip]
    window.append(now)
    while window and now - window[0] > 60:
        window.popleft()
    return len(window)


def capture_uba_signals(user) -> dict:
    form_ip = request.form.get("public_ip", "").strip() if request.form else ""
    ip = form_ip if form_ip else get_client_ip(request)

    ua_string = request.headers.get("User-Agent", "")
    ua = parse_ua(ua_string)

    browser = ua.browser.family or "Unknown"
    os_name = ua.os.family or "Unknown"
    device = "Mobile" if ua.is_mobile else ("Tablet" if ua.is_tablet else "Desktop")

    now = datetime.utcnow()
    ip_geo = resolve_geo(ip)

    geo = dict(ip_geo)
    is_geo_mismatch = False
    geo_distance_km = 0.0

    # Use live client GPS coordinates passed from browser if available
    if request.form:
        client_lat = request.form.get("client_lat")
        client_lon = request.form.get("client_lon")
        client_loc = request.form.get("client_location")

        if client_lat and client_lon:
            try:
                gps_lat = float(client_lat)
                gps_lon = float(client_lon)
                geo["lat"] = gps_lat
                geo["lon"] = gps_lon
                if client_loc:
                    geo["location"] = client_loc

                if ip_geo.get("lat") and ip_geo.get("lon"):
                    geo_distance_km = haversine_distance(ip_geo["lat"], ip_geo["lon"], gps_lat, gps_lon)
                    if geo_distance_km > 100.0:
                        is_geo_mismatch = True
            except (ValueError, TypeError):
                pass

    return {
        "ip_address": ip,
        "browser": browser,
        "os": os_name,
        "device": device,
        "location": geo["location"],
        "latitude": geo["lat"],
        "longitude": geo["lon"],
        "is_proxy": geo.get("is_proxy", False),
        "is_hosting": geo.get("is_hosting", False),
        "is_geo_mismatch": is_geo_mismatch,
        "geo_distance_km": geo_distance_km,
        "login_hour": now.hour,
        "day_of_week": now.weekday(),
        "session_duration": 0,
        "request_frequency": track_request_frequency(ip),
        "failed_attempts_before": getattr(user, "failed_login_count", 0),
    }
