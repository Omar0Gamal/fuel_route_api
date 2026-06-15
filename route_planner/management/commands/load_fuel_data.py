import csv
import random
from django.core.management.base import BaseCommand
from django.contrib.gis.geos import Point
from route_planner.models import FuelStation

class Command(BaseCommand):
    help = 'Loads fuel station data from CSV with mock coordinates'

    def handle(self, *args, **kwargs):
        # --- ADD THIS CHECK ---
        if FuelStation.objects.exists():
            self.stdout.write(self.style.WARNING('Database is already seeded. Skipping.'))
            return
        # ----------------------

        file_path = 'fuel-prices-with-coordinates.csv'
        stations = []
        
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                if not row.get('latitude') or not row.get('longitude'):
                    continue
                
                stations.append(FuelStation(
                    opis_id=row['OPIS Truckstop ID'],
                    name=row['Truckstop Name'],
                    address=row['Address'],
                    city=row['City'],
                    state=row['State'],
                    price=float(row['Retail Price']),
                    location=Point(float(row['longitude']), float(row['latitude']), srid=4326)
                ))
                
                if len(stations) > 5000:
                    FuelStation.objects.bulk_create(stations, ignore_conflicts=True)
                    stations = []
                    
        if stations:
            FuelStation.objects.bulk_create(stations, ignore_conflicts=True)

        self.stdout.write(self.style.SUCCESS('Successfully loaded fuel data into PostGIS'))