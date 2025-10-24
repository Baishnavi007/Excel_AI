# AI Excel Data Analyzer

This is an AI engine that can read, analyze, and manipulate data in Excel files.

## Where We Are Now

Right now, we are in the early setup phase:

* **Environment:** Python virtual environment (venv) is ready.
* **Dependencies:** All required libraries are in `requirements.txt`.
* **Data Generation:** `data_generator.py` creates a sample Excel file (`data.xlsx`) with 1000 rows of structured and unstructured data.
* **Testing:** `test.py` shows a simple example of analyzing data (like finding users with purchase amount below ₹5000).

At this stage, there’s no API or AI integration yet. It’s mostly standalone scripts for generating and exploring data.

## How to Run

### 1. Set up the environment

```bash
# Create a virtual environment
python -m venv venv

# Activate (macOS/Linux)
source venv/bin/activate
# Windows
# .\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Generate Data 
python data_generator.py

# Run Tests
python test.py
