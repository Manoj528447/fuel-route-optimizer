# Submission Notes

## Overview

This project implements a Fuel Route Optimizer API using Django and Django REST Framework. The API accepts a start location and destination, generates a driving route using OpenRouteService, estimates fuel consumption and cost, and identifies low-cost fuel stations along the route.

## Implemented Features

### Route Generation

* Integrated OpenRouteService Directions API.
* Generates driving routes between origin and destination.
* Returns route geometry in API response.

### Fuel Cost Calculation

* Assumes vehicle mileage of 10 MPG.
* Calculates fuel required for the trip.
* Calculates estimated total fuel cost based on selected fuel stops.

### Fuel Stop Calculation

* Assumes a vehicle fuel range of 500 miles.
* Calculates the number of required fuel stops using trip distance.

### Fuel Station Database

* Imported fuel station data from the provided CSV file.
* Stored station information in SQLite.
* Includes truck stop name, address, city, state, retail fuel price, latitude, and longitude.

### Geocoding

* Implemented station geocoding during data import.
* Coordinates are stored in the database to avoid repeated geocoding during route requests.

### Route-Based Fuel Station Selection

* Route geometry is decoded using Polyline.
* Fuel stations are filtered based on proximity to the route.
* Nearby stations are sorted by fuel price and the lowest-cost stations are selected.

### Performance Optimizations

* Implemented caching for geocoding results.
* Implemented caching for route responses.
* Sampled route geometry points to improve route processing performance.

### Testing

* Added Django test structure.
* Verified application functionality using Django test framework and Postman.

## Assumptions

* Vehicle mileage: 10 MPG
* Vehicle fuel range: 500 miles
* Fuel stop recommendations are based on available geocoded station data.

## Known Limitations

OpenRouteService free-tier API quotas limited the number of fuel stations that could be geocoded during development and testing. Approximately 873 stations were successfully geocoded and used for route-based fuel stop selection. The implementation is designed to support geocoding and processing the complete station dataset when sufficient API quota is available.

The current route optimization logic identifies fuel stations near the generated route and selects the lowest-cost candidate stations based on fuel price. To improve performance, route geometry points are sampled during route analysis.

Requirements related to route-based fuel stop optimization are implemented using a simplified route-aware approach. The current solution:

* Decodes route geometry from OpenRouteService.
* Identifies fuel stations located near the route.
* Selects the lowest-cost fuel stations from nearby candidates.
* Calculates required fuel stops based on a 500-mile vehicle range.

A future enhancement could implement a fully progressive segment-by-segment refueling strategy that continuously evaluates reachable stations along the route and selects the optimal refueling point at each stage of the journey.

## Running the Project

Install dependencies:

pip install -r requirements.txt

Apply migrations:

python manage.py migrate

Import fuel station data:

python manage.py import_fuel_data

Run the application:

python manage.py runserver

Run tests:

python manage.py test
