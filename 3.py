
import pandas as pd
import matplotlib.pyplot as plt


# 1 Data Loading

def load_data():
    df = pd.read_csv("sales_data.csv")
    print(df.columns.tolist())
    print("Data Loaded")
    return df

# 2 data cleaning
def clean_data(df):
    df.columns = df.columns.str.strip().str.replace(" ","_")
    print("Columns:", df.columns.tolist())
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.dropna()

    df["Total_sales"] = df["Quantity"] * df["Price"]

    print("Data Cleaning complete")
    print(df.head())
    return df

# 3 Data Analysis
def analyze(df):
    #Total Sales per product
    product_sales = df.groupby("Product_Name")["Total_sales"].sum()
    print("Product Sales per month")
    print(product_sales)

    # monthly sales
    df["Month"] = df["Date"].dt.month

    monthly_sales = df.groupby("Month")["Total_sales"].sum()
    print("Month sales")
    print(monthly_sales)

    #Top 5 products
    top_5 = product_sales.sort_values(ascending=False).head(5)
    print("Top 5 Products")
    print(top_5)

    return monthly_sales

# 4 Data Visualization
def visualize(monthly_sales):
    monthly_sales.plot(kind="line", marker="o")

    plt.title("Monthly Sales Trends")
    plt.xlabel("Month")
    plt.ylabel("Total Sales")
    plt.grid()
    plt.savefig("sales_chart.png")
    plt.show()

# report
def generate_report(df):
    df.to_csv("sales_report.csv", index=False)
    print("CSV Report Generated")

#Main Function
def main():
    df = load_data()
    df = clean_data(df)
    monthly_sales = analyze(df)
    visualize(monthly_sales)
    generate_report(df)
    print("Project Completed")

main()