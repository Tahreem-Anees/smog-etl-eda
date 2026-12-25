"""Run the full ETL: extract, clean, validate, transform, load."""
import pandas as pd  # tables

from extract import extract                     # step 1
from transform import clean, transform          # steps 2 and 4
from validate import validate, AirRow, WindRow  # step 3
from load import load                           # step 5


def main():  # all steps in order
    summary = []  # one line for each step, shown in the dashboard

    air, wind = extract()  # download from the APIs
    summary.append({"step": "1. Extract", "result": f"air {len(air)} rows, wind {len(wind)} rows"})  # note for dashboard

    air = clean(air, ["pm2_5", "no2"], "air")   # pandas cleaning
    wind = clean(wind, ["wind_speed"], "wind")  # clean wind too
    summary.append({"step": "2. Clean (pandas)", "result": f"air {len(air)} rows, wind {len(wind)} rows"})  # note for dashboard

    air, bad_air = validate(air, AirRow, "air")        # Pydantic check
    wind, bad_wind = validate(wind, WindRow, "wind")  # check wind too
    rejected = pd.concat([bad_air, bad_wind], ignore_index=True)  # all bad rows
    summary.append({"step": "3. Validate (Pydantic)",  # note for dashboard
                    "result": f"{len(air) + len(wind)} valid, {len(rejected)} rejected"})  # how many passed and failed

    daily = transform(air, wind)  # daily features and target
    summary.append({"step": "4. Transform", "result": f"{len(daily)} daily rows"})  # note for dashboard

    if rejected.empty:  # nothing rejected: still save the column names
        rejected = pd.DataFrame(columns=["city", "time", "source", "reason"])  # empty table
    load(daily, rejected)  # save the files
    saved = len(pd.read_csv("data/daily_smog.csv"))  # rows now in the CSV
    summary.append({"step": "5. Load (CSV)", "result": f"{saved} rows saved, no duplicates"})  # note for dashboard

    pd.DataFrame(summary).to_csv("data/pipeline_summary.csv", index=False)  # save for the app
    print("Pipeline finished")  # all done


if __name__ == "__main__":  # runs only for: python run_pipeline.py
    main()  # start the pipeline