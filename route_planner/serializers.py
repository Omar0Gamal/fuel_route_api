from rest_framework import serializers

class RouteRequestSerializer(serializers.Serializer):
    """Serializer for the route calculation request."""
    start = serializers.CharField(
        required=True, 
        help_text="Starting location name or address."
    )
    finish = serializers.CharField(
        required=True, 
        help_text="Destination location name or address."
    )

class FuelStopSerializer(serializers.Serializer):
    """Serializer for an individual fuel stop."""
    station = serializers.CharField()
    address = serializers.CharField()
    gallons_purchased = serializers.FloatField()
    cost = serializers.FloatField()
    price_per_gallon = serializers.FloatField()
    lat = serializers.FloatField(required=False, allow_null=True)
    lng = serializers.FloatField(required=False, allow_null=True)

class RouteResponseSerializer(serializers.Serializer):
    """Serializer for the route calculation response."""
    route_map = serializers.DictField(
        help_text="GeoJSON geometry of the route."
    )
    total_route_miles = serializers.FloatField()
    fuel_stops = FuelStopSerializer(many=True)
    total_money_spent = serializers.CharField()
    message = serializers.CharField(required=False)
