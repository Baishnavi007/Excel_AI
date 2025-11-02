import shutil
import os
import json
import re
import pandas as pd
from datetime import datetime
import google.generativeai as genai
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from ai_engine import DataProcessor

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

app = FastAPI(title="Excel Data Processor")

UPLOAD_DIRECTORY = "uploaded_files"
os.makedirs(UPLOAD_DIRECTORY, exist_ok=True)

active_engines = {}

def clean_dataframe(df):
    for col in df.columns:
        if df[col].dtype == 'object':
            s = df[col].astype(str)
            s = s.str.replace('%', '', regex=False) \
                 .str.replace(',', '', regex=False) \
                 .str.replace('₹', '', regex=False) \
                 .str.replace('Rs.', '', regex=False)
            df[col] = pd.to_numeric(s, errors='ignore')
    return df

def format_response_data(df):
    if isinstance(df, pd.DataFrame):
        if df.empty:
            return []
        df_formatted = df.map(lambda x: x.isoformat() if isinstance(x, (pd.Timestamp, datetime)) else x)
        return df_formatted.to_dict(orient="records")
    return df

@app.post("/upload_file")
async def handle_file_upload(file: UploadFile = File(...)):
    allowed_extensions = {".xlsx", ".xls"}
    file_ext = os.path.splitext(file.filename)[1]
    
    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail="Invalid file type. Only .xlsx and .xls are allowed.")

    try:
        file_path = os.path.join(UPLOAD_DIRECTORY, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        engine = DataProcessor(file_path)

        for sheet_name in engine.data_sheets:
            engine.data_sheets[sheet_name] = clean_dataframe(engine.data_sheets[sheet_name])

        active_engines[file.filename] = engine

        return {
            "message": f"File '{file.filename}' processed successfully.",
            "sheets": list(engine.data_sheets.keys())
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@app.get("/view_sheets/{file_name}")
async def get_sheet_names(file_name: str):
    engine = active_engines.get(file_name)
    if engine is None:
        raise HTTPException(status_code=404, detail="File not processed or not found.")
    return {"sheets": list(engine.data_sheets.keys())}

@app.post("/natural_query/{file_name}/{sheet_name}")
async def execute_natural_language_query(file_name: str, sheet_name: str, query_body: dict):
    engine = active_engines.get(file_name)
    if engine is None:
        raise HTTPException(status_code=404, detail="File not processed or not found.")

    df = engine.get_data_by_sheet(sheet_name)
    if df is None:
        raise HTTPException(status_code=404, detail=f"Sheet '{sheet_name}' not found.")

    user_query = query_body.get("query")
    if not user_query:
        raise HTTPException(status_code=400, detail="A 'query' must be provided in the request body.")

    columns = list(df.columns)

    prompt = f"""
    You are an expert data analyst. Your task is to convert a user's natural language question
    into a structured JSON query for our internal Pandas-based Excel processing tool.

    The current sheet has the following columns: {columns}

    IMPORTANT: Your response MUST be only the valid JSON object and nothing else.
    Do not include markdown fences, 'json', or any explanatory text.

    Use the following JSON structures as a guide:

    Example for filtering (all columns):
    {{
      "operation": "filter",
      "condition": "Purchase_Amount > 5000"
    }}
    
    Example for filtering (specific columns):
    {{
      "operation": "filter",
      "condition": "`Department` == 'Sales'",
      "columns": ["FirstName", "LastName"]
    }}
    Example for aggregation:
    {{
      "operation": "aggregations",
      "group_by": ["City"],
      "target": "Purchase_Amount",
      "agg_type": "sum",
      "condition": "`Purchase_Amount` < 5000"
    }}

    Example for sorting:
    {{
      "operation": "sort",
      "sort_by": "Purchase_Amount",
      "ascending": false
    }}

    Example for Top N:
    {{
      "operation": "top_n",
      "sort_by": "Purchase_Amount",
      "n": 10,
      "ascending": false
    }}

    Example for pivot:
    {{
      "operation": "pivot",
      "index": "City",
      "columns": "Product",
      "values": "Purchase_Amount",
      "aggfunc": "sum"
    }}

    Example for unpivot:
    {{
      "operation": "unpivot",
      "id_vars": ["City"],
      "value_vars": ["Jan_Sales", "Feb_Sales", "Mar_Sales"],
      "var_name": "Month",
      "value_name": "Sales"
    }}

    Example for join:
    {{
      "operation": "join",
      "left_sheet": "Users",
      "right_sheet": "Purchases",
      "on": "User_ID",
      "how": "inner"
    }}
    Example for join (different key names):
    {{
      "operation": "join",
      "left_sheet": "Customers",
      "right_sheet": "Employees",
      "left_on": "Related_Employee_ID",
      "right_on": "Employee_ID",
      "how": "inner"
    }}
    Example for basic math:
    {{
      "operation": "basic_math",
      "col1": "Price",
      "col2": "Quantity",
      "operation_type": "multiply",
      "new_col_name": "Total_Value"
    }}

    Example for date operation:
    {{
      "operation": "date_operation",
      "column": "Order_Date",
      "extract": "month"
    }}

    Translate this query: "{user_query}"
    """

    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(prompt)
        raw_output = response.text.strip()

        match = re.search(r'\{.*\}', raw_output, re.DOTALL)
        if match:
            json_string = match.group(0)
        else:
            json_string = raw_output

        structured_query = json.loads(json_string)

        os.makedirs("logs", exist_ok=True)
        with open("logs/ai_query_log.log", "a", encoding="utf-8") as f_log:
            log_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_entry = (
                f"--- {log_timestamp} ---\n"
                f"File: {file_name} | Sheet: {sheet_name}\n"
                f"Query: {user_query}\n"
                f"Raw Model Output: {response.text}\n"
                f"Parsed JSON: {json.dumps(structured_query, indent=2)}\n\n"
            )
            f_log.write(log_entry)

        query_result = engine.process_query(sheet_name, structured_query)
        
        if structured_query.get("operation") in ["basic_math", "sort", "top_n"] and isinstance(query_result, pd.DataFrame):
             engine.data_sheets[sheet_name] = query_result
        
        formatted_result = format_response_data(query_result)
        
        return JSONResponse(content=formatted_result)

    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail=f"AI model returned malformed JSON: {response.text}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI query failed: {str(e)}")

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Excel Engine API is operational."}

