"""
IP address helpers: multi-API failover resolution (ip-api.com -> ipapi.co)
+ Haversine distance calculator for detecting Location Mismatch / GPS Spoofing.
"""
import math
import requests

_location_cache = {}


def get_client_ip(request) -> str:
    """Extract real client IP from request headers or remote address."""
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "0.0.0.0"


def resolve_location(ip: str) -> str:
    """Backward-compatible helper: returns just the 'City, Region, Country' string."""
    return resolve_geo(ip)["location"]


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates the Great Circle distance between two lat/lon points in Kilometers."""
    try:
        R = 6371.0  # Earth radius in KM
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c
    except Exception:
        return 0.0


def resolve_geo(ip: str) -> dict:
    """
    Multi-API Failover Geolocation:
    1. Tries Primary API (ip-api.com)
    2. Falls back to Secondary API (ipapi.co) if primary times out or fails.
    3. Handles local loopback WAN resolution seamlessly.
    """
    if not ip:
        ip = "0.0.0.0"

    if ip in _location_cache:
        return _location_cache[ip]

    is_local = ip.startswith(("10.", "192.168.", "127.", "172.")) or ip == "0.0.0.0"

    # Attempt 1: ip-api.com
    url1 = "http://ip-api.com/json/?fields=status,city,regionName,country,lat,lon,proxy,hosting,query" if is_local else f"http://ip-api.com/json/{ip}?fields=status,city,regionName,country,lat,lon,proxy,hosting,query"

    try:
        resp = requests.get(url1, timeout=3)
        data = resp.json()
        if data.get("status") == "success":
            city = data.get("city", "")
            region = data.get("regionName", "")
            country = data.get("country", "")
            location_parts = [p for p in [city, region, country] if p]

            result = {
                "location": ", ".join(location_parts) if location_parts else "Unknown Location",
                "lat": float(data.get("lat", 0.0)),
                "lon": float(data.get("lon", 0.0)),
                "is_proxy": bool(data.get("proxy", False)),
                "is_hosting": bool(data.get("hosting", False)),
                "resolved_ip": data.get("query", ip)
            }
            _location_cache[ip] = result
            return result
    except Exception:
        pass

    # Attempt 2: Failover to ipapi.co
    url2 = "https://ipapi.co/json/" if is_local else f"https://ipapi.co/{ip}/json/"
    try:
        resp = requests.get(url2, timeout=3)
        data = resp.json()
        if "error" not in data and "latitude" in data:
            city = data.get("city", "")
            region = data.get("region", "")
            country = data.get("country_name", "")
            location_parts = [p for p in [city, region, country] if p]

            result = {
                "location": ", ".join(location_parts) if location_parts else "Unknown Location",
                "lat": float(data.get("latitude", 0.0)),
                "lon": float(data.get("longitude", 0.0)),
                "is_proxy": False,
                "is_hosting": False,
                "resolved_ip": data.get("ip", ip)
            }
            _location_cache[ip] = result
            return result
    except Exception:
        pass

    result = {
        "location": "Unknown Location",
        "lat": 0.0,
        "lon": 0.0,
        "is_proxy": False,
        "is_hosting": False,
        "resolved_ip": ip
    }
    _location_cache[ip] = result
    return result
