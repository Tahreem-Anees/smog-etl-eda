"""Streamlit dashboard. It reads the saved CSV, so it needs no API key."""
import os               # to check if a file exists

import pandas as pd     # tables
import streamlit as st  # web app

from eda import load_data, QUESTIONS  # reuse the EDA work

st.set_page_config(page_title="Smog Days Pakistan", layout="wide")  # browser tab
st.title("Smog Days in Pakistani Cities")  # main heading
st.caption("Smog day = daily average PM2.5 of 75 or more. "  # small text under the heading
           "Past data: Open-Meteo (model estimates). Latest hours: OpenWeather.")  # data sources

data = load_data()  # read the clean CSV

# Sidebar filters
all_cities = sorted(data["city"].unique())  # city names, A to Z
cities = st.sidebar.multiselect("City", all_cities, default=all_cities)  # city filter
first_year = int(data["date"].dt.year.min())  # smallest year
last_year = int(data["date"].dt.year.max())  # biggest year
years = st.sidebar.slider("Years", first_year, last_year, (first_year, last_year))  # year filter

# Keep only the selected rows
df = data[data["city"].isin(cities) & data["date"].dt.year.between(years[0], years[1])]  # apply both filters
if df.empty:  # nothing selected
    st.warning("Select at least one city.")  # show a message
    st.stop()  # do not run the rest

# Three big numbers at the top
col1, col2, col3 = st.columns(3)  # 3 side by side boxes
col1.metric("Daily rows", len(df))  # number of rows
col2.metric("Smog days", int(df["smog_today"].sum()))  # number of smog days
col3.metric("Share of smog days", f"{df['smog_today'].mean() * 100:.1f}%")  # percent of smog days

pipe_tab, eda_tab, data_tab, quality_tab = st.tabs(["Pipeline", "EDA", "Clean data", "Data quality"])  # 4 tabs

with pipe_tab:  # what each ETL step did
    st.write("Extract → Clean → Validate → Transform → Load")  # the ETL steps
    if os.path.exists("data/pipeline_summary.csv"):  # file made by run_pipeline.py
        st.dataframe(pd.read_csv("data/pipeline_summary.csv"), hide_index=True)  # show the step counts
    else:
        st.warning("Run python run_pipeline.py first.")  # file is missing

with eda_tab:  # the 5 questions
    for question, file_name, answer in QUESTIONS:  # loop over the questions
        st.subheader(question)  # question as heading
        fig, finding = answer(df)  # get chart and answer
        st.pyplot(fig)    # show the chart
        st.info(finding)  # show the finding

with data_tab:  # the table and download button
    st.write("Target column: smog_tomorrow (1 = smog, 0 = no smog)")  # explain the target
    st.dataframe(df, hide_index=True)  # show the table
    st.download_button("Download CSV", df.to_csv(index=False), "smog_data.csv")  # download as a file

with quality_tab:  # rejected rows
    rejected = pd.read_csv("data/rejected_rows.csv")  # read bad rows
    st.metric("Rows rejected by Pydantic", len(rejected))  # count of bad rows
    st.dataframe(rejected.head(100), hide_index=True)  # show first 100

    st.subheader("Latest 48 hours from OpenWeather (not used in the analysis)")  # section heading
    if os.path.exists("data/latest_openweather.csv"):  # file made by the pipeline
        st.dataframe(pd.read_csv("data/latest_openweather.csv"), hide_index=True)  # show the table
    else:
        st.write("No latest data saved yet.")  # file is missing