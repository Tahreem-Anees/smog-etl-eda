"""VALIDATE: check every row with Pydantic. Bad rows are rejected."""
from datetime import datetime  # date and time type

import pandas as pd                                     # tables
from pydantic import BaseModel, Field, ValidationError  # data checking


class AirRow(BaseModel):  # rules for one air row
    city: str             # must be text
    time: datetime        # must be a date and time
    pm2_5: float = Field(ge=0, le=3000)  # ge = 0 or more, le = 3000 or less
    no2: float = Field(ge=0, le=3000)    # negative pollution is not possible


class WindRow(BaseModel):  # rules for one wind row
    city: str  # city name
    time: datetime  # date and time
    wind_speed: float = Field(ge=0, le=300)  # wind cannot be negative


def validate(df, model, name):  # model = AirRow or WindRow
    """Return two tables: good rows and rejected rows."""
    good_rows = []  # rows that pass
    bad_rows = []  # rows that fail

    for row in df.to_dict("records"):  # each row as a dictionary
        try:
            model(**row)               # check the row against the rules
            good_rows.append(row)      # passed
        except ValidationError as error:        # a rule was broken
            problem = error.errors()[0]         # first broken rule
            column = problem["loc"][0]          # which column
            message = problem["msg"]            # why it failed
            row["source"] = name                # air or wind
            row["reason"] = f"{column}: {message}"  # save why it failed
            bad_rows.append(row)  # keep the bad row

    print(f"{name}: {len(good_rows)} valid, {len(bad_rows)} rejected")  # show the counts
    return pd.DataFrame(good_rows), pd.DataFrame(bad_rows)  # send both tables back


if __name__ == "__main__":  # demo for the viva: python validate.py
    demo = pd.DataFrame([  # a small made-up table
        {"city": "Lahore", "time": "2025-01-01 00:00", "pm2_5": 120, "no2": 30},   # good
        {"city": "Lahore", "time": "2025-01-01 01:00", "pm2_5": -5, "no2": 30},    # negative
        {"city": "Lahore", "time": "2025-01-01 02:00", "pm2_5": 5000, "no2": 30},  # too high
    ])
    good, rejected = validate(demo, AirRow, "demo")  # run the check
    print(rejected.to_string(index=False))  # show the rejected rows