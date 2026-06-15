from django.urls import path
from .views import RoutePlannerAPIView

urlpatterns = [
    path('api/route/', RoutePlannerAPIView.as_view(), name='calculate_route'),
]