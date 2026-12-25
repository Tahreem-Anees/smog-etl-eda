"""LOAD: save clean data to CSV and SQLite without duplicates."""
import os       # files and folders
import sqlite3  # small database in one file

import pandas as pd  # tables

CSV_FILE = "data/daily_smog.csv"          # main output
REJECTED_FILE = "data/rejected_rows.csv"  # rows that failed validation
DB_FILE = "data/smog.db"                  # database copy


def load(daily, rejected):  # the load step
    """Add new data to the old data and save it."""
    os.makedirs("data", exist_ok=True)  # make the folder if needed
    rows_before = 0  # 0 if there is no old file

    if os.path.exists(CSV_FILE):     # the pipeline ran before
        old = pd.read_csv(CSV_FILE)  # read the old rows
        rows_before = len(old)  # count old rows
        daily = pd.concat([old, daily], ignore_index=True)  # old + new

    daily = daily.drop_duplicates(["city", "date"], keep="last")  # one row per city per day
    daily = daily.sort_values(["city", "date"])                   # put in order
    daily.to_csv(CSV_FILE, index=False)  # index=False: no extra row number column

    rejected.to_csv(REJECTED_FILE, index=False)  # save rejected rows

    connection = sqlite3.connect(DB_FILE)  # open the database
    daily.to_sql("daily_smog", connection, if_exists="replace", index=False)  # save table
    connection.close()                     # close the database

    print("Rows before:", rows_before, "| rows now:", len(daily),  # show the counts
          "| new:", len(daily) - rows_before)  # new = rows added now

    check = pd.read_csv(CSV_FILE)  # reload to prove the file works
    print("Reloaded CSV (rows, columns):", check.shape)  # (rows, columns)