import pandas as pd
from datetime import datetime

class DataProcessor:
    def __init__(self, filepath):
        self.filepath = filepath
        self.data_sheets = {}
        self._load_workbook()

    def _load_workbook(self):
        try:
            excel_file = pd.ExcelFile(self.filepath)
            for sheet_name in excel_file.sheet_names:
                self.data_sheets[sheet_name] = excel_file.parse(sheet_name)
            print(f"Loaded sheets: {list(self.data_sheets.keys())}")
        except Exception as e:
            print(f"Failed to load Excel: {e}")

    def _save_workbook(self):
        try:
            with pd.ExcelWriter(self.filepath, engine='openpyxl', mode='w') as excel_writer:
                for sheet_name, data in self.data_sheets.items():
                    data.to_excel(excel_writer, sheet_name=sheet_name, index=False)
            print(f"Data saved to {self.filepath}")
        except Exception as e:
            print(f"Failed to save Excel: {e}")

    def _commit_sheet_changes(self, sheet_name, data):
        try:
            self.data_sheets[sheet_name] = data
            self._save_workbook()
        except Exception as e:
            print(f"Error updating sheet '{sheet_name}': {e}")

    def get_data_by_sheet(self, sheet_name):
        return self.data_sheets.get(sheet_name, pd.DataFrame())

    def perform_math(self, sheet_name, col1, col2, op_type, result_col):
        data = self.get_data_by_sheet(sheet_name)
        if data.empty:
            return data
        try:
            if op_type == "add":
                data[result_col] = data[col1] + data[col2]
            elif op_type == "subtract":
                data[result_col] = data[col1] - data[col2]
            elif op_type == "multiply":
                data[result_col] = data[col1] * data[col2]
            elif op_type == "divide":
                data[result_col] = data[col1] / data[col2]
            else:
                print("Unsupported operation")

            self._commit_sheet_changes(sheet_name, data)
            return data
        except Exception as e:
            print(f"Error in perform_math: {e}")
            return data

    def calculate_aggregations(self, sheet_name, grouping_cols, target_col, agg_method, filter_query=None):
        data = self.get_data_by_sheet(sheet_name)
        if data.empty:
            return {"error": "Sheet not found or empty."}

        try:
            if filter_query:
                try:
                    data = data.query(filter_query)
                except Exception as e:
                    print(f"Invalid filter condition: {e}")

            if not target_col:
                return {"error": "Missing 'target_col' field."}

            agg_method = agg_method.lower()

            if not grouping_cols:
                result = pd.DataFrame()
                if agg_method == "sum":
                    result = pd.DataFrame([{f"{agg_method}_{target_col}": data[target_col].sum()}])
                elif agg_method in ["avg", "mean"]:
                    result = pd.DataFrame([{f"{agg_method}_{target_col}": data[target_col].mean()}])
                elif agg_method == "count":
                    result = pd.DataFrame([{f"{agg_method}_{target_col}": data[target_col].count()}])
                elif agg_method == "min":
                    result = pd.DataFrame([{f"{agg_method}_{target_col}": data[target_col].min()}])
                elif agg_method == "max":
                    result = pd.DataFrame([{f"{agg_method}_{target_col}": data[target_col].max()}])
                else:
                    return {"error": f"Invalid aggregation type: {agg_method}"}
                return result

            if agg_method == "sum":
                result = data.groupby(grouping_cols)[target_col].sum().reset_index()
            elif agg_method in ["avg", "mean"]:
                result = data.groupby(grouping_cols)[target_col].mean().reset_index()
            elif agg_method == "count":
                result = data.groupby(grouping_cols)[target_col].count().reset_index()
            elif agg_method == "min":
                result = data.groupby(grouping_cols)[target_col].min().reset_index()
            elif agg_method == "max":
                result = data.groupby(grouping_cols)[target_col].max().reset_index()
            else:
                return {"error": f"Invalid aggregation type: {agg_method}"}

            result.columns = grouping_cols + [f"{agg_method}_{target_col}"]
            for col in result.select_dtypes(include=["datetime64[ns]"]).columns:
                result[col] = result[col].astype(str)

            return result
        except Exception as e:
            print(f"Error in aggregation: {e}")
            return {"error": str(e)}

    def apply_filter(self, sheet_name, query_string, columns=None):
        data = self.get_data_by_sheet(sheet_name)
        if data.empty:
            return data
        try:
            temp_query = query_string
            for col in data.columns:
                if col in temp_query:
                    temp_query = temp_query.replace(col, f"{col}")
            filtered_data = data.query(temp_query)

            if columns and isinstance(columns, list) and all(col in filtered_data.columns for col in columns):
                return filtered_data[columns]
            return filtered_data
        except Exception as e:
            print(f"Error in apply_filter: {e}")
            return pd.DataFrame()

    def apply_sort(self, sheet_name, sort_cols, ascending=True):
        data = self.get_data_by_sheet(sheet_name)
        if data.empty:
            return data
        try:
            sorted_data = data.sort_values(by=sort_cols, ascending=ascending)
            self._commit_sheet_changes(sheet_name, sorted_data)
            return sorted_data
        except Exception as e:
            print(f"Error in apply_sort: {e}")
            return data

    def perform_join(self, left_sheet, right_sheet, left_on=None, right_on=None, on=None, how="inner", suffixes=("_left", "_right")):
        left_data = self.get_data_by_sheet(left_sheet)
        right_data = self.get_data_by_sheet(right_sheet)
        if left_data.empty or right_data.empty:
            print(f"Cannot join. One or both sheets are empty: {left_sheet}, {right_sheet}")
            return pd.DataFrame()
        try:
            joined_data = pd.merge(left_data, right_data, left_on=left_on, right_on=right_on, on=on, how=how, suffixes=suffixes)
            self.data_sheets["Joined_Result"] = joined_data
            self._save_workbook()
            return joined_data
        except Exception as e:
            print(f"Error in perform_join: {e}")
            return pd.DataFrame()

    def create_pivot(self, sheet_name, index, columns, values, aggfunc="sum"):
        data = self.get_data_by_sheet(sheet_name)
        if data.empty:
            return pd.DataFrame()
        try:
            pivot_data = pd.pivot_table(data, index=index, columns=columns, values=values, aggfunc=aggfunc, fill_value=0)
            pivot_data = pivot_data.reset_index()
            pivot_data.columns.name = None
            self.data_sheets[f"{sheet_name}_Pivot"] = pivot_data
            self._save_workbook()
            return pivot_data
        except Exception as e:
            print(f"Error in create_pivot: {e}")
            return pd.DataFrame()

    def create_unpivot(self, sheet_name, id_vars, value_vars, var_name="Variable", value_name="Value"):
        data = self.get_data_by_sheet(sheet_name)
        if data.empty:
            return pd.DataFrame()
        try:
            data.columns = [str(col) for col in data.columns]
            data = data.reset_index(drop=True)
            id_vars = [col for col in (id_vars if isinstance(id_vars, list) else [id_vars]) if col in data.columns]
            value_vars = [col for col in (value_vars if isinstance(value_vars, list) else [value_vars]) if col in data.columns]
            
            unpivoted_data = pd.melt(data, id_vars=id_vars, value_vars=value_vars, var_name=var_name, value_name=value_name)
            self.data_sheets[f"{sheet_name}_Unpivoted"] = unpivoted_data
            self._save_workbook()
            return unpivoted_data
        except Exception as e:
            print(f"Error in create_unpivot: {e}")
            return pd.DataFrame()

    def get_top_records(self, sheet_name, sort_col, n=5, ascending=False):
        data = self.get_data_by_sheet(sheet_name)
        if data.empty:
            return pd.DataFrame()
        try:
            top_data = data.sort_values(by=sort_col, ascending=ascending).head(n)
            self._commit_sheet_changes(sheet_name, top_data)
            return top_data
        except Exception as e:
            print(f"Error in get_top_records: {e}")
            return pd.DataFrame()

    def process_query(self, sheet_name, query: dict):
        try:
            operation_name = query.get("operation")
            if operation_name == "filter":
                return self.apply_filter(sheet_name, query.get("condition"), query.get("columns"))
            elif operation_name == "aggregations":
                return self.calculate_aggregations(sheet_name, query.get("group_by", []), query.get("target"),
                                                   query.get("agg_type", "sum"), query.get("condition"))
            elif operation_name == "sort":
                return self.apply_sort(sheet_name, query.get("sort_by"), query.get("ascending", True))
            elif operation_name == "top_n":
                return self.get_top_records(sheet_name, query.get("sort_by"), query.get("n", 5), query.get("ascending", False))
            elif operation_name == "pivot":
                return self.create_pivot(sheet_name, query.get("index"), query.get("columns"),
                                         query.get("values"), query.get("aggfunc", "sum"))
            elif operation_name == "unpivot":
                return self.create_unpivot(sheet_name, query.get("id_vars"), query.get("value_vars"),
                                           query.get("var_name", "Variable"), query.get("value_name", "Value"))
            elif operation_name == "join":
                return self.perform_join(query.get("left_sheet"), query.get("right_sheet"),left_on=query.get("left_on"),right_on=query.get("right_on"),
                                         on=query.get("on"), how=query.get("how", "inner"))
            elif operation_name == "basic_math":
                return self.perform_math(sheet_name, query.get("col1"), query.get("col2"),
                                         query.get("operation_type"), query.get("new_col_name"))
            else:
                print(f"Unknown operation: {operation_name}")
                return pd.DataFrame()
        except Exception as e:
            print(f"Error in process_query: {e}")
            return pd.DataFrame()
