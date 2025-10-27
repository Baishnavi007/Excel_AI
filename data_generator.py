import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_customers(rows=1000, seed=42, max_signup_days_back=2500):
    np.random.seed(seed)

    customer_ids = [f"C{2000 + i}" for i in range(rows)]
    full_names = [f"Customer_{i}" for i in range(rows)]

    today = pd.Timestamp.now().normalize()
    ages = np.random.randint(18, 70, size=rows)
    dob = [today - pd.DateOffset(years=int(a)) - pd.to_timedelta(np.random.randint(0, 365), unit="d") for a in ages]
    dob = pd.to_datetime(dob)

    city = np.random.choice(
        ["New Delhi", "Mumbai", "Bengaluru", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"],
        size=rows
    )
    tier = np.random.choice(["Bronze", "Silver", "Gold", "Platinum"], size=rows, p=[0.5, 0.3, 0.15, 0.05])

    max_days = int(max_signup_days_back)
    signup_offsets = np.random.randint(0, max_days + 1, size=rows)
    signup_date = today - pd.to_timedelta(signup_offsets, unit="d")
    signup_series = pd.Series(signup_date).reset_index(drop=True)

    days_since_signup = (pd.Timestamp.now().normalize() - signup_series).dt.days.clip(lower=0).astype(int)

    last_seen = []
    for i in range(rows):
        max_offset = int(days_since_signup.iloc[i])
        rand_offset = np.random.randint(0, max_offset + 1) if max_offset > 0 else 0
        last_seen.append(signup_series.iloc[i] + pd.to_timedelta(rand_offset, unit="d"))
    last_seen = pd.to_datetime(last_seen)

    total_spent = np.round(np.abs(np.random.normal(loc=3000, scale=2000, size=rows)), 2)
    num_orders = np.random.randint(1, 10, size=rows)
    avg_order_value = np.round(np.where(num_orders == 0, 0, total_spent / num_orders), 2)

    preferred_channel = np.random.choice(["App", "Website", "Phone", "Store"], size=rows, p=[0.6, 0.3, 0.05, 0.05])
    newsletter = np.random.choice([True, False], size=rows, p=[0.35, 0.65])
    loyalty_points = (total_spent // 10).astype(int)

    df = pd.DataFrame({
        "Customer_ID": customer_ids,
        "Full_Name": full_names,
        "Date_of_Birth": dob,
        "City": city,
        "Customer_Tier": tier,
        "Signup_Date": signup_series,
        "Last_Seen": last_seen,
        "Total_Spent": total_spent,
        "Num_Orders": num_orders,
        "Avg_Order_Value": avg_order_value,
        "Preferred_Channel": preferred_channel,
        "Newsletter_Subscribed": newsletter,
        "Loyalty_Points": loyalty_points
    })

    return df


def generate_feedback(rows=1000, seed=24, customer_count=1000):
    np.random.seed(seed)

    feedback_ids = [f"F{30000 + i}" for i in range(rows)]
    if customer_count <= 0:
        raise ValueError("customer_count must be > 0")
    customer_refs = [f"C{2000 + np.random.randint(0, customer_count)}" for _ in range(rows)]

    platforms = np.random.choice(["Android App", "iOS App", "Website", "Email", "In-store"],
                                 size=rows, p=[0.35, 0.15, 0.35, 0.1, 0.05])
    comments_pool = [
        "Product exceeded expectations, very happy.",
        "Packaging was damaged but product works fine.",
        "Delivery took longer than promised.",
        "Customer service resolved my issue quickly.",
        "Found it cheaper elsewhere after purchase.",
        "Item quality is top-notch — will recommend.",
        "Size/fit was not as described.",
        "App crashed during checkout — frustrating.",
        "Nice offer but coupon did not apply.",
        "Product stopped working after two weeks."
    ]
    comment_choices = np.random.choice(comments_pool, size=rows)

    # Removed sentiment analysis and star rating logic

    start_ts = int(pd.Timestamp("2020-01-01").timestamp())
    end_ts = int(pd.Timestamp.now().timestamp())
    feedback_dates = pd.to_datetime(np.random.randint(start_ts, end_ts + 1, size=rows), unit="s")

    response_required = np.random.choice(["Yes", "No"], size=rows, p=[0.15, 0.85])
    resolution_status = []
    for rr in response_required:
        if rr == "Yes":
            resolution_status.append(np.random.choice(["Handled", "Pending", "Escalated"], p=[0.7, 0.2, 0.1]))
        else:
            resolution_status.append("N/A")

    df = pd.DataFrame({
        "Feedback_ID": feedback_ids,
        "Customer_Ref": customer_refs,
        "Platform": platforms,
        "Comment": comment_choices,
        "Feedback_Date": feedback_dates,
        "Response_Required": response_required,
        "Resolution_Status": resolution_status
    })

    return df


def save_to_excel(file_name: str, customers: pd.DataFrame, feedback: pd.DataFrame):
    if os.path.exists(file_name):
        os.remove(file_name)
    with pd.ExcelWriter(file_name, engine="openpyxl") as writer:
        customers.to_excel(writer, sheet_name="Customers", index=False)
        feedback.to_excel(writer, sheet_name="Feedback", index=False)


def main():
    NUM_CUSTOMERS = 1000
    NUM_FEEDBACK = 1000
    OUT_FILE = "synthetic_business_data.xlsx"

    customers_df = generate_customers(rows=NUM_CUSTOMERS, seed=42)
    feedback_df = generate_feedback(rows=NUM_FEEDBACK, seed=24, customer_count=NUM_CUSTOMERS)

    save_to_excel(OUT_FILE, customers_df, feedback_df)
    print(f"Data generation complete. File saved as: {OUT_FILE}")
    print(f"Customers rows: {len(customers_df)}, Feedback rows: {len(feedback_df)}")


if __name__ == "__main__":
    main()
