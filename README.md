# WeatherWebApp

Небольшое погодное приложение на Django.  
Содержит: список городов, прогнозы на несколько дней, форму добавления, лог действий.


## Что делает приложение
- Отображает таблицу записей погоды (дата, температура, состояние).
- Форма добавления новой записи.
- Серверный график активности (количество записей по дате) — выводится как PNG.
- Лог активности (`weather_app.log`) показывается в отдельном блоке.
- Собственные исключения и сервисный слой.
- SQLite используется как база данных.

## Требования
- Python 3.10+
- Виртуальное окружение и зависимости из `requirements.txt`

## Сборка
```bash
cd web
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows
pip install -r requirements.txt

```

## Запуск
```bash
python manage.py migrate
python manage.py makemigrations weather
python manage.py runserver
```


## работа с Docker
```bash
docker build --platform linux/amd64 -t weather-app .

docker run --rm -it ^
  -p 8000:8000 ^
  -v "%cd%:/app" ^
  -v "%cd%/data:/app/data" ^
  weather-app
```

## Тесты

```bash
python manage.py test
```

