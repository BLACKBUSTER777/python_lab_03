from django.test import TestCase
from weather.models import City, ActivityLog

class CityModelTest(TestCase):
    def test_create_city(self):
        city = City.objects.create(name="Moscow", country="RU")
        self.assertEqual(str(city), "Moscow (RU)")

class ActivityLogModelTest(TestCase):
    def test_create_log(self):
        city = City.objects.create(name="Berlin", country="DE")
        log = ActivityLog.objects.create(action="ADD_CITY", city=city)

        self.assertEqual(log.city.name, "Berlin")
        self.assertEqual(log.action, "ADD_CITY")
        self.assertIsNotNone(log.created_at)
