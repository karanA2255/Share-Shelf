"""
Location utilities and Haversine distance calculations for location-based matching.
"""
import math

# Default city coordinates dictionary for automatic geocoding fallback
CITY_COORDINATES = {
    # US Cities
    "new york": (40.7128, -74.0060),
    "brooklyn": (40.6782, -73.9442),
    "queens": (40.7282, -73.7949),
    "manhattan": (40.7831, -73.9712),
    "bronx": (40.8448, -73.8648),
    "san francisco": (37.7749, -122.4194),
    "oakland": (37.8044, -122.2712),
    "san jose": (37.3382, -121.8863),
    "chicago": (41.8781, -87.6298),
    "austin": (30.2672, -97.7431),
    "seattle": (47.6062, -122.3321),
    "los angeles": (34.0522, -118.2437),
    "boston": (42.3601, -71.0589),
    
    # Global / India Cities (common in university/DSA projects)
    "mumbai": (19.0760, 72.8777),
    "delhi": (28.6139, 77.2090),
    "new delhi": (28.6139, 77.2090),
    "bengaluru": (12.9716, 77.5946),
    "bangalore": (12.9716, 77.5946),
    "pune": (18.5204, 73.8567),
    "hyderabad": (17.3850, 78.4867),
    "chennai": (13.0827, 80.2707),
    "kolkata": (22.5726, 88.3639),
    "ahmedabad": (23.0225, 72.5714),
    "jaipur": (26.9124, 75.7873),
    "london": (51.5074, -0.1278),
    "toronto": (43.6532, -79.3832),
}

def resolve_coordinates(city_name: str, lat=None, lon=None):
    """
    Returns (latitude, longitude). If explicit coordinates are missing,
    looks up known city coordinate table or defaults to (40.7128, -74.0060).
    """
    if lat is not None and lon is not None and (lat != 0 or lon != 0):
        try:
            return float(lat), float(lon)
        except (ValueError, TypeError):
            pass
    
    if city_name:
        normalized = city_name.strip().lower()
        if normalized in CITY_COORDINATES:
            return CITY_COORDINATES[normalized]
        for key, coords in CITY_COORDINATES.items():
            if key in normalized or normalized in key:
                return coords

    # Fallback to default
    return (40.7128, -74.0060)

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance in kilometers between two points
    on the earth (specified in decimal degrees).
    """
    # Earth radius in kilometers
    R = 6371.0

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    distance = R * c
    return round(distance, 2)

def calculate_proximity_score(distance_km: float, max_range_km: float = 50.0) -> float:
    """
    Converts distance in km to a normalized proximity score [0 to 100].
    Closer items get higher scores.
    Uses exponential decay curve: score = 100 * exp(-distance / decay_factor).
    """
    if distance_km <= 0.5:
        return 100.0
    if distance_km >= max_range_km:
        # Distance beyond practical range still gets a minor score based on linear falloff
        return max(5.0, round(100.0 * (1.0 - min(distance_km / (max_range_km * 2), 0.95)), 1))
    
    # Exponential decay with half-life ~12 km
    decay_factor = 14.0
    score = 100.0 * math.exp(-distance_km / decay_factor)
    return round(max(10.0, min(100.0, score)), 1)
