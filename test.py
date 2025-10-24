import pandas as pd

def get_low_spending_users(file_path):
    try:
        df = pd.read_excel(file_path, sheet_name='Users_And_Purchases')
        low_spenders = df[df['Purchase_Amount'] < 5000]
        return low_spenders
    except Exception as e:
        print("Error reading file:", e)
        return pd.DataFrame()


if __name__ == "__main__":
    file_name = "data.xlsx"
    print("Fetching users with purchase amount less than ₹5000")

    low_users = get_low_spending_users(file_name)

    print(f"Total low-spending users: {len(low_users)}\n")
    