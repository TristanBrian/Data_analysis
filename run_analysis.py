# run_analysis.py
"""
Simple runner script for the analysis
"""

import os
import sys

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import main

if __name__ == "__main__":
    print("🏢 NW Realite Ltd - Data Analyst Assessment")
    print("📍 Professional Structured Implementation")
    print("🚀 Starting analysis...")
    print("=" * 60)
    main()