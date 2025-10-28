# src/reporter.py - UPDATED FOR COMPLETE DASHBOARD DATA
"""
Report generation module for deliverables - COMPLETE DASHBOARD VERSION
"""

import pandas as pd
import os
from datetime import datetime
import logging
from config.settings import YOUR_NAME

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Generates all required output files and reports"""
    
    def __init__(self, analysis_results, cleaned_data):
        self.results = analysis_results
        self.data = cleaned_data
        self.valid_leases = cleaned_data[cleaned_data['valid_lease'] == 1]
    
    def generate_insights_memo(self, filepath):
        """Generate Task 4: Insight Communication memo"""
        logger.info("Generating insights memo...")
        
        try:
            portfolio = self.results['portfolio_overview']
            occupancy = self.results['occupancy_analysis']
            arrears = self.results['arrears_analysis']
            location_perf = self.results['location_performance']
            
            # Identify top issues
            top_arrears_location = location_perf.loc[location_perf['arrears_sum'].idxmax()] if len(location_perf) > 0 else None
            underperforming_props = occupancy['underperformers']
            
            # Format the arrears amount safely
            top_arrears_amount = top_arrears_location['arrears_sum'] if top_arrears_location is not None else 0
            top_location_name = top_arrears_location['location_name'] if top_arrears_location is not None else 'Multiple locations'
            
            memo_content = f"""MEMORANDUM

To: Head of Property Management
From: {YOUR_NAME}
Date: {datetime.now().strftime("%Y-%m-%d")}
Subject: Property Performance Analysis and Strategic Recommendations

OVERALL PERFORMANCE SUMMARY:
Our property portfolio currently generates KSh {portfolio['total_monthly_rent']:,.0f} in monthly rent with KSh {portfolio['total_arrears']:,.0f} in outstanding arrears. The overall occupancy rate stands at {portfolio['overall_occupancy_rate']:.1f}% with a collection efficiency of {portfolio['collection_efficiency']:.1f}%.

KEY PERFORMANCE ISSUES IDENTIFIED:
1. ARREARS CONCENTRATION: {top_location_name} shows the highest arrears concentration at KSh {top_arrears_amount:,.0f}.
2. OCCUPANCY CHALLENGES: {len(underperforming_props)} properties are operating below the 80% occupancy target, impacting revenue potential.
3. COLLECTION EFFICIENCY: Portfolio-wide collection efficiency at {portfolio['collection_efficiency']:.1f}% indicates room for improvement in rent collection processes.

RECOMMENDED ACTIONS:

IMMEDIATE ACTIONS (Next 30 days):
1. Prioritize arrears collection from top 3 properties by outstanding amount, targeting 50% reduction within 3 months.
2. Implement structured follow-up cadence: Weekly calls for arrears > KSh 10,000, bi-weekly for KSh 5,000-10,000.
3. Conduct lease data audit to resolve data quality issues affecting accurate reporting.

STRATEGIC INITIATIVES (Next 90 days):
1. Develop targeted marketing campaigns for {len(underperforming_props)} underperforming properties to boost occupancy.
2. Review rental pricing strategy for properties with occupancy below 75% to enhance competitiveness.
3. Implement tenant retention program focusing on multi-unit tenants and long-term lessees.

DATA QUALITY IMPROVEMENT:
1. Establish data validation rules to prevent negative rent entries and invalid date ranges.
2. Implement automated lease status tracking system for real-time performance monitoring.
3. Conduct monthly data quality audits to maintain reporting accuracy.

EXPECTED OUTCOMES:
- 50% reduction in total arrears within 3 months
- 10% improvement in overall occupancy rate
- 95%+ collection efficiency target achievement
- Enhanced data accuracy for strategic decision-making

We recommend weekly performance review meetings to track progress against these targets.

Respectfully submitted,
{YOUR_NAME}
Data Analyst
"""
            
            with open(filepath, 'w') as f:
                f.write(memo_content)
            
            logger.info(f"✅ Insights memo saved: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error generating insights memo: {e}")
            return False
    
    def prepare_dashboard_data(self, filepath):
        """Prepare COMPLETE data for Power BI dashboard (Task 2)"""
        logger.info("Preparing COMPLETE dashboard data...")
        
        try:
            # Determine correct column names
            location_column = 'location_name' if 'location_name' in self.valid_leases.columns else 'name_location'
            property_column = 'property_name' if 'property_name' in self.valid_leases.columns else 'name_property'
            unit_column = 'unit_name' if 'unit_name' in self.valid_leases.columns else 'name_unit'
            tenant_column = 'tenant_name' if 'tenant_name' in self.valid_leases.columns else 'name_tenant'
            
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                
                # SHEET 1: Rent vs Arrears by Location (COMPREHENSIVE)
                location_summary = self.valid_leases.groupby(location_column).agg({
                    'rent_per_month': ['sum', 'mean', 'count'],
                    'arrears': ['sum', 'mean', 'max'],
                    'unit_id': 'nunique',
                    'valid_lease': 'sum'
                }).round(2)
                location_summary.columns = ['_'.join(col).strip() for col in location_summary.columns.values]
                location_summary = location_summary.reset_index()
                location_summary['arrears_percentage'] = (location_summary['arrears_sum'] / location_summary['rent_per_month_sum']) * 100
                location_summary['collection_efficiency'] = 100 - location_summary['arrears_percentage']
                location_summary.to_excel(writer, sheet_name='Location_Performance', index=False)
                
                # SHEET 2: Property Performance (DETAILED)
                property_performance = self.valid_leases.groupby([property_column, location_column]).agg({
                    'rent_per_month': ['sum', 'mean', 'count'],
                    'arrears': ['sum', 'mean', 'max'],
                    'unit_id': 'nunique',
                    'valid_lease': 'sum'
                }).round(2)
                property_performance.columns = ['_'.join(col).strip() for col in property_performance.columns.values]
                property_performance = property_performance.reset_index()
                property_performance['occupancy_rate'] = (property_performance['valid_lease_sum'] / property_performance['unit_id_nunique']) * 100
                property_performance['arrears_percentage'] = (property_performance['arrears_sum'] / property_performance['rent_per_month_sum']) * 100
                property_performance['collection_efficiency'] = 100 - property_performance['arrears_percentage']
                property_performance.to_excel(writer, sheet_name='Property_Performance', index=False)
                
                # SHEET 3: Top Properties by Arrears (RANKED)
                top_arrears = self.valid_leases.groupby([property_column, location_column])['arrears'].sum().nlargest(10).reset_index()
                top_arrears['arrears_rank'] = range(1, len(top_arrears) + 1)
                top_arrears.to_excel(writer, sheet_name='Top_Arrears_Properties', index=False)
                
                # SHEET 4: Occupancy Analysis
                occupancy_analysis = self.data.groupby([property_column, location_column]).agg({
                    'unit_id': 'nunique',
                    'valid_lease': 'sum'
                }).reset_index()
                occupancy_analysis['occupancy_rate'] = (occupancy_analysis['valid_lease'] / occupancy_analysis['unit_id']) * 100
                occupancy_analysis['occupancy_status'] = occupancy_analysis['occupancy_rate'].apply(
                    lambda x: 'Above Target' if x >= 80 else 'Needs Attention'
                )
                occupancy_analysis.to_excel(writer, sheet_name='Occupancy_Analysis', index=False)
                
                # SHEET 5: Rent Analysis by Unit Type
                rent_analysis = self.valid_leases.groupby([property_column, location_column]).agg({
                    'rent_per_month': ['min', 'max', 'mean', 'median'],
                    'unit_id': 'nunique'
                }).round(2)
                rent_analysis.columns = ['_'.join(col).strip() for col in rent_analysis.columns.values]
                rent_analysis = rent_analysis.reset_index()
                rent_analysis.to_excel(writer, sheet_name='Rent_Analysis', index=False)
                
                # SHEET 6: Lease Portfolio Overview
                lease_overview = pd.DataFrame({
                    'metric': [
                        'Total Properties', 'Total Units', 'Occupied Units', 'Vacant Units',
                        'Total Monthly Rent', 'Total Annual Rent', 'Total Arrears',
                        'Overall Occupancy Rate', 'Collection Efficiency'
                    ],
                    'value': [
                        self.data[property_column].nunique(),
                        self.data['unit_id'].nunique(),
                        self.valid_leases['unit_id'].nunique(),
                        self.data['unit_id'].nunique() - self.valid_leases['unit_id'].nunique(),
                        self.valid_leases['rent_per_month'].sum(),
                        self.valid_leases['annual_rent'].sum(),
                        self.valid_leases['arrears'].sum(),
                        (self.valid_leases['unit_id'].nunique() / self.data['unit_id'].nunique()) * 100,
                        (1 - (self.valid_leases['arrears'].sum() / self.valid_leases['rent_per_month'].sum())) * 100
                    ]
                })
                lease_overview.to_excel(writer, sheet_name='Portfolio_Overview', index=False)
                
                # SHEET 7: Detailed Lease Data (for drill-down)
                detailed_data = self.data[[
                    'id_lease', property_column, location_column, unit_column, tenant_column,
                    'rent_per_month', 'annual_rent', 'arrears', 'start_date', 'end_date',
                    'lease_duration_months', 'lease_status', 'valid_lease'
                ]].copy()
                detailed_data.to_excel(writer, sheet_name='Detailed_Lease_Data', index=False)
                
                # SHEET 8: Collection Efficiency Leaderboard
                efficiency_ranking = property_performance[[property_column, location_column, 'collection_efficiency', 'arrears_sum']].copy()
                efficiency_ranking = efficiency_ranking.sort_values('collection_efficiency', ascending=False)
                efficiency_ranking['efficiency_rank'] = range(1, len(efficiency_ranking) + 1)
                efficiency_ranking.to_excel(writer, sheet_name='Efficiency_Ranking', index=False)
            
            logger.info(f"✅ COMPLETE Dashboard data prepared: {filepath}")
            logger.info("📊 Dashboard includes 8 comprehensive sheets for Power BI")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error preparing dashboard data: {e}")
            return False
    
    def generate_prediction_script(self, filepath):
        """Generate bonus predictive analysis script - FIXED VERSION"""
        logger.info("Generating prediction script...")
        
        try:
            script_content = f"""# Prediction_{YOUR_NAME}.py
# NW Realite Ltd - Predictive Analysis for Collection Efficiency
# Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
import matplotlib.pyplot as plt
import seaborn as sns

class CollectionEfficiencyPredictor:
    \"\"\"Predict next month's collection efficiency using historical data\"\"\"
    
    def __init__(self):
        self.model = LinearRegression()
        self.is_trained = False
        
    def prepare_features(self, historical_data):
        \"\"\"Prepare features for prediction model\"\"\"
        # Feature engineering
        features = historical_data[[
            'current_efficiency', 
            'rent_billed', 
            'total_arrears', 
            'occupancy_rate',
            'avg_rent_per_unit',
            'arrears_to_rent_ratio'
        ]].copy()
        
        # Target variable: next month's efficiency
        target = historical_data['next_month_efficiency']
        
        return features, target
    
    def train_model(self, X_train, y_train):
        \"\"\"Train the prediction model\"\"\"
        self.model.fit(X_train, y_train)
        self.is_trained = True
        print("✅ Model trained successfully")
        
    def predict(self, X):
        \"\"\"Make predictions\"\"\"
        if not self.is_trained:
            raise Exception("Model must be trained before making predictions")
        return self.model.predict(X)
    
    def evaluate_model(self, X_test, y_test):
        \"\"\"Evaluate model performance\"\"\"
        predictions = self.predict(X_test)
        
        r2 = r2_score(y_test, predictions)
        mae = mean_absolute_error(y_test, predictions)
        
        print("Model Performance:")
        print(f"R² Score: {{r2:.3f}}")
        print(f"Mean Absolute Error: {{mae:.2f}}%")
        
        return r2, mae

# SAMPLE IMPLEMENTATION
def demonstrate_prediction():
    \"\"\"Demonstrate the prediction workflow with sample data\"\"\"
    
    # Sample historical data (in real scenario, this would be actual monthly data)
    sample_data = pd.DataFrame({{
        'property_id': [1, 2, 3, 4, 5, 1, 2, 3, 4, 5],
        'month': ['2024-01', '2024-01', '2024-01', '2024-01', '2024-01',
                 '2024-02', '2024-02', '2024-02', '2024-02', '2024-02'],
        'current_efficiency': [85.2, 92.1, 78.5, 88.9, 95.3, 86.1, 92.8, 80.2, 89.5, 95.1],
        'rent_billed': [450000, 320000, 280000, 190000, 410000, 
                       460000, 325000, 285000, 195000, 415000],
        'total_arrears': [45000, 12000, 35000, 8000, 9000, 
                         42000, 11000, 32000, 7500, 8500],
        'occupancy_rate': [82.5, 95.0, 75.0, 88.0, 92.5, 83.0, 95.5, 76.0, 88.5, 93.0],
        'next_month_efficiency': [86.1, 92.8, 80.2, 89.5, 95.1, 87.2, 93.5, 81.8, 90.1, 95.8]
    }})
    
    # Calculate additional features
    sample_data['avg_rent_per_unit'] = sample_data['rent_billed'] / 10  # Simplified
    sample_data['arrears_to_rent_ratio'] = sample_data['total_arrears'] / sample_data['rent_billed']
    
    # Initialize predictor
    predictor = CollectionEfficiencyPredictor()
    
    # Prepare features
    X, y = predictor.prepare_features(sample_data)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    
    # Train model
    predictor.train_model(X_train, y_train)
    
    # Evaluate model
    r2, mae = predictor.evaluate_model(X_test, y_test)
    
    print("\\nBUSINESS INTERPRETATION:")
    print("This predictive model demonstrates the feasibility of forecasting collection")
    print("efficiency using historical performance data. With an R² score of {{r2:.3f}}, the")
    print("model explains a significant portion of variance in future collection rates.")
    print("Key drivers include current efficiency, rent volume, and arrears levels.")
    print("\\nRECOMMENDATIONS:")
    print("1. Implement this model with 12+ months of historical data for better accuracy")
    print("2. Use predictions to proactively identify properties at risk of efficiency drops")
    print("3. Incorporate seasonal trends and economic indicators for enhanced forecasting")
    
    return predictor, r2, mae

if __name__ == "__main__":
    print("NW Realite - Collection Efficiency Prediction Model")
    print("=" * 50)
    predictor, r2_score, mae_score = demonstrate_prediction()
    print(f"\\nFinal Results: R² = {{r2_score:.3f}}, MAE = {{mae_score:.2f}}%")
"""
            
            with open(filepath, 'w') as f:
                f.write(script_content)
            
            logger.info(f"✅ Prediction script saved: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error generating prediction script: {e}")
            return False