"""
Smart Redistribution Matching Engine.
Combines Category matching, Haversine spatial proximity, Urgency weighting,
and Quantity fulfillment into a unified multi-criteria scoring algorithm.
"""
from dsa.location_utils import haversine_distance, calculate_proximity_score, resolve_coordinates

class SmartMatchingEngine:
    """
    Evaluates compatibility between donated Resources and receiver Requests.
    Produces deterministic, explainable scores [0.0 - 100.0] with full breakdown.
    """
    
    # Weight configuration
    WEIGHT_CATEGORY = 0.35
    WEIGHT_LOCATION = 0.25
    WEIGHT_URGENCY = 0.20
    WEIGHT_QUANTITY = 0.20

    @classmethod
    def calculate_match(cls, request: dict, resource: dict) -> dict:
        """
        Calculates a detailed match profile between one request and one resource.
        """
        # 1. Category Matching
        req_cat = (request.get('needed_category') or request.get('category') or '').strip().lower()
        res_cat = (resource.get('category') or '').strip().lower()

        if req_cat and res_cat and req_cat == res_cat:
            cat_score = 100.0
            cat_status = "Exact Match"
        elif req_cat in ['other', 'general'] or res_cat in ['other', 'general']:
            cat_score = 60.0
            cat_status = "Partial Compatibility"
        else:
            cat_score = 10.0
            cat_status = "Category Mismatch"

        # 2. Location & Haversine Distance
        req_lat, req_lon = resolve_coordinates(
            request.get('city'), request.get('latitude'), request.get('longitude')
        )
        res_lat, res_lon = resolve_coordinates(
            resource.get('city'), resource.get('latitude'), resource.get('longitude')
        )

        distance_km = haversine_distance(req_lat, req_lon, res_lat, res_lon)
        loc_score = calculate_proximity_score(distance_km)

        # 3. Urgency Weight
        urgency = request.get('urgency_level', 'Medium')
        urgency_map = {
            'Critical': 100.0,
            'High': 85.0,
            'Medium': 60.0,
            'Low': 35.0
        }
        urg_score = urgency_map.get(urgency, 60.0)

        # 4. Quantity Fulfillment
        req_qty = max(1, int(request.get('quantity_requested') or request.get('quantity') or 1))
        res_qty = max(1, int(resource.get('quantity') or 1))

        if res_qty >= req_qty:
            qty_score = 100.0
            qty_status = f"Fully Covers Request ({res_qty} available for {req_qty} requested)"
        else:
            qty_score = round((res_qty / req_qty) * 100.0, 1)
            qty_status = f"Partial Fulfillment ({res_qty} available of {req_qty} requested)"

        # Composite Weighted Score
        composite_score = (
            (cls.WEIGHT_CATEGORY * cat_score) +
            (cls.WEIGHT_LOCATION * loc_score) +
            (cls.WEIGHT_URGENCY * urg_score) +
            (cls.WEIGHT_QUANTITY * qty_score)
        )
        composite_score = round(composite_score, 1)

        # Qualitative label
        if composite_score >= 85:
            match_tier = "Excellent Match"
            badge_color = "green"
        elif composite_score >= 70:
            match_tier = "Strong Match"
            badge_color = "blue"
        elif composite_score >= 50:
            match_tier = "Moderate Match"
            badge_color = "yellow"
        else:
            match_tier = "Low Match"
            badge_color = "gray"

        # Construct explanation
        explanation_parts = []
        explanation_parts.append(f"{cat_status} for '{resource.get('category', 'item')}'.")
        explanation_parts.append(f"Located {distance_km} km away ({loc_score}% proximity).")
        explanation_parts.append(f"{qty_status}.")
        if urgency == 'Critical':
            explanation_parts.append("Critical priority request boosted.")

        return {
            "resource_id": resource.get('id'),
            "request_id": request.get('id'),
            "resource": resource,
            "request": request,
            "distance_km": distance_km,
            "composite_score": composite_score,
            "match_tier": match_tier,
            "badge_color": badge_color,
            "breakdown": {
                "category": {"score": cat_score, "weight": cls.WEIGHT_CATEGORY, "weighted": round(cat_score * cls.WEIGHT_CATEGORY, 1), "status": cat_status},
                "location": {"score": loc_score, "weight": cls.WEIGHT_LOCATION, "weighted": round(loc_score * cls.WEIGHT_LOCATION, 1), "distance_km": distance_km},
                "urgency": {"score": urg_score, "weight": cls.WEIGHT_URGENCY, "weighted": round(urg_score * cls.WEIGHT_URGENCY, 1), "level": urgency},
                "quantity": {"score": qty_score, "weight": cls.WEIGHT_QUANTITY, "weighted": round(qty_score * cls.WEIGHT_QUANTITY, 1), "status": qty_status}
            },
            "summary": " ".join(explanation_parts)
        }

    @classmethod
    def find_best_resources_for_request(cls, request: dict, resources: list[dict], min_score: float = 30.0, limit: int = 6) -> list[dict]:
        """
        Ranks all available resources against a given request using the matching algorithm.
        """
        matches = []
        for res in resources:
            if res.get('status', 'Available') != 'Available':
                continue
            match_data = cls.calculate_match(request, res)
            if match_data['composite_score'] >= min_score:
                matches.append(match_data)

        # Sort descending by composite score
        matches.sort(key=lambda x: x['composite_score'], reverse=True)
        return matches[:limit]

    @classmethod
    def find_best_requests_for_resource(cls, resource: dict, requests: list[dict], min_score: float = 30.0, limit: int = 6) -> list[dict]:
        """
        Ranks pending requests against a given resource.
        """
        matches = []
        for req in requests:
            if req.get('status', 'Pending') not in ['Pending', 'Matched']:
                continue
            match_data = cls.calculate_match(req, resource)
            if match_data['composite_score'] >= min_score:
                matches.append(match_data)

        # Sort descending by composite score
        matches.sort(key=lambda x: x['composite_score'], reverse=True)
        return matches[:limit]

    @classmethod
    def global_matching_pairs(cls, resources: list[dict], requests: list[dict]) -> list[dict]:
        """
        Calculates top optimal matches across all active resources and pending requests
        for the system-wide Redistribution Matching Dashboard.
        """
        available_res = [r for r in resources if r.get('status') == 'Available']
        pending_req = [q for q in requests if q.get('status') in ['Pending', 'Matched']]

        all_pairings = []
        for req in pending_req:
            for res in available_res:
                match_data = cls.calculate_match(req, res)
                # Only include relevant candidate pairings
                if match_data['composite_score'] >= 45.0:
                    all_pairings.append(match_data)

        all_pairings.sort(key=lambda x: x['composite_score'], reverse=True)
        return all_pairings
