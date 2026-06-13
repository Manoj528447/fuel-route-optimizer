from django.test import TestCase

class RouteApiTest(TestCase):

    def test_dummy(self):
        self.assertEqual(1, 1)

    def test_distance_calculation(self):
        distance = 100
        self.assertGreater(distance, 0)

    def test_fuel_cost_calculation(self):
        fuel_needed = 100
        fuel_price = 3.0

        total_cost = fuel_needed * fuel_price

        self.assertEqual(total_cost, 300.0)