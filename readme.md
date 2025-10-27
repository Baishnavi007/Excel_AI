# 🧠 AI-Powered Excel Engine

## 🌟 Overview

The *AI-Powered Excel Engine* is a smart backend built with *Python (FastAPI + Pandas)* that lets users *converse with Excel files* using simple *natural language queries*.  

Ask questions like  
> 💬 “List all customers from Delhi with total sales above 10,000”  
> 💬 “Calculate the highest order amount for each region”  

and instantly receive clean, structured *JSON responses* — no manual Excel work required.  

This project forms the foundation of an *AI-powered data assistant*, making Excel analysis faster, smarter, and code-free.  

---

## ⚙ Features

📂 *Dynamic Excel Handling* – Upload and read any Excel file seamlessly  
💬 *Natural Language Queries* – Interact with data using everyday language  
🧮 *Powerful Data Operations* – Filter, sort, group, and aggregate on the fly  
➕ *Custom Computations* – Create new columns with real-time math operations  
🧾 *Smart Serialization* – Automatically handles timestamps and data types  
⚡ *Lightweight & Scalable* – Optimized for performance and easy integration  

---

🚀 *Transform your Excel sheets into an AI-driven data engine.*

## 📁 Project Structure
```
ai_excel_project/
    |- api_wrapper.py         # Main FastAPI application and endpoints
    |- ai_engine.py           # Handles all Pandas-based Excel logic
    |- requirements.txt       # Python dependencies
    |- .env                   # Environment variables (e.g., Google API key)
    |- .gitignore             # Ignored files and folders
    |- README.md              # Project documentation
```

## 🧩 How to Run

### 🔧 Prerequisites

-   Python 3.9 or higher
-   pip installed
-   Virtual environment (recommended)
-   Postman or cURL for API testing

### 🚀 Steps

1.  **Clone the repository**
    ```sh
    git clone https://github.com/Baishnavi007/Excel_AI.git
    cd Excel_AI
    ```

2.  **Create and activate virtual environment**
    ```sh
    python -m venv venv
    ```
    *On Windows:*
    ```sh
    venv\Scripts\activate
    ```

3.  **Install dependencies**
    ```sh
    pip install -r requirements.txt
    ```

4.  **Create .env file**
    Create a file named .env in the root directory and add your API key:
    ```
    GOOGLE_API_KEY=your_google_api_key_here
    ```

5.  **Run the FastAPI server**
    ```sh
    uvicorn api_wrapper:app --reload
    ```
    The server will run at: http://127.0.0.1:8000


## 🧪 Sample Usage (Postman Testing)

### ➤ 1. Upload Excel File

-   *Method:* POST
-   *URL:* http://127.0.0.1:8000/upload_file
-   *Body (form-data):*
    -   Key: file
    -   Type: File
    -   Value: (Select your Excel file) (Ex: 'synthetic_business_data.xlsx')

**✅ Response:**
```json
    {
     "message": "File 'synthetic_business_data.xlsx' uploaded successfully",
     "sheets": ["Customers", "Feedback"]
    }
```

### ➤ 2. Run a Query

-   *Method:* POST
-   *URL:* http://127.0.0.1:8000/natural_query/synthetic_business_data.xlsx/Customers
-   *Body (raw JSON):*
    ```json
    {
      "query": "Number of customers per city"
    }
    ```

**✅ Response:**
```json
[
  {
    "City": "Ahmedabad",
    "count_Customer_ID": 117
  },
  {
    "City": "Bengaluru",
    "count_Customer_ID": 99
  },
  {
    "City": "Chennai",
    "count_Customer_ID": 138
  },
  {
    "City": "Hyderabad",
    "count_Customer_ID": 141
  },
  {
    "City": "Kolkata",
    "count_Customer_ID": 124
  },
  {
    "City": "Mumbai",
    "count_Customer_ID": 136
  },
  {
    "City": "New Delhi",
    "count_Customer_ID": 124
  },
  {
    "City": "Pune",
    "count_Customer_ID": 121
  }
]
```