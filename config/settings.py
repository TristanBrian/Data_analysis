# config/settings.py
"""
Configuration settings for NW Realite Analysis
"""

import os
from datetime import datetime

# Project settings
PROJECT_NAME = "NW Realite Property Analysis"
YOUR_NAME = "YourName"  # CHANGE THIS TO YOUR ACTUAL NAME
VERSION = "1.0.0"

# Path configurations
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
CLEANED_DATA_DIR = os.path.join(OUTPUT_DIR, "cleaned_data")
SQL_DIR = os.path.join(OUTPUT_DIR, "sql_queries")
REPORTS_DIR = os.path.join(OUTPUT_DIR, "reports")
DASHBOARD_DIR = os.path.join(OUTPUT_DIR, "dashboards")
DATA_RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
DATA_PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

# Create directories if they don't exist
for directory in [OUTPUT_DIR, CLEANED_DATA_DIR, SQL_DIR, REPORTS_DIR, DASHBOARD_DIR, DATA_PROCESSED_DIR]:
    os.makedirs(directory, exist_ok=True)

# Analysis settings
CURRENT_DATE = datetime.now()
OCCUPANCY_TARGET = 0.80  # 80%
COLLECTION_EFFICIENCY_TARGET = 0.85  # 85%

# File naming conventions
CLEANED_DATA_FILE = f"Cleaned_Data_{YOUR_NAME}.xlsx"
SQL_QUERIES_FILE = f"SQL_Queries_{YOUR_NAME}.sql"
INSIGHTS_FILE = f"Insights_{YOUR_NAME}.txt"
DASHBOARD_DATA_FILE = f"Dashboard_Data_{YOUR_NAME}.xlsx"
PREDICTION_FILE = f"Prediction_{YOUR_NAME}.py"

# Database/Data source settings
SQL_DUMP_FILE = os.path.join(DATA_RAW_DIR, "nw_realite_dump.sql")