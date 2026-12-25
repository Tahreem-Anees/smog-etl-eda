# Smog Days in Pakistani Cities (ETL + EDA)

## Problem
Smog is a serious health problem. We study smog days in Lahore, Faisalabad,
Islamabad and Karachi, and prepare a clean dataset that can later be used to study
whether tomorrow will be a smog day. This project does not make predictions.

## Data sources
| Source | What we take | API key |
|---|---|---|
| Open-Meteo Air Quality API | past hourly PM2.5 and NO2 | no |
| Open-Meteo Archive API | past hourly wind speed (km/h) | no |
| OpenWeather Air Pollution API | latest 48 hours, shown separately | yes, in .env |

Period: 2022-09-01 to 2026-12-15. OpenWeather was first planned for past data,
but it returned 504 errors for old dates, so we changed the source.

## Features and target
- Features: today's PM2.5, average PM2.5 of the last 7 days (including today),
  today's NO2, today's wind speed, season
- Target `smog_tomorrow`: 1 if tomorrow's average PM2.5 is 75 µg/m³ or more, else 0

## Pipeline
1. **Extract** (extract.py): API calls with status code handling (429 and 5xx are retried)
2. **Clean** (transform.py): data types, missing values, duplicates with pandas
3. **Validate** (validate.py): Pydantic range checks, rejected rows are saved
4. **Transform** (transform.py): daily averages, join by city and date, features
5. **Load** (load.py): CSV and a SQLite copy, a rerun adds no duplicates

## Results of our pipeline run
| Step | Result |
|---|---|
| Extract | 150,432 hourly air rows and 150,432 hourly wind rows |
| Clean | 0 missing values and 0 duplicates found |
| Validate | 1 row rejected |
| Load | 6,248 daily rows |

## Project files
| File | Purpose |
|---|---|
| config.py | settings, reads the key with pydantic-settings |
| run_pipeline.py | runs the full ETL |
| eda.py | answers the 5 questions and saves charts in plots/ |
| app.py | Streamlit dashboard: Pipeline, EDA, Clean data, Data quality |

## How to run

```
python -m venv venv
venv\Scripts\activate          (Mac: source venv/bin/activate)
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`, add your OpenWeather key, then:

```
python run_pipeline.py
python eda.py
python -m streamlit run app.py
```

## Findings
Based on 6,248 daily rows (5 September 2022 to 14 December 2026). About 18% of them are smog days.

1. **Season:** Winter has the highest share of smog days: 39.3% (590 days).
2. **City:** Faisalabad has the highest share: 34.1% (533 days).
3. **Years:** 2023: 14.7%, 2024: 16.5%, 2025: 16.6%. There is a small rise from 2023 to 2024,
   then it stays almost the same. 2022 (30.5%) has only September to December, the smog months,
   so it cannot be compared. 2026 (19.7%) ends on 14 December, so it is also not a full year.
4. **Wind:** Smog days are 35.8% with low wind, 13.7% with medium wind and 4.1% with high wind.
   Windy days had much less smog, but season and city can also affect this.
5. **Today and tomorrow:** Today's and tomorrow's PM2.5 are strongly related (r = 0.91).

## Limits
- The data comes from models (about 45 km grid), not from street sensors.
- Days with less than 18 hours of data are skipped.
- 2022 and 2026 are not full years.
- A correlation does not show a cause.

## Links
Live app: https://smog-etl-eda-u3h3uuzvjwlszyzn4u4kw8.streamlit.app/

## Team
| Member | Work |
|---|---|
| Tahreem | setup, extract, full pipeline run, dashboard, deployment |
| Fatima | Pydantic validation |
| Sehrish | transform and load |
| Noor | EDA and README |