"""Project settings. The API key comes from the .env file."""
from pydantic_settings import BaseSettings, SettingsConfigDict  # reads settings from .env


class Settings(BaseSettings):  # our settings class
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")  # which file to read
    openweather_api_key: str = ""  # filled from OPENWEATHER_API_KEY in .env


API_KEY = Settings().openweather_api_key  # the key, ready to use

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