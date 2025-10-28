"""
Create Power BI-style visualizations for NW Realite Dashboard
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

# Set up styling
plt.style.use('seaborn')
sns.set_palette("husl")

def create_dashboard_visualizations():
    """Create all required dashboard visualizations"""
    
    # Load data
    cleaned_data = pd.read_excel('outputs/cleaned_data/Cleaned_Data_YourName.xlsx')
    valid_leases = cleaned_data[cleaned_data['valid_lease'] == 1]
    
    # Determine column names
    location_col = 'location_name' if 'location_name' in cleaned_data.columns else 'name_location'
    property_col = 'property_name' if 'property_name' in cleaned_data.columns else 'name_property'
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('NW Realite - Property Performance Dashboard', fontsize=16, fontweight='bold')
    
    # 1. TOTAL RENT BILLED VS ARREARS BY LOCATION
    location_data = valid_leases.groupby(location_col).agg({
        'rent_per_month': 'sum',
        'arrears': 'sum'
    }).reset_index()
    
    x = range(len(location_data))
    width = 0.35
    
    bars1 = axes[0, 0].bar(x, location_data['rent_per_month'], width, 
                          label='Rent Billed', alpha=0.8, color='green')
    bars2 = axes[0, 0].bar([i + width for i in x], location_data['arrears'], width, 
                          label='Arrears', alpha=0.8, color='red')
    
    axes[0, 0].set_title('1. Total Rent Billed vs Arrears by Location', fontweight='bold')
    axes[0, 0].set_xlabel('Location')
    axes[0, 0].set_ylabel('Amount (KSh)')
    axes[0, 0].set_xticks([i + width/2 for i in x])
    axes[0, 0].set_xticklabels(location_data[location_col])
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Add value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            axes[0, 0].text(bar.get_x() + bar.get_width()/2., height + 1000,
                           f'KSh {height:,.0f}', ha='center', va='bottom', fontsize=9)
    
    # 2. OCCUPANCY RATE PER PROPERTY
    occupancy_data = cleaned_data.groupby(property_col).agg({
        'unit_id': 'nunique',
        'valid_lease': 'sum'
    })
    occupancy_data['occupancy_rate'] = (occupancy_data['valid_lease'] / occupancy_data['unit_id']) * 100
    
    colors = ['green' if rate >= 80 else 'orange' for rate in occupancy_data['occupancy_rate']]
    bars = axes[0, 1].bar(occupancy_data.index, occupancy_data['occupancy_rate'], 
                         color=colors, alpha=0.7)
    
    axes[0, 1].set_title('2. Occupancy Rate per Property', fontweight='bold')
    axes[0, 1].set_xlabel('Property')
    axes[0, 1].set_ylabel('Occupancy Rate (%)')
    axes[0, 1].tick_params(axis='x', rotation=45)
    axes[0, 1].axhline(y=80, color='red', linestyle='--', alpha=0.7, label='Target (80%)')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Add value labels
    for bar, value in zip(bars, occupancy_data['occupancy_rate']):
        axes[0, 1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                       f'{value:.1f}%', ha='center', va='bottom', fontweight='bold')
    
    # 3. TOP 3 PROPERTIES BY ARREARS
    top_arrears = valid_leases.groupby(property_col)['arrears'].sum().nlargest(3)
    
    bars = axes[1, 0].bar(top_arrears.index, top_arrears.values, color='red', alpha=0.7)
    axes[1, 0].set_title('3. Top 3 Properties by Arrears', fontweight='bold')
    axes[1, 0].set_xlabel('Property')
    axes[1, 0].set_ylabel('Total Arrears (KSh)')
    axes[1, 0].tick_params(axis='x', rotation=45)
    axes[1, 0].grid(True, alpha=0.3)
    
    # Add value labels
    for bar, value in zip(bars, top_arrears.values):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 500, 
                       f'KSh {value:,.0f}', ha='center', va='bottom', fontweight='bold')
    
    # 4. AVERAGE MONTHLY RENT BY PROPERTY
    avg_rent = valid_leases.groupby(property_col)['rent_per_month'].mean()
    
    bars = axes[1, 1].bar(avg_rent.index, avg_rent.values, color='blue', alpha=0.7)
    axes[1, 1].set_title('4. Average Monthly Rent by Property', fontweight='bold')
    axes[1, 1].set_xlabel('Property')
    axes[1, 1].set_ylabel('Average Rent (KSh)')
    axes[1, 1].tick_params(axis='x', rotation=45)
    axes[1, 1].grid(True, alpha=0.3)
    
    # Add value labels
    for bar, value in zip(bars, avg_rent.values):
        axes[1, 1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1000, 
                       f'KSh {value:,.0f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('outputs/dashboards/Dashboard_Visualizations_YourName.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✅ Dashboard Visualizations Created!")
    print("📊 Saved as: outputs/dashboards/Dashboard_Visualizations_YourName.png")

if __name__ == "__main__":
    create_dashboard_visualizations()
