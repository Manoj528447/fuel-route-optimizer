# Fuel Route Optimizer

## Overview

This project calculates the optimal driving route between two locations and identifies the cheapest fuel stops along the route.

## Features

* Route generation using OpenRouteService
* Fuel consumption estimation
* Fuel stop calculation
* Cheapest fuel stop selection
* Route geometry decoding using Polyline
* Route-based fuel station filtering
* Response caching
* Django REST API endpoint

## Tech Stack

* Python
* Django
* Django REST Framework
* OpenRouteService API
* SQLite
* Pandas

## Setup

### Create Virtual Environment

python -m venv venv

### Activate Environment

Windows:

venv\Scripts\activate

### Install Dependencies

pip install -r requirements.txt

### Run Migrations

python manage.py migrate

### Import Fuel Station Data

python manage.py import_fuel_data

### Run Server

python manage.py runserver

## API Endpoint

POST /api/route/

Sample Request:

{
"start": "Dallas, TX",
"finish": "New York, NY"
}

## Assumptions

* Vehicle mileage is 10 MPG.
* Fuel tank range is 500 miles.
* Cheapest stations near the route are selected.

## Notes

The implementation supports the full dataset. During testing, approximately 873 fuel stations were geocoded due OpenRouteService free-tier API quota limitations. The design supports processing all stations when sufficient API quota is available.
