import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from advisory import generate_farm_report
from auth import router as auth_router
from predict_crop import predict_crop
from predict_fertilizer import predict_fertilizer
from soil_health import calculate_soil_health

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / 'static'

load_dotenv(BASE_DIR / ".env")

API_BASE = os.getenv("API_BASE", "/api").rstrip("/") or "/api"
BASE_LINK = os.getenv("BASE_LINK", "http://127.0.0.1:8000")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

class PredictRequest(BaseModel):
    N: float
    P: float
    K: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float


class WeatherRequest(BaseModel):
    location: str


class CropResponse(BaseModel):
    crop: str


class FertilizerResponse(BaseModel):
    fertilizer_quantity: float


class SoilHealthResponse(BaseModel):
    score: int
    label: str


class WeatherResponse(BaseModel):
    city: str
    temperature: float
    humidity: float
    rainfall: float
    description: str
    icon: str
    wind_speed: float
    pressure: int


app = FastAPI(title='AI Service')
app.include_router(auth_router, prefix=API_BASE)
app.mount('/static', StaticFiles(directory=STATIC_DIR), name='static')


@app.get('/', response_class=HTMLResponse)
def homepage():
    index_file = STATIC_DIR / 'index.html'
    if not index_file.exists():
        raise HTTPException(status_code=404, detail='Static homepage not found')
    return FileResponse(index_file)


@app.get(f'{API_BASE}/config')
def config():
    return {'apiBase': API_BASE, 'baseLink': BASE_LINK}


@app.post(f'{API_BASE}/weather', response_model=WeatherResponse)
def weather_endpoint(payload: WeatherRequest):
    location = (payload.location or '').strip()
    if not location:
        raise HTTPException(status_code=400, detail='Location is required')

    geocode_url = (
        'https://api.openweathermap.org/geo/1.0/direct?'
        f'q={urllib.parse.quote(location)}&limit=1&appid={OPENWEATHER_API_KEY}'
    )

    try:
        with urllib.request.urlopen(geocode_url, timeout=10) as response:
            geocode_data = json.load(response)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f'Unable to resolve location: {exc}') from exc

    if not geocode_data:
        raise HTTPException(status_code=404, detail='Location not found')

    first_match = geocode_data[0]
    lat = first_match.get('lat')
    lon = first_match.get('lon')
    city_name = first_match.get('name', location)

    weather_url = (
        'https://api.openweathermap.org/data/2.5/weather?'
        f'lat={lat}&lon={lon}&units=metric&appid={OPENWEATHER_API_KEY}'
    )

    try:
        with urllib.request.urlopen(weather_url, timeout=10) as response:
            weather_data = json.load(response)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f'Unable to fetch weather data: {exc}') from exc

    main_info = weather_data.get('main', {})
    weather_info = weather_data.get('weather', [{}])[0]
    rain_info = weather_data.get('rain', {})
    rainfall = rain_info.get('1h') or rain_info.get('3h') or 0.0

    return {
        'city': city_name,
        'temperature': round(main_info.get('temp', 0), 1),
        'humidity': int(main_info.get('humidity', 0)),
        'rainfall': round(float(rainfall), 1),
        'description': weather_info.get('description', 'Clear').title(),
        'icon': weather_info.get('icon', '01d'),
        'wind_speed': round(weather_data.get('wind', {}).get('speed', 0), 1),
        'pressure': int(main_info.get('pressure', 0)),
    }


@app.post(f'{API_BASE}/predict-crop', response_model=CropResponse)
def predict_crop_endpoint(payload: PredictRequest):
    return predict_crop(payload.dict())


@app.post(f'{API_BASE}/predict-fertilizer', response_model=FertilizerResponse)
def predict_fertilizer_endpoint(payload: PredictRequest):
    return predict_fertilizer(payload.dict())


@app.post(f'{API_BASE}/calculate-soil-health', response_model=SoilHealthResponse)
def calculate_soil_health_endpoint(payload: PredictRequest):
    return calculate_soil_health(payload.dict())


@app.post(f'{API_BASE}/farm-report')
def farm_report_endpoint(payload: PredictRequest):
    return generate_farm_report(payload.dict())


if __name__ == '__main__':
    uvicorn.run('app:app', host='0.0.0.0', port=8000, reload=False)
