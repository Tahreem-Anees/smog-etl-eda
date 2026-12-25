"""EDA: answer 5 questions. Each function returns a chart and a finding."""
import os  # to make the plots folder

import pandas as pd                   # tables
from matplotlib.figure import Figure  # charts

CSV_FILE = "data/daily_smog.csv"  # the clean data


def load_data():  # used by eda.py and app.py
    return pd.read_csv(CSV_FILE, parse_dates=["date"])  # read date column as dates


# One fixed colour for every season and city, so charts are easy to read
COLORS = {
    "Winter": "#2563EB", "Spring": "#10B981", "Summer": "#EAB308",
    "Monsoon": "#06B6D4", "Post-monsoon": "#F97316",
    "Lahore": "#2563EB", "Faisalabad": "#F97316",
    "Islamabad": "#10B981", "Karachi": "#8B5CF6",
}


def new_chart(title, ylabel):
    """Make an empty chart with a clean style."""
    fig = Figure(figsize=(7, 4), layout="tight", facecolor="white")  # the picture
    ax = fig.subplots()                                              # the drawing area
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color="#0F172A")
    ax.set_ylabel(ylabel, color="#475569")
    ax.spines[["top", "right"]].set_visible(False)  # remove top and right borders
    ax.grid(axis="y", color="#E2E8F0")              # light horizontal lines
    ax.set_axisbelow(True)                          # lines stay behind the bars
    return fig, ax


def draw_bars(ax, percent, colors):
    """Coloured bars with the value written on top."""
    bars = ax.bar(percent.index.astype(str), percent.values, color=colors, width=0.6)
    ax.bar_label(bars, fmt="%.1f%%", padding=3, fontweight="bold")  # number on each bar
    ax.margins(y=0.15)                                              # space for the numbers


def group_chart(df, column, title):
    """Share of smog days for each group (season or city)."""
    percent = df.groupby(column)["smog_today"].mean() * 100  # % of smog days
    days = df.groupby(column)["smog_today"].sum()            # number of smog days
    top = percent.idxmax()                                   # group with highest %

    fig, ax = new_chart(title, "% of days with smog")
    percent = percent.sort_values(ascending=False)           # biggest bar first
    draw_bars(ax, percent, [COLORS[name] for name in percent.index])
    finding = f"{top} has the highest share: {percent[top]:.1f}% ({days[top]} smog days)."
    return fig, finding


def season_question(df):  # Q1
    return group_chart(df, "season", "Smog days by season")  # group by season


def city_question(df):  # Q2
    return group_chart(df, "city", "Smog days by city")  # group by city


def year_question(df):  # Q3
    fig, ax = new_chart("Smog days over the years", "% of days with smog")  # empty chart

    for city in df["city"].unique():  # one line for each city
        one = df[df["city"] == city]  # only this city
        yearly = one.groupby(one["date"].dt.year)["smog_today"].mean() * 100  # % of smog days per year
        ax.plot(yearly.index.astype(str), yearly.values, marker="o", linewidth=2.5,
                color=COLORS[city], label=city)  # one coloured line
    ax.set_ylim(bottom=0)  # start from 0, so small changes do not look big
    ax.legend(frameon=False)  # shows which line is which city

    overall = df.groupby(df["date"].dt.year)["smog_today"].mean() * 100  # all cities
    parts = [f"{year}: {value:.1f}%" for year, value in overall.items()]  # text for each year
    finding = "Smog days by year: " + ", ".join(parts) + ". First and last year are not complete, so do not compare them directly."  # answer in words
    return fig, finding  # chart and answer


def wind_question(df):  # Q4
    # qcut splits the days into 3 equal groups by wind speed
    level = pd.qcut(df["wind_speed"], 3, labels=["Low", "Medium", "High"])  # name the groups
    percent = df.groupby(level, observed=True)["smog_today"].mean() * 100  # % of smog days per group

    fig, ax = new_chart("Wind level and smog", "% of days with smog")
    draw_bars(ax, percent, ["#DC2626", "#F59E0B", "#10B981"])  # red, orange, green
    parts = [f"{name} wind: {value:.1f}%" for name, value in percent.items()]  # text for each group
    finding = "Smog days: " + ", ".join(parts) + "."  # answer in words
    return fig, finding  # chart and answer


def tomorrow_question(df):  # Q5
    r = df["pm2_5"].corr(df["tomorrow_pm2_5"])  # correlation, from -1 to 1

    fig, ax = new_chart(f"Today vs tomorrow PM2.5 (r = {r:.2f})", "Tomorrow PM2.5")
    colors = df["smog_tomorrow"].map({0: "#0EA5E9", 1: "#DC2626"})  # blue = clear, red = smog
    ax.scatter(df["pm2_5"], df["tomorrow_pm2_5"], s=8, alpha=0.4, c=colors)  # one dot per day
    ax.axhline(75, color="#64748B", linestyle="--")  # smog limit line
    ax.set_xlabel("Today PM2.5 (red dots = smog tomorrow)", color="#475569")
    finding = f"Correlation between today and tomorrow is r = {r:.2f}."  # answer in words
    return fig, finding  # chart and answer


# question text, picture file name, function
QUESTIONS = [  # list of all 5 questions
    ("Q1. Which season has the most smog days?", "q1_season", season_question),  # Q1
    ("Q2. Which city has the most smog days?", "q2_city", city_question),  # Q2
    ("Q3. How have smog days changed over the years?", "q3_years", year_question),  # Q3
    ("Q4. Do windy days have less smog?", "q4_wind", wind_question),  # Q4
    ("Q5. Is today's PM2.5 related to tomorrow's PM2.5?", "q5_tomorrow", tomorrow_question),  # Q5
]


def main():  # runs the whole EDA
    df = load_data()  # read the data
    print("Rows and columns:", df.shape)  # size of the data
    print("\nData types:\n", df.dtypes)  # type of each column
    print("\nMissing values:\n", df.isna().sum())  # empty values in each column
    print("\nSummary:\n", df.describe().round(2))  # average, min, max

    os.makedirs("plots", exist_ok=True)  # folder for pictures
    for question, file_name, answer in QUESTIONS:  # one question at a time
        fig, finding = answer(df)                   # run the question
        fig.savefig(f"plots/{file_name}.png")       # save the chart
        print(f"\n{question}\n  {finding}")  # show question and answer


if __name__ == "__main__":  # runs only for: python eda.py
    main()  # start the EDA