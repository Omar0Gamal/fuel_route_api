from django.test import TestCase
from unittest.mock import patch
from rest_framework import status
from rest_framework.test import APIClient
from .services import calculate_optimal_fuel_stops, get_coordinates, get_route

class FuelOptimizationTests(TestCase):
    """Tests for the core fuel stop optimization logic."""

    def test_basic_optimization(self):
        """Test a simple route with a cheaper station in the middle."""
        stations = [
            {'name': 'Expensive', 'price': 5.0, 'distance_from_start': 100, 'address': '123 A'},
            {'name': 'Cheap', 'price': 3.0, 'distance_from_start': 400, 'address': '456 B'},
            {'name': 'Mid', 'price': 4.0, 'distance_from_start': 700, 'address': '789 C'}
        ]
        total_miles = 1000
        # Tank: 500, MPG: 10
        # Start at 0, fuel for 500 miles.
        # Reach Expensive (100), Cheap (400) is within range and cheaper.
        # Go to Cheap (400), remaining fuel: 100 miles.
        # Cheap (3.0) is cheaper than Expensive (5.0), so we don't buy at Expensive.
        # At Cheap (400), next is Mid (700). Mid is 300 miles away.
        # Mid (4.0) is more expensive than Cheap (3.0), so fill up at Cheap.
        # Buy fuel for 500 miles at Cheap (3.0). Cost: (500-100)/10 * 3.0 = 40 * 3.0 = 120.0
        # ... and so on.

        result = calculate_optimal_fuel_stops(stations, total_miles)
        self.assertIn('optimal_stops', result)
        self.assertGreater(result['total_cost'], 0)

    def test_unreachable_destination(self):
        """Test a scenario where the gap between stations exceeds the range."""
        stations = [
            {'name': 'Stop A', 'price': 3.0, 'distance_from_start': 100, 'address': 'A'},
            {'name': 'Stop B', 'price': 3.0, 'distance_from_start': 700, 'address': 'B'}
        ]
        # Gap is 600 miles, max range is 500.
        result = calculate_optimal_fuel_stops(stations, 1000)
        self.assertIn('error', result)

class APIRoutingTests(TestCase):
    """Tests for the Route Planner API endpoints."""

    def setUp(self):
        self.client = APIClient()

    @patch('route_planner.views.get_coordinates')
    @patch('route_planner.views.get_route')
    @patch('route_planner.views.get_stations_along_route')
    def test_successful_route(self, mock_stations, mock_route, mock_coords):
        """Test a successful API call with mocked external services."""
        mock_coords.side_effect = [( -118.2437, 34.0522), (-122.3321, 47.6062)]
        mock_route.return_value = ({'type': 'LineString', 'coordinates': []}, 1200.0)
        mock_stations.return_value = [
            {'name': 'Gas A', 'price': 3.5, 'distance_from_start': 400, 'address': 'Addr A', 'location': {'lat': 0, 'lng': 0}}
        ]

        response = self.client.post('/api/route/', {'start': 'LA', 'finish': 'Seattle'}, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_route_miles', response.data)
        self.assertIn('fuel_stops', response.data)

    def test_missing_parameters(self):
        """Test API returns 400 if start or finish are missing."""
        response = self.client.post('/api/route/', {'start': 'LA'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
