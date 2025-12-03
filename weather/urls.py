from django.urls import path
from . import views

urlpatterns = [
    path("", views.city_list, name="city_list"),
    path("city/<int:city_id>/", views.city_weather, name="city_weather"),
    path("add/", views.add_city, name="add_city"),
    path('city/<int:pk>/delete/', views.city_delete, name='city_delete'),
]

