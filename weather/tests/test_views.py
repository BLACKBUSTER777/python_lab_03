from django.test import TestCase
from django.urls import reverse
from weather.models import City

class ViewsTest(TestCase):
    def test_add_city_view(self):
        response = self.client.post(reverse("add_city"), {
            "name": "Paris",
            "country": ""     # пустая строка => country=None — это нормально
        })

        # Должен быть redirect → 302
        self.assertEqual(response.status_code, 302)

        # В базе должен появиться город
        self.assertEqual(City.objects.count(), 1)
        self.assertEqual(City.objects.first().name, "Paris")

    def test_city_list_view(self):
        City.objects.create(name="Madrid")
        response = self.client.get(reverse("city_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Madrid")


