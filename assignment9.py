import pandas as pd
df = pd.read_csv("richest_people_2026.csv")

#Q1. Extract only the first name of each political leader into leader_first_name.
df["leader_first_name"] = df["political_leader"].str.split().str[0]

# Q2. Extract the four-digit year from political_leader into power_start_year. Preserve missing values safely.
df["power_start_year"] = pd.to_numeric(
    df["political_leader"].str.extract(r"(\d{4})")[0],
    errors="coerce"
).astype("Int64")

