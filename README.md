# Fuel Route Planner

A high-performance logistics utility built with Django and React to calculate optimal driving routes across the USA with cost-effective fuel stops.

## Features

- **Optimal Fueling Logic:** Calculates the most cost-effective fueling schedule based on real-world price data and a 500-mile vehicle range.
- **High-Performance Geospatial Engine:** Leverages **PostGIS** and `ST_LineLocatePoint` for database-level spatial projections, ensuring fast response times even for transcontinental routes.
- **Parallelized I/O:** Utilizes Python's `concurrent.futures` to parallelize geocoding requests for origin and destination, significantly reducing cold-start latency.
- **Multi-Layer Caching:** Implements granular Redis caching for geocoding results, OSRM routes, and final API responses.
- **US-Only Regional Support:** Enforces geographic constraints to support only locations within the United States.
- **Professional Dashboard:** A clean, high-utility React interface with interactive map integration and instant waypoint feedback.
- **Payload Optimization:** Uses Django GZip middleware to compress large GeoJSON responses, reducing transfer times by up to 80%.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [Node.js](https://nodejs.org/) (optional, for local frontend development)

## Backend Setup (Docker)

The backend is fully containerized with PostgreSQL/PostGIS and Redis.

1. **Build and start the services:**
   ```bash
   docker-compose up --build
   ```

The system will automatically wait for the database, apply migrations, and seed the fuel price data on the first run. The API will be available at `http://localhost:8000/api/route/`.

## API Reference

### Calculate Route
**Endpoint:** `POST /api/route/`

**Request Example:**
```json
{
  "start": "New York, NY",
  "finish": "Los Angeles, CA"
}
```

**Response Example:**
```json
{
  "route_map": {
    "coordinates": [[-74.006, 40.7128], ...],
    "type": "LineString"
  },
  "total_route_miles": 2789.54,
  "fuel_stops": [
    {
      "station": "TA TRAVEL CENTER",
      "address": "123 Main St, City, ST",
      "gallons_purchased": 45.2,
      "cost": 158.20,
      "price_per_gallon": 3.50,
      "lat": 40.123,
      "lng": -80.456
    }
  ],
  "total_money_spent": "$842.15"
}
```

## Frontend Setup

The frontend is built with React, Vite, and Tailwind CSS v4.

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm run dev
   ```

Access the application at `http://localhost:5173`.

## Technical Implementation Details

- **Database:** PostgreSQL with the PostGIS extension for advanced spatial operations.
- **Backend Framework:** Django 5.2 (Latest Stable) with Django REST Framework.
- **Hybrid Parallelization:** The geocoding phase uses thread pools to handle concurrent network requests to Nominatim, effectively halving geocoding time.
- **Spatial Optimization:** Rather than calculating distances in Python, the system uses the database to project fuel stations onto the route line (`LineLocatePoint`), ensuring O(N) complexity for filtering stops.
- **API Performance:** End-to-end latency is minimized through multi-layer caching with a 7-day TTL for frequent locations.

## Performance Benchmarking

A benchmarking script is included to measure response times:
```bash
python benchmark_api.py
```
*Current benchmarks show average response times of ~1.5s for cold requests and ~0.02s for cached hits.*
