from django.contrib.gis.db import models

class FuelStation(models.Model):
    """Represents a geographic fuel station with pricing information."""
    
    opis_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=50)
    price = models.FloatField()
    location = models.PointField(null=True, blank=True, srid=4326)

    def __str__(self):
        return f"{self.name} - ${self.price}"