import pandas as pd
df = pd.read_csv("richest_people_2026.csv")

#Q1. Extract only the first name of each political leader into leader_first_name.
df["leader_first_name"] = df["political_leader"].str.split().str[0]

# Q2. Extract the four-digit year from political_leader into power_start_year. Preserve missing values safely.
df["power_start_year"] = pd.to_numeric(
    df["political_leader"].str.extract(r"(\d{4})")[0],
    errors="coerce"
).astype("Int64")

# Q3. Calculate years_in_power using 2026.
df["years_in_power"] = 2026 - df["power_start_year"]

# Q4. Create leader_experience with Beginner, Intermediate and Experienced. Handle missing values.
df["leader_experience"] = pd.cut(
    df["years_in_power"],
    bins=[-float("inf"), 5, 11, float("inf")],
    labels=["Beginner", "Intermediate", "Experienced"],
    right=False
)

# Q5. Display all billionaire records where country_long is India.
india = df[df["country_long"] == "India"]

print(india)

# Q6. Count billionaire records in each continent.
continent_count = df["continent"].value_counts()

print(continent_count)

# Q7. Find the top 5 countries by billionaire record count.

top_5 = df["country_long"].value_counts().head(5)
print(top_5)

# Q8. Create is_top_10_military with 1 for military rank 1–10 and 0 otherwise. Treat missing values as 0.
#using the military_power instead of military_rank since military_rank is not present in the dataset
df["is_top_10_military"] = (
    df["military_power"].between(1, 10)
    .fillna(False)
    .astype(int)
)

# Q9. Find leaders whose current tenure started after 2020.
leaders = df[df["power_start_year"] > 2020]

print(leaders)

# Q10. Find the continent with the lowest average military rank.
avg_rank = df.groupby("continent")["military_power"].mean()

print(avg_rank.idxmin())

# Q11. Create city_country by joining city and country_long with a comma and space.
df["city_country"] = (
    df["city"].fillna("") + ", " +
    df["country_long"].fillna("")
)

# Q12. Count the number of unique political leader names.
unique_count = df["political_leader"].nunique()

print(unique_count)

# Q13. Display all records where currency is USD, ignoring case differences.
usd = df[df["currency"].str.upper() == "USD"]

print(usd)

# Q14. Create leader_tenure_group with Short, Medium, Long and Unknown for missing values.
df["leader_tenure_group"] = pd.cut(
    df["years_in_power"],
    bins=[-float("inf"), 5, 11, float("inf")],
    labels=["Short", "Medium", "Long"],
    right=False
).astype("object")

df["leader_tenure_group"] = (
    df["leader_tenure_group"].fillna("Unknown")
)

# Q15. Export the final engineered dataset to a new CSV file without the DataFrame index.
df.to_csv("final_engineered_dataset.csv", index=False)

print("File exported successfully!")