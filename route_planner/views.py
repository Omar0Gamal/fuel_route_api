import hashlib
import concurrent.futures
from django.core.cache import cache
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import (
    calculate_optimal_fuel_stops,
    get_coordinates,
    get_route,
    get_stations_along_route,
)
from .serializers import RouteRequestSerializer, RouteResponseSerializer

CACHE_TIMEOUT_SECONDS = 86400

class RoutePlannerAPIView(APIView):
    """
    Standard synchronous API view for reliability and broad server compatibility.
    Uses ThreadPoolExecutor for parallel geocoding of origin and destination.
    """

    def post(self, request):
        """Calculates optimal fueling schedule using parallel I/O and spatial optimization."""
        serializer = RouteRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        start_location = serializer.validated_data['start']
        finish_location = serializer.validated_data['finish']

        raw_key = f"{start_location.lower()}_{finish_location.lower()}_v3"
        cache_key = hashlib.md5(raw_key.encode()).hexdigest()
        cached_response = cache.get(cache_key)
        if cached_response:
            return Response(cached_response, status=status.HTTP_200_OK)

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            future_start = executor.submit(get_coordinates, start_location)
            future_finish = executor.submit(get_coordinates, finish_location)
            
            start_coords = future_start.result()
            finish_coords = future_finish.result()

        if not start_coords or not finish_coords or not start_coords[0] or not finish_coords[0]:
            return Response(
                {"error": "Could not geocode provided locations in the US. Please be more specific."},
                status=status.HTTP_400_BAD_REQUEST
            )

        route_geometry, total_miles = get_route(start_coords, finish_coords)
        if not route_geometry:
            return Response(
                {"error": "Could not calculate route between these locations."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        stations_on_route = get_stations_along_route(route_geometry, total_miles)

        if not stations_on_route:
            response_data = {
                "route_map": route_geometry,
                "total_route_miles": round(total_miles, 2),
                "fuel_stops": [],
                "total_money_spent": "$0.00",
                "message": "No gas stations found along this route corridor."
            }
            cache.set(cache_key, response_data, timeout=CACHE_TIMEOUT_SECONDS)
            return Response(response_data, status=status.HTTP_200_OK)

        optimization_result = calculate_optimal_fuel_stops(stations_on_route, total_miles)

        if "error" in optimization_result:
            return Response({
                "error": optimization_result["error"],
                "message": (
                    "The vehicle cannot complete this route. The distance between "
                    "available fuel stations exceeds the maximum tank capacity (500 miles)."
                )
            }, status=status.HTTP_400_BAD_REQUEST)

        response_data = {
            "route_map": route_geometry,
            "total_route_miles": round(total_miles, 2),
            "fuel_stops": optimization_result.get('optimal_stops', []),
            "total_money_spent": f"${optimization_result.get('total_cost', 0.00):.2f}"
        }

        response_serializer = RouteResponseSerializer(data=response_data)
        if response_serializer.is_valid():
            final_data = response_serializer.data
            cache.set(cache_key, final_data, timeout=CACHE_TIMEOUT_SECONDS)
            return Response(final_data, status=status.HTTP_200_OK)

        return Response(response_data, status=status.HTTP_200_OK)
