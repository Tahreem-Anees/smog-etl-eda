"""EXTRACT: download hourly data from two APIs."""
import os    # to make folders
import time  # to wait before trying again

import pandas as pd  # tables
import requests      # API calls

from config import API_KEY, CITIES, START_DATE, END_DATE  # our settings

AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"             # past PM2.5, NO2
WIND_URL = "https://archive-api.open-meteo.com/v1/archive"                    # past wind speed
LATEST_URL = "https://api.openweathermap.org/data/2.5/air_pollution/history"  # needs API key
TIMEZONE = "Asia/Karachi"  # Pakistan time


def get_json(url, params):  # url = API address, params = settings sent with it
    """Call the API. Try 3 times if the problem is temporary."""
    for attempt in range(1, 4):  # attempt 1, 2, 3
        try:
            response = requests.get(url, params=params, timeout=60)  # send the request
        except requests.RequestException:  # no internet or too slow
            print("Network problem, try", attempt)  # tell the user
            time.sleep(5)  # wait 5 seconds
            continue       # go to the next attempt

        code = response.status_code  # number that tells what happened
        if code == 200:              # 200 = success
            return response.json()   # give back the data
        elif code == 429:            # 429 = too many requests
            print("429 Too Many Requests, waiting 60 seconds")  # tell the user
            time.sleep(60)  # wait, then try again
        elif code >= 500:            # 500, 502, 503 = server problem
            print(code, "Server Error, waiting 5 seconds")  # tell the user
            time.sleep(5)  # wait, then try again
        else:                        # 400 = wrong parameter, 401 = wrong key
            raise SystemExit(f"Error {code}: check the parameters and the key in .env")  # stop the program with a message

    raise SystemExit("API failed 3 times. Run again later.")  # all attempts failed


def fetch_air(city, lat, lon):  # gets past pollution data
    """Past hourly PM2.5 and NO2 for one city, one request for each year."""
    tables = []  # one table for each year
    first_year = int(START_DATE[:4])  # 2022
    last_year = int(END_DATE[:4])     # 2026

    for year in range(first_year, last_year + 1):  # go year by year
        start_date = max(f"{year}-01-01", START_DATE)  # not before our first day
        end_date = min(f"{year}-12-31", END_DATE)      # not after our last day
        params = {  # query parameters sent with the URL
            "latitude": lat,  # city position (north)
            "longitude": lon,  # city position (east)
            "start_date": start_date,  # first day wanted
            "end_date": end_date,  # last day wanted
            "hourly": "pm2_5,nitrogen_dioxide",  # the columns we want
            "timezone": TIMEZONE,  # give times in Pakistan time
        }
        data = get_json(AIR_URL, params)  # call the API
        tables.append(pd.DataFrame({      # build the table for this year
            "city": city,  # city name
            "time": data["hourly"]["time"],  # date and hour
            "pm2_5": data["hourly"]["pm2_5"],           # fine dust
            "no2": data["hourly"]["nitrogen_dioxide"],  # traffic gas
        }))  # table added to the list

    return pd.concat(tables, ignore_index=True)  # join all years


def fetch_latest(city, lat, lon):  # gets the newest data
    """Last 48 hours from OpenWeather. Old dates give error 504, recent ones work."""
    now = int(time.time())  # current Unix time in seconds
    params = {  # query parameters
        "lat": lat,  # city position (north)
        "lon": lon,  # city position (east)
        "start": now - 48 * 60 * 60,  # 48 hours ago
        "end": now,  # end = now
        "appid": API_KEY,             # our secret key from .env
    }
    data = get_json(LATEST_URL, params)  # call the API

    rows = []  # empty list for hourly rows
    for item in data["list"]:  # each item is one hour
        utc_time = pd.to_datetime(item["dt"], unit="s", utc=True)  # seconds -> date
        local_time = utc_time.tz_convert(TIMEZONE)                 # UTC -> Pakistan
        rows.append({  # add one hour to the list
            "city": city,  # city name
            "time": local_time.strftime("%Y-%m-%d %H:%M"),  # date and hour
            "pm2_5": item["components"].get("pm2_5"),  # fine dust
            "no2": item["components"].get("no2"),  # traffic gas
        })
    return pd.DataFrame(rows)  # list -> table


def fetch_wind(city, lat, lon):  # gets past wind data
    """Hourly wind speed for one city. This API needs no key."""
    params = {  # query parameters
        "latitude": lat,  # city position (north)
        "longitude": lon,  # city position (east)
        "start_date": START_DATE,  # first day wanted
        "end_date": END_DATE,  # last day wanted
        "hourly": "wind_speed_10m",  # wind speed at 10 meters (km/h)
        "timezone": TIMEZONE,  # Pakistan time
    }
    data = get_json(WIND_URL, params)  # call the API
    return pd.DataFrame({              # build the table
        "city": city,  # city name
        "time": data["hourly"]["time"],  # date and hour
        "wind_speed": data["hourly"]["wind_speed_10m"],  # wind speed values
    })


def extract():  # the main extract step
    """Download both datasets for all cities."""
    if API_KEY in ("", "paste_your_key_here"):  # key is missing
        raise SystemExit("No API key. Add it to the .env file.")  # stop with a message

    air_tables = []   # one table for each city
    wind_tables = []  # one wind table for each city

    latest_tables = []  # recent OpenWeather data

    for city, (lat, lon) in CITIES.items():  # go city by city
        print("Downloading", city)  # show progress
        air_tables.append(fetch_air(city, lat, lon))  # past pollution
        wind_tables.append(fetch_wind(city, lat, lon))  # past wind
        try:
            latest_tables.append(fetch_latest(city, lat, lon))  # newest data (uses the key)
        except SystemExit as error:  # do not stop the pipeline if only this fails
            print("OpenWeather latest data skipped:", error)  # show the reason

    air = pd.concat(air_tables, ignore_index=True)    # join all cities
    wind = pd.concat(wind_tables, ignore_index=True)  # join all cities

    os.makedirs("data", exist_ok=True)           # make the data folder
    air.to_csv("data/raw_air.csv", index=False)  # save raw data
    wind.to_csv("data/raw_wind.csv", index=False)  # save raw wind data
    if latest_tables:  # save only if OpenWeather answered
        latest = pd.concat(latest_tables, ignore_index=True)  # join all cities
        latest.to_csv("data/latest_openweather.csv", index=False)  # save latest data
        print("Latest OpenWeather rows:", len(latest))  # show how many rows
    print("Extracted", len(air), "air rows and", len(wind), "wind rows")  # show how many rows
    return air, wind  # send both tables back


if __name__ == "__main__":  # runs only for: python extract.py
    extract()  # start the download