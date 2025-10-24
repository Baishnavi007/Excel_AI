import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os


def create_structured_data(rows=1000, seed=42):
    np.random.seed(seed)

    user_ids = [f"U{1000 + i}" for i in range(rows)]
    names = [f"User_{i}" for i in range(rows)]
    ages = np.random.randint(18, 60, size=rows)

    join_timestamps = np.random.randint(
        int(datetime(2020, 1, 1).timestamp()),
        int(datetime(2025, 1, 1).timestamp()),
        size=rows
    )
    join_dates = pd.to_datetime(join_timestamps, unit="s")

    days_after_join = np.random.randint(0, 365, size=rows)
    last_active = join_dates + pd.to_timedelta(days_after_join, unit="d")

    purchase_amount = np.round(np.random.normal(5000, 1500, rows), 2)
    discount_percent = np.round(np.random.uniform(5, 50, rows), 2)
    city = np.random.choice(
        ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Pune", "Kolkata"],
        size=rows
    )
    payment_method = np.random.choice(
        ["Credit Card", "Debit Card", "UPI", "Net Banking", "Cash on Delivery"],
        size=rows
    )
    is_premium = np.random.choice(["Yes", "No"], size=rows, p=[0.3, 0.7])

    df = pd.DataFrame({
        "User_ID": user_ids,
        "Name": names,
        "Age": ages,
        "City": city,
        "Join_Date": join_dates,
        "Last_Active": last_active,
        "Purchase_Amount": purchase_amount,
        "Discount_%": discount_percent,
        "Payment_Method": payment_method,
        "Is_Premium": is_premium
    })

    return df


def create_unstructured_data(rows=1000, seed=42):
    np.random.seed(seed)

    reviews_dict = {
        "Positive": [
            "Loved the product! Works even better than I expected.",
            "Value for money — smooth experience from start to end.",
            "The quality is excellent and delivery was super quick.",
            "Great packaging and everything arrived in perfect condition.",
            "Highly recommend it to anyone looking for something reliable.",
            "Exactly as described. Totally satisfied with the purchase!",
            "Customer support was responsive and solved my issue fast.",
            "Product feels premium and looks amazing in hand.",
            "Very happy with the performance so far.",
            "Five stars! Will definitely buy again."
        ],
        "Neutral": [
            "It’s okay, nothing extraordinary but does the job.",
            "Received what I ordered, but expected better build quality.",
            "Average experience — works fine but could be improved.",
            "The product is fine, but delivery took a few extra days.",
            "No major issues, just wish it was a bit cheaper.",
            "Color was slightly different from the image, but acceptable.",
            "Installation was easy, but the manual could be clearer.",
            "Packaging was good, but tracking updates were delayed.",
            "It’s functional, but not as sturdy as advertised.",
            "The experience was neither great nor bad — just fine."
        ],
        "Negative": [
            "Received a damaged item and had to return it.",
            "Stopped working within a week of purchase.",
            "Extremely poor quality, not worth the price.",
            "Customer service didn’t respond to my complaint.",
            "Delivery was late and item didn’t match the description.",
            "Completely disappointed — would not recommend.",
            "Defective product, had to get a replacement.",
            "Performance is very slow and not user friendly.",
            "Looks good but performs terribly.",
            "Not satisfied at all — waste of money."
        ]
    }

    sentiment_categories = list(reviews_dict.keys())
    sentiment_probs = [0.5, 0.3, 0.2]

    review_texts = []
    sentiment_list = []
    ratings = np.random.randint(1, 6, size=rows)

    for _ in range(rows):
        s = np.random.choice(sentiment_categories, p=sentiment_probs)
        review = np.random.choice(reviews_dict[s])
        sentiment_list.append(s)
        review_texts.append(review)

    df = pd.DataFrame({
        "Review_ID": [f"R{10000 + i}" for i in range(rows)],
        "User_ID": [f"U{1000 + np.random.randint(0, rows)}" for _ in range(rows)],
        "Review_Text": review_texts,
        "Rating": ratings,
        "Sentiment": sentiment_list,
        "Review_Date": pd.to_datetime(
            np.random.randint(
                int(datetime(2021, 1, 1).timestamp()),
                int(datetime(2025, 1, 1).timestamp()),
                size=rows
            ),
            unit="s"
        )
    })

    return df


def save_to_excel(file_name: str, structured_df: pd.DataFrame, unstructured_df: pd.DataFrame):
    if os.path.exists(file_name):
        os.remove(file_name)
    with pd.ExcelWriter(file_name, engine="openpyxl") as writer:
        structured_df.to_excel(writer, sheet_name="Users_And_Purchases", index=False)
        unstructured_df.to_excel(writer, sheet_name="User_Reviews", index=False)

if __name__ == "__main__":
    structured_df = create_structured_data(rows=1000)
    unstructured_df = create_unstructured_data(rows=1000)

    file_name = "data.xlsx"
    save_to_excel(file_name, structured_df, unstructured_df)

    print(f" Data generation complete! File saved as: {file_name}")
