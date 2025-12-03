import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from .models import City, ActivityLog
from .forms import CityForm
from django.utils.dateparse import parse_datetime
from datetime import datetime
from collections import defaultdict
import pytz

API_KEY = "408908f1e4d83e66b99063de7b2a6346"
BASE_URL = "https://api.openweathermap.org/data/2.5/"

# Конвертация гПа -> мм рт. ст.
def hpa_to_mmhg(hpa):
    try:
        return round(hpa * 0.750062, 1)
    except Exception:
        return hpa

def city_list(request):
    """Список всех городов + строка поиска."""
    query = request.GET.get("q")

    if query:
        cities = City.objects.filter(name__icontains=query)
    else:
        cities = City.objects.all()

    # Показываем последние 50 логов (необязательно, можно убрать/изменить)
    logs = ActivityLog.objects.all()[:50]

    return render(request, "weather/city_list.html", {"cities": cities, "logs": logs})


def city_weather(request, city_id):
    city = get_object_or_404(City, id=city_id)

    # лог: просмотр погоды
    ActivityLog.objects.create(action='view_weather', city=city, message=f"Просмотр погоды для {city}")

    # используем геокодинг по названию и необязательной стране
    city_query = city.name
    if city.country:
        city_query = f"{city.name},{city.country}"

    geo_url = "http://api.openweathermap.org/geo/1.0/direct"
    geo_params = {"q": city_query, "limit": 1, "appid": API_KEY}

    try:
        geo_resp = requests.get(geo_url, params=geo_params, timeout=7)
        geo_resp.raise_for_status()
        geo_data = geo_resp.json()
    except requests.RequestException:
        return render(request, "weather/error.html", {
            "message": f"Ошибка запроса к API для города '{city.name}'"
        })

    if not geo_data:
        return render(request, "weather/error.html", {
            "message": f"API не вернул координаты для города '{city.name}'"
        })

    lat = geo_data[0].get("lat")
    lon = geo_data[0].get("lon")

    if lat is None or lon is None:
        return render(request, "weather/error.html", {
            "message": f"Не удалось получить координаты города '{city.name}'"
        })

    # Берём 5-дневный forecast (3-часовые шаги)
    weather_url = BASE_URL + "forecast"
    weather_params = {"lat": lat, "lon": lon, "units": "metric", "appid": API_KEY, "lang": "ru"}

    try:
        weather_resp = requests.get(weather_url, params=weather_params, timeout=7)
        weather_resp.raise_for_status()
        weather_data = weather_resp.json()
    except requests.RequestException:
        return render(request, "weather/error.html", {"message": "Ошибка получения данных погоды"})

    if "list" not in weather_data or len(weather_data["list"]) == 0:
        return render(request, "weather/error.html", {"message": "Ошибка получения данных погоды (пустой список)"})

    forecast_list = weather_data["list"]

    # Преобразуем dt_txt в datetime (с timezone UTC) — чтобы шаблон Django мог корректно форматировать время
    hourly = []
    # Ок, возьмём ближайшие 8 периодов (~24 часа)
    for hour_data in forecast_list[:8]:
        dt = hour_data.get("dt_txt")
        # Парсим строку вида "2025-01-24 12:00:00" в datetime
        dt_obj = parse_datetime(dt)
        if dt_obj is None:
            # как запасной вариант: иногда dt приходит как int timestamp
            try:
                dt_obj = datetime.utcfromtimestamp(hour_data.get("dt")).replace(tzinfo=pytz.UTC)
            except Exception:
                dt_obj = None
        hourly.append({
            "dt": dt_obj,
            "temp": hour_data["main"]["temp"],
            "weather": hour_data.get("weather", []),
            "pressure_hpa": hour_data["main"].get("pressure"),
            "pressure_mmhg": hpa_to_mmhg(hour_data["main"].get("pressure")),
            "humidity": hour_data["main"].get("humidity"),
            "wind_speed": hour_data.get("wind", {}).get("speed"),
        })

    # Текущие данные: возьмём первый элемент списка (ближайший прогноз)
    current_data = forecast_list[0]
    current_dt = parse_datetime(current_data.get("dt_txt"))
    current = {
        "dt": current_dt,
        "temp": current_data["main"]["temp"],
        "feels_like": current_data["main"]["feels_like"],
        "pressure_hpa": current_data["main"]["pressure"],
        "pressure_mmhg": hpa_to_mmhg(current_data["main"]["pressure"]),
        "humidity": current_data["main"]["humidity"],
        "wind_speed": current_data["wind"]["speed"],
        "weather": current_data.get("weather", []),
    }

    # Прогноз на 5 дней: сгруппируем по дате и возьмём ближайший момент к 12:00 (или первый)
    days = defaultdict(list)
    for item in forecast_list:
        dt_obj = parse_datetime(item.get("dt_txt"))
        if dt_obj is None:
            try:
                dt_obj = datetime.utcfromtimestamp(item.get("dt")).replace(tzinfo=pytz.UTC)
            except Exception:
                continue
        day_key = dt_obj.date()
        days[day_key].append((dt_obj, item))

    daily = []
    # сортируем по дате (ключи)
    for day in sorted(days.keys())[:5]:  # первые 5 дней
        entries = days[day]
        # ищем запись с временем 12:00 если есть
        pick = None
        for dt_obj, item in entries:
            if dt_obj.hour == 12:
                pick = (dt_obj, item)
                break
        if pick is None:
            # если нет 12:00 — возьмём элемент середины дня (или первый)
            pick = entries[len(entries)//2]
        dt_obj, day_item = pick
        temp_day = day_item['main']['temp']
        # ночной температуру оценим как min температуры для этого дня (лучше чем -3)
        temps = [e[1]['main']['temp'] for e in entries]
        temp_night = min(temps) if temps else temp_day
        daily.append({
            "dt": dt_obj,
            "temp": {"day": temp_day, "night": temp_night},
            "weather": day_item.get("weather", []),
            "pressure_hpa": day_item['main'].get('pressure'),
            "pressure_mmhg": hpa_to_mmhg(day_item['main'].get('pressure')),
        })

    return render(request, "weather/city_detail.html", {
        "city": city,
        "current": current,
        "hourly": hourly,
        "daily": daily,
    })


def add_city(request):
    """Добавление нового города вручную через форму с выбором страны."""
    if request.method == "POST":
        form = CityForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            country = form.cleaned_data.get('country') or None

            # Если country пустая строка — приводим к None
            if country == "":
                country = None

            city, created = City.objects.get_or_create(name=name, country=country)
            if created:
                ActivityLog.objects.create(action='add_city', city=city, message=f"Добавлен город {city}")
            else:
                ActivityLog.objects.create(action='other', city=city, message=f"Город уже существует: {city}")
            return redirect("city_list")
    else:
        form = CityForm()

    return render(request, "weather/add_city.html", {"form": form})


def city_delete(request, pk):
    city = get_object_or_404(City, pk=pk)
    ActivityLog.objects.create(action='delete_city', city=city, message=f"Удалён город {city}")
    city.delete()
    return redirect('city_list')
