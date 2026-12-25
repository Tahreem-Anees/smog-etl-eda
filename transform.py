"""TRANSFORM: clean hourly data and make daily features."""
import pandas as pd  # tables

from config import SMOG_LIMIT, MIN_HOURS  # our settings


def clean(df, columns, name):  # pandas cleaning step
    """Fix data types, remove missing values and duplicates."""
    print(f"{name}: {len(df)} rows before cleaning")  # count before
    df = df.copy()  # keep the original safe

    df["time"] = pd.to_datetime(df["time"], errors="coerce")  # text -> date (bad -> empty)
    for column in columns:  # columns that hold numbers
        df[column] = pd.to_numeric(df[column], errors="coerce")  # text -> number

    df = df.dropna()  # remove rows with missing values
    print(f"  after removing missing values: {len(df)}")  # count after

    df = df.drop_duplicates(["city", "time"])  # same city and hour only once
    print(f"  after removing duplicates: {len(df)}")  # count after
    return df  # send the clean table back


def to_daily(df, columns):  # hourly -> daily
    """Change hourly rows into one row per city per day."""
    df = df.copy()  # work on a copy
    df["date"] = df["time"].dt.normalize()  # keep the date, remove the hour

    groups = df.groupby(["city", "date"])  # one group = one city on one day
    daily = groups[columns].mean()         # average of the day
    hours = groups.size()                  # how many hours the day has
    daily = daily[hours >= MIN_HOURS]      # drop days with too few hours
    return daily.reset_index()             # city and date become columns again


def get_season(month):  # used for the season column
    """Month number -> season name."""
    if month in [12, 1, 2]:  # December to February
        return "Winter"  # cold months
    elif month in [3, 4]:  # March, April
        return "Spring"  # mild months
    elif month in [5, 6]:  # May, June
        return "Summer"  # hot months
    elif month in [7, 8, 9]:  # July to September
        return "Monsoon"  # rainy months
    else:
        return "Post-monsoon"  # October and November


def transform(air, wind):  # the main transform step
    """Join both datasets and create the features and target."""
    air_daily = to_daily(air, ["pm2_5", "no2"])  # daily pollution
    wind_daily = to_daily(wind, ["wind_speed"])  # daily wind
    both = air_daily.merge(wind_daily, on=["city", "date"])  # join by city and date
    print("Daily rows after join:", len(both))  # show the count

    city_tables = []  # one finished table per city
    for city in both["city"].unique():  # work on one city at a time
        one = both[both["city"] == city].set_index("date")  # rows of this city, dates as index
        one = one.asfreq("D")           # add missing dates as empty rows
        one["city"] = city  # fill city name in new rows
        one["pm2_5_7day"] = one["pm2_5"].rolling(7, min_periods=5).mean()  # last 7 days
        one["tomorrow_pm2_5"] = one["pm2_5"].shift(-1)                     # next day value
        city_tables.append(one.reset_index())  # keep this city table

    daily = pd.concat(city_tables, ignore_index=True)  # all cities together
    daily = daily.dropna().copy()                      # remove incomplete days

    daily["season"] = daily["date"].dt.month.apply(get_season)  # add the season column
    daily["smog_today"] = (daily["pm2_5"] >= SMOG_LIMIT).astype(int)              # 1 or 0
    daily["smog_tomorrow"] = (daily["tomorrow_pm2_5"] >= SMOG_LIMIT).astype(int)  # TARGET
    daily["date"] = daily["date"].dt.strftime("%Y-%m-%d")  # date as text
    daily = daily.round(2)                                 # 2 decimal places
    print("Final daily rows:", len(daily))  # show the count
    return daily  # send the final table back