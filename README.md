# Smog Days in Pakistani Cities (ETL + EDA)

## Problem
Smog harms health. We study smog days in Lahore, Faisalabad, Islamabad and Karachi,
and prepare data that can later be used to tell if tomorrow will be a smog day.
(This project does not predict yet.)

## Data
- Open-Meteo Air Quality API: past hourly PM2.5 and NO2 (CAMS model, about 45 km, not street sensors)
- Open-Meteo Archive API: past hourly wind speed (km/h)
- OpenWeather Air Pollution API (key in `.env`): latest 48 hours, shown separately
- 2022-09-01 to 2026-12-15, joined by city and date

OpenWeather was planned for past data, but it returned 504 errors for old dates, so we changed the source.

## Features and target
Today's PM2.5, 7 day average PM2.5, today's NO2, today's wind speed, season.
Target `smog_tomorrow` = 1 if tomorrow's average PM2.5 is 75 µg/m³ or more.

## Pipeline
extract.py → pandas cleaning (transform.py) → validate.py (Pydantic) → daily features (transform.py) → load.py (CSV + SQLite, no duplicates)

The API key is read from `.env` with pydantic-settings.

## Run
1. `python -m venv venv` and activate it
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your OpenWeather key
4. `python run_pipeline.py`, then `python eda.py`, then `streamlit run app.py`

## Findings
1. Season: Winter has the highest share of smog days, 39.3% (590 smog days).
2. City: Faisalabad has the highest share of smog days, 34.1% (533 smog days).
3. Years: 2022: 30.5%, 2023: 14.7%, 2024: 16.5%, 2025: 16.6%, 2026: 19.7%. 2022 and 2026 are not complete years, so they should not be compared directly.
4. Wind: Smog is less common on windy days. Low wind: 35.8%, medium wind: 13.7%, high wind: 4.1%.
5. Today vs tomorrow: Today's and tomorrow's PM2.5 are strongly related (r = 0.91).

## Limits
Model-based data, days with fewer than 18 hours of data are skipped, correlation is not cause.

## Links
Live app: PASTE LINK

## Team
Tahreem (setup, extract, dashboard), Fatima (validation, pipeline),
Sehrish (transform, load), Noor (EDA, README)