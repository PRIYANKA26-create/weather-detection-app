
import os
import requests
from dotenv import load_dotenv

load_dotenv()

import streamlit as st
import os

API_KEY = st.secrets.get(
    "OPENWEATHER_API_KEY",
    os.getenv("OPENWEATHER_API_KEY", "")
)

BASE_URL = "https://api.openweathermap.org/data/2.5"


def get_current_weather(city):
    if not API_KEY:
        raise ValueError("API key not configured")

    response = requests.get(
        f"{BASE_URL}/weather",
        params={
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        },
        timeout=15
    )

    response.raise_for_status()
    return response.json()


def get_forecast(city):
    if not API_KEY:
        raise ValueError("API key not configured")

    response = requests.get(
        f"{BASE_URL}/forecast",
        params={
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        },
        timeout=15
    )

    response.raise_for_status()
    return response.json()

def get_weather_by_coordinates(lat, lon):
    if not API_KEY:
        raise ValueError("API key not configured")

    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(
        f"{BASE_URL}/weather",
        params=params,
        timeout=15
    )

    response.raise_for_status()
    return response.json()


def get_forecast_by_coordinates(lat, lon):
    if not API_KEY:
        raise ValueError("API key not configured")

    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(
        f"{BASE_URL}/forecast",
        params=params,
        timeout=15
    )

    response.raise_for_status()
    return response.json()
