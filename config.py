"""Project settings. The API key and API URLs come from the .env file."""
from pydantic_settings import BaseSettings, SettingsConfigDict  # reads settings from .env


class Settings(BaseSettings):  # our settings class
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")  # which file to read
    openweather_api_key: str = ""  # filled from OPENWEATHER_API_KEY in .env
    air_url: str = ""             # filled from AIR_URL in .env
    wind_url: str = ""            # filled from WIND_URL in .env
    latest_url: str = ""          # filled from LATEST_URL in .env


settings = Settings()                  # read the .env file once
API_KEY = settings.openweather_api_key  # the key, ready to use
AIR_URL = settings.air_url             # past PM2.5 and NO2 (no key needed)
WIND_URL = settings.wind_url           # past wind speed (no key needed)
LATEST_URL = settings.latest_url       # latest data (needs the key)

# City name and its (latitude, longitude)
CITIES = {  # the 4 cities we study
    "Lahore": (31.5204, 74.3587),  # Punjab
    "Faisalabad": (31.4504, 73.1350),  # Punjab
    "Islamabad": (33.6844, 73.0479),  # capital
    "Karachi": (24.8607, 67.0011),  # Sindh, near the sea
}

START_DATE = "2022-09-01"  # Open-Meteo air data for Pakistan starts in Aug 2022
END_DATE = "2026-12-15"    # last day of data (same for everyone)
SMOG_LIMIT = 75            # daily PM2.5 of 75 or more = smog day
MIN_HOURS = 18             # a day needs at least 18 hours of data