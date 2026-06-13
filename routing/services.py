import os
import requests
import math
import polyline

from django.core.cache import cache
from geopy.distance import geodesic
from routing.models import FuelStation
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ORS_API_KEY")


def get_coordinates(location):

    cache_key = f"geo_{location}"

    cached = cache.get(cache_key)

    if cached:
        return cached

    url = "https://api.openrouteservice.org/geocode/search"

    headers = {
        "Authorization": API_KEY
    }

    response = requests.get(
        url,
        headers=headers,
        params={"text": location}
    )

    data = response.json()

    if "features" not in data or len(data["features"]) == 0:
        raise Exception(
            f"Geocoding failed for {location}: {data}"
        )

    coordinates = data["features"][0]["geometry"]["coordinates"]

    cache.set(
        cache_key,
        coordinates,
        timeout=60 * 60 * 24
    )

    return coordinates


def get_route(start, finish):

    cache_key = (
        f"route_{start}_{finish}"
        .replace(" ", "_")
        .replace(",", "")
    )

    cached_result = cache.get(cache_key)

    if cached_result:
        print("Returning cached result...")
        return cached_result

    start_coords = get_coordinates(start)
    finish_coords = get_coordinates(finish)

    url = "https://api.openrouteservice.org/v2/directions/driving-car"

    headers = {
        "Authorization": API_KEY,
        "Content-Type": "application/json"
    }

    body = {
        "coordinates": [
            start_coords,
            finish_coords
        ]
    }

    response = requests.post(
        url,
        headers=headers,
        json=body
    )

    route_data = response.json()

    if "routes" not in route_data:
        raise Exception(
            "Unable to generate route between supplied locations"
        )

    summary = route_data["routes"][0]["summary"]

    geometry = route_data["routes"][0]["geometry"]

    decoded_route = polyline.decode(
        geometry
    )

    route_points = decoded_route[::500]

    distance_miles = summary["distance"] * 0.000621371

    fuel_needed_gallons = distance_miles / 10

    fuel_stops_required = max(
        0,
        math.ceil(distance_miles / 500) - 1
    )

    stations_near_route = []

    all_stations = FuelStation.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False
    )
    print(
    f"Stations={all_stations.count()} "
    f"RoutePoints={len(route_points)}"
)

    for station in all_stations:

        station_point = (
            station.latitude,
            station.longitude
        )

        for route_point in route_points:

            distance = geodesic(
                station_point,
                route_point
            ).miles

            if distance <= 10:

                stations_near_route.append(
                    station
                )

                break

    if stations_near_route:

        cheapest_stations = sorted(
            stations_near_route,
            key=lambda x: x.retail_price
        )[:fuel_stops_required]

    else:

        cheapest_stations = FuelStation.objects.order_by(
            "retail_price"
        )[:fuel_stops_required]

    fuel_stops = []

    for station in cheapest_stations:

        fuel_stops.append(
            {
                "truckstop_name": station.truckstop_name,
                "city": station.city,
                "state": station.state,
                "retail_price": station.retail_price
            }
        )

    if fuel_stops:

        average_price = sum(
            stop["retail_price"]
            for stop in fuel_stops
        ) / len(fuel_stops)

    else:

        average_price = 0

    total_fuel_cost = fuel_needed_gallons * average_price

    result = {
        "distance_miles": round(distance_miles, 2),
        "duration_seconds": round(summary["duration"], 2),
        "fuel_needed_gallons": round(fuel_needed_gallons, 2),
        "fuel_stops_required": fuel_stops_required,
        "estimated_total_fuel_cost": round(total_fuel_cost, 2),

        "start_coordinates": start_coords,
        "finish_coordinates": finish_coords,

        "route_geometry": geometry,

        "fuel_stops": fuel_stops
    }

    cache.set(
        cache_key,
        result,
        timeout=60 * 60 * 24
    )

    return result