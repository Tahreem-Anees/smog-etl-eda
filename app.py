"""Streamlit dashboard. It reads the saved CSV, so it needs no API key."""
import os               # to check if a file exists

import pandas as pd     # tables
import streamlit as st  # web app

from eda import load_data, QUESTIONS  # reuse the EDA work

st.set_page_config(page_title="Smog Days Pakistan", page_icon="🌤️", layout="wide")  # browser tab

# Header banner: clear blue sky on the left, hazy orange on the right
st.markdown("""
<div style="background: linear-gradient(100deg, #1D4ED8, #0EA5E9 60%, #F59E0B);
            padding: 28px 32px; border-radius: 14px; color: white; margin-bottom: 18px;">
  <div style="font-size: 34px; font-weight: 800;">Smog Days in Pakistani Cities</div>
  <div style="font-size: 16px;">A smog day has an average PM2.5 of 75 µg/m³ or more.
  Past data: Open-Meteo model estimates. Latest hours: OpenWeather.</div>
</div>
""", unsafe_allow_html=True)  # allows our own colours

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

# Three big numbers in boxes
col1, col2, col3 = st.columns(3)  # 3 side by side boxes
col1.metric("Daily rows", f"{len(df):,}", border=True)                       # number of rows
col2.metric("Smog days", f"{int(df['smog_today'].sum()):,}", border=True)   # number of smog days
col3.metric("Share of smog days", f"{df['smog_today'].mean() * 100:.1f}%", border=True)  # percent

pipe_tab, eda_tab, data_tab, quality_tab = st.tabs(["Pipeline", "EDA", "Clean data", "Data quality"])  # 4 tabs

with pipe_tab:  # what each ETL step did
    st.subheader("ETL pipeline steps")
    if os.path.exists("data/pipeline_summary.csv"):  # file made by run_pipeline.py
        summary = pd.read_csv("data/pipeline_summary.csv")
        columns = st.columns(len(summary))  # one box for each step
        for column, row in zip(columns, summary.to_dict("records")):
            with column.container(border=True, height=150):  # a box with a border
                st.markdown(f"**:blue[{row['step']}]**")     # step name in blue
                st.write(row["result"])                      # what happened
    else:
        st.warning("Run python run_pipeline.py first.")

with eda_tab:  # the 5 questions, two in each row
    for number, (question, file_name, answer) in enumerate(QUESTIONS):
        if number % 2 == 0:          # start a new row after two charts
            columns = st.columns(2)
        with columns[number % 2].container(border=True):  # left or right box
            st.markdown(f"**{question}**")  # question as heading
            fig, finding = answer(df)       # get chart and answer
            st.pyplot(fig)                  # show the chart
            st.info(finding)                # show the finding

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