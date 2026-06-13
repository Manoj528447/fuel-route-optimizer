from django.core.management.base import BaseCommand
from routing.models import FuelStation

import pandas as pd
import requests
import os
import time
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ORS_API_KEY")


def get_coordinates(address, city, state):

    url = "https://api.openrouteservice.org/geocode/search"

    headers = {
        "Authorization": API_KEY
    }

    query = f"{address}, {city}, {state}"

    try:

        response = requests.get(
            url,
            headers=headers,
            params={"text": query},
            timeout=10
        )

        data = response.json()

        if data.get("features"):

            lon, lat = data["features"][0]["geometry"]["coordinates"]

            return lat, lon

    except Exception:
        pass

    return None, None


class Command(BaseCommand):

    help = "Import fuel station data"

    def handle(self, *args, **kwargs):

        df = pd.read_csv(
            "fuel-prices-for-be-assessment.csv"
        )

        FuelStation.objects.all().delete()

        # sort by cheapest fuel price
        df = df.sort_values(
            by="Retail Price"
        )

        stations = []

        for index, row in df.iterrows():

            latitude = None
            longitude = None

            # geocode only first 1000 stations
            if len(stations) < 1000:

                latitude, longitude = get_coordinates(
                    row["Address"],
                    row["City"],
                    row["State"]
                )
                time.sleep(0.7)

            stations.append(
                FuelStation(
                    opis_truckstop_id=row["OPIS Truckstop ID"],
                    truckstop_name=row["Truckstop Name"],
                    address=row["Address"],
                    city=row["City"],
                    state=row["State"],
                    rack_id=row["Rack ID"],
                    retail_price=row["Retail Price"],
                    latitude=latitude,
                    longitude=longitude
                )
            )

            if len(stations) % 25 == 0:
                print(
                    f"Processed {len(stations)} stations..."
                )

        FuelStation.objects.bulk_create(
            stations,
            batch_size=1000
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Imported {len(stations)} stations"
            )
        )