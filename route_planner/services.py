import requests
import logging
import hashlib
from typing import Any, Dict, List, Optional, Tuple

from django.contrib.gis.geos import LineString
from django.contrib.gis.measure import D
from django.contrib.gis.db.models.functions import LineLocatePoint
from django.core.cache import cache

from .models import FuelStation

logger = logging.getLogger(__name__)

# --- CACHE KEYS ---
GEO_CACHE_PREFIX = "geo_v3_"
ROUTE_CACHE_PREFIX = "route_v3_"

# --- CONFIGURATION CONSTANTS ---
TANK_CAPACITY_MILES = 500.0
FUEL_EFFICIENCY_MPG = 10.0
MAX_SPATIAL_BUFFER_MILES = 3.0  # Search radius around route
METERS_TO_MILES_FACTOR = 0.000621371

# --- API ENDPOINTS ---
NOMINATIM_ENDPOINT = "https://nominatim.openstreetmap.org/search"
OSRM_ENDPOINT = "http://router.project-osrm.org/route/v1/driving/"


def get_coordinates(location_name: str) -> Tuple[Optional[float], Optional[float]]:
    """Resolves a location string into coordinates via Nominatim with standard caching."""
    if not location_name:
        return None, None

    cache_key = f"{GEO_CACHE_PREFIX}{hashlib.md5(location_name.lower().encode()).hexdigest()}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    params = {'q': location_name, 'format': 'json', 'limit': 1, 'countrycodes': 'us'}
    headers = {'User-Agent': 'FuelRoutePlanner/1.0'}
    
    try:
        response = requests.get(NOMINATIM_ENDPOINT, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data:
            payload = data[0]
            result = (float(payload['lon']), float(payload['lat']))
            cache.set(cache_key, result, timeout=604800) # 1 week
            return result
    except Exception as e:
        logger.error(f"Geocoding error for '{location_name}': {e}")
        
    return None, None


def get_route(start_coords: Tuple[float, float], end_coords: Tuple[float, float]) -> Tuple[Optional[Dict[str, Any]], float]:
    """Calculates route geometry and distance via OSRM with standard caching."""
    coordinate_string = f"{start_coords[0]},{start_coords[1]};{end_coords[0]},{end_coords[1]}"
    cache_key = f"{ROUTE_CACHE_PREFIX}{hashlib.md5(coordinate_string.encode()).hexdigest()}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    url = f"{OSRM_ENDPOINT}{coordinate_string}"
    params = {'geometries': 'geojson', 'overview': 'full'}
    
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        payload = response.json()
        if payload.get('routes'):
            route_data = payload['routes'][0]
            distance_miles = route_data['distance'] * METERS_TO_MILES_FACTOR
            result = (route_data['geometry'], distance_miles)
            cache.set(cache_key, result, timeout=604800) # 1 week
            return result
    except Exception as e:
        logger.error(f"Routing error for {coordinate_string}: {e}")
        
    return None, 0.0


def get_stations_along_route(route_geometry: Dict[str, Any], total_route_miles: float, max_distance_miles: float = MAX_SPATIAL_BUFFER_MILES) -> List[Dict[str, Any]]:
    """Queries fuel stations within a spatial buffer corridor along a given route.
    
    Uses database-level projection (ST_LineLocatePoint) for high performance.
    """
    try:
        route_line = LineString(route_geometry['coordinates'], srid=4326)
        
        # ST_LineLocatePoint is O(N) at database level, extremely fast.
        stations = FuelStation.objects.filter(
            location__distance_lte=(route_line, D(mi=max_distance_miles))
        ).annotate(
            fraction=LineLocatePoint(route_line, 'location')
        ).only('name', 'price', 'location', 'address', 'city', 'state')
        
        route_stations = []
        for station in stations:
            # Distance along line = fraction * total length
            distance_miles = station.fraction * total_route_miles
            
            route_stations.append({
                'name': station.name,
                'price': station.price,
                'location': {'lat': station.location.y, 'lng': station.location.x},
                'address': f"{station.address}, {station.city}, {station.state}",
                'distance_from_start': distance_miles
            })
                
        route_stations.sort(key=lambda x: x['distance_from_start'])
        return route_stations
    except Exception as e:
        logger.error(f"Spatial query failed: {e}")
        return []


def calculate_optimal_fuel_stops(stations: List[Dict[str, Any]], total_route_miles: float) -> Dict[str, Any]:
    """Greedy fueling optimization algorithm."""
    processed_stations = [
        {'name': 'Origin', 'price': float('inf'), 'distance_from_start': 0.0, 'address': 'Route Start'}
    ] + [dict(station) for station in stations]
    
    processed_stations.append({
        'name': 'Destination', 'price': 0.0, 'distance_from_start': total_route_miles, 'address': 'Route Terminus'
    })

    current_idx = 0
    current_fuel_miles = TANK_CAPACITY_MILES
    total_spent = 0.0
    stops = []

    while current_idx < len(processed_stations) - 1:
        current_station = processed_stations[current_idx]
        reachable = []

        for i in range(current_idx + 1, len(processed_stations)):
            dist = processed_stations[i]['distance_from_start'] - current_station['distance_from_start']
            if dist <= TANK_CAPACITY_MILES:
                reachable.append((i, processed_stations[i]))
            else:
                break

        if not reachable:
            return {"error": f"Distance to next fuel station from {current_station['name']} exceeds vehicle range."}

        cheaper = next((s for s in reachable if s[1]['price'] < current_station['price']), None)

        if cheaper:
            target = cheaper[1]
            dist_to_target = target['distance_from_start'] - current_station['distance_from_start']
            needed = dist_to_target - current_fuel_miles
            if needed > 0:
                gallons = needed / FUEL_EFFICIENCY_MPG
                cost = gallons * current_station['price']
                if current_station['name'] != 'Origin':
                    total_spent += cost
                    stops.append({
                        'station': current_station['name'], 'address': current_station['address'],
                        'gallons_purchased': round(gallons, 2), 'cost': round(cost, 2),
                        'price_per_gallon': current_station['price'],
                        'lat': current_station.get('location', {}).get('lat'),
                        'lng': current_station.get('location', {}).get('lng'),
                    })
                current_fuel_miles = 0.0
            else:
                current_fuel_miles -= dist_to_target
            current_idx = cheaper[0]
        else:
            needed = TANK_CAPACITY_MILES - current_fuel_miles
            if needed > 0 and current_station['name'] != 'Origin':
                gallons = needed / FUEL_EFFICIENCY_MPG
                cost = gallons * current_station['price']
                total_spent += cost
                stops.append({
                    'station': current_station['name'], 'address': current_station['address'],
                    'gallons_purchased': round(gallons, 2), 'cost': round(cost, 2),
                    'price_per_gallon': current_station['price'],
                    'lat': current_station.get('location', {}).get('lat'),
                    'lng': current_station.get('location', {}).get('lng'),
                })
                current_fuel_miles = TANK_CAPACITY_MILES

            best_next = min(reachable, key=lambda x: x[1]['price'])
            dist_to_target = best_next[1]['distance_from_start'] - current_station['distance_from_start']
            current_fuel_miles -= dist_to_target
            current_idx = best_next[0]

    return {"optimal_stops": stops, "total_cost": round(total_spent, 2)}
