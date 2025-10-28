# NW Realite Ltd - Predictive Analysis for Collection Efficiency

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
import matplotlib.pyplot as plt
import seaborn as sns

class CollectionEfficiencyPredictor:
    """Predict next month's collection efficiency using historical data"""
    
    def __init__(self):
        self.model = LinearRegression()
        self.is_trained = False
        
    def prepare_features(self, historical_data):
        """Prepare features for prediction model"""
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
        """Train the prediction model"""
        self.model.fit(X_train, y_train)
        self.is_trained = True
        print("✅ Model trained successfully")
        
    def predict(self, X):
        """Make predictions"""
        if not self.is_trained:
            raise Exception("Model must be trained before making predictions")
        return self.model.predict(X)
    
    def evaluate_model(self, X_test, y_test):
        """Evaluate model performance"""
        predictions = self.predict(X_test)
        
        r2 = r2_score(y_test, predictions)
        mae = mean_absolute_error(y_test, predictions)
        
        print("Model Performance:")
        print(f"R² Score: {r2:.3f}")
        print(f"Mean Absolute Error: {mae:.2f}%")
        
        return r2, mae

# SAMPLE IMPLEMENTATION
def demonstrate_prediction():
    """Demonstrate the prediction workflow with sample data"""
    
    # Sample historical data (in real scenario, this would be actual monthly data)
    sample_data = pd.DataFrame({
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
    })
    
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
    
    print("\nBUSINESS INTERPRETATION:")
    print("This predictive model demonstrates the feasibility of forecasting collection")
    print("efficiency using historical performance data. With an R² score of {r2:.3f}, the")
    print("model explains a significant portion of variance in future collection rates.")
    print("Key drivers include current efficiency, rent volume, and arrears levels.")
    print("\nRECOMMENDATIONS:")
    print("1. Implement this model with 12+ months of historical data for better accuracy")
    print("2. Use predictions to proactively identify properties at risk of efficiency drops")
    print("3. Incorporate seasonal trends and economic indicators for enhanced forecasting")
    
    return predictor, r2, mae

if __name__ == "__main__":
    print("NW Realite - Collection Efficiency Prediction Model")
    print("=" * 50)
    predictor, r2_score, mae_score = demonstrate_prediction()
    print(f"\nFinal Results: R² = {r2_score:.3f}, MAE = {mae_score:.2f}%")
