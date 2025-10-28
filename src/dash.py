"""
Create EXACT Power BI dashboard data as required in Task 2
"""

import pandas as pd
import os
import sys
from datetime import datetime

# Add config to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config.settings import YOUR_NAME

def create_exact_dashboard_data():
    """Create the exact 4 datasets needed for Power BI dashboard"""
    print('🎯 CREATING EXACT DASHBOARD DATA AS REQUIRED...')
    
    try:
        # Load cleaned data
        cleaned_data_path = '../outputs/cleaned_data/Cleaned_Data_YourName.xlsx'
        if not os.path.exists(cleaned_data_path):
            print(f"❌ Cleaned data file not found: {cleaned_data_path}")
            print("Please run the main analysis first: python run_analysis.py")
            return False
        
        cleaned_data = pd.read_excel(cleaned_data_path)
        valid_leases = cleaned_data[cleaned_data['valid_lease'] == 1]
        
        print(f"✅ Loaded data: {len(cleaned_data)} total records, {len(valid_leases)} valid leases")
        
        # Determine column names
        location_col = 'location_name' if 'location_name' in cleaned_data.columns else 'name_location'
        property_col = 'property_name' if 'property_name' in cleaned_data.columns else 'name_property'
        
        print(f"Using columns: Location='{location_col}', Property='{property_col}'")
        
        # 1. TOTAL RENT BILLED VS ARREARS BY LOCATION (EXACT REQUIREMENT)
        print("Creating: Total Rent Billed vs Arrears by Location...")
        rent_arrears_location = valid_leases.groupby(location_col).agg({
            'rent_per_month': 'sum',
            'arrears': 'sum'
        }).reset_index()
        rent_arrears_location.columns = ['Location', 'Total_Rent_Billed', 'Total_Arrears']
        print(f"   Locations: {list(rent_arrears_location['Location'])}")
        
        # 2. OCCUPANCY RATE PER PROPERTY (EXACT REQUIREMENT)
        print("Creating: Occupancy Rate per Property...")
        occupancy_property = cleaned_data.groupby(property_col).agg({
            'unit_id': 'nunique',
            'valid_lease': 'sum'
        }).reset_index()
        occupancy_property['Occupancy_Rate_Percent'] = (occupancy_property['valid_lease'] / occupancy_property['unit_id']) * 100
        occupancy_property.columns = ['Property', 'Total_Units', 'Occupied_Units', 'Occupancy_Rate_Percent']
        print(f"   Properties: {list(occupancy_property['Property'])}")
        
        # 3. TOP 3 PROPERTIES BY ARREARS (EXACT REQUIREMENT)
        print("Creating: Top 3 Properties by Arrears...")
        top3_arrears = valid_leases.groupby(property_col)['arrears'].sum().nlargest(3).reset_index()
        top3_arrears.columns = ['Property', 'Total_Arrears']
        top3_arrears['Rank'] = range(1, len(top3_arrears) + 1)
        print(f"   Top 3: {list(top3_arrears['Property'])}")
        
        # 4. AVERAGE MONTHLY RENT BY PROPERTY (EXACT REQUIREMENT)
        print("Creating: Average Monthly Rent by Property...")
        avg_rent_property = valid_leases.groupby(property_col)['rent_per_month'].mean().round(2).reset_index()
        avg_rent_property.columns = ['Property', 'Average_Monthly_Rent']
        print(f"   Properties: {list(avg_rent_property['Property'])}")
        
        # Create COMPREHENSIVE Power BI dataset
        output_path = '../outputs/dashboards/Dashboard_YourName_PowerBI_Ready.xlsx'
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            
            # Sheet 1: Rent vs Arrears by Location
            rent_arrears_location.to_excel(writer, sheet_name='1_Rent_Arrears_Location', index=False)
            
            # Sheet 2: Occupancy Rate per Property  
            occupancy_property.to_excel(writer, sheet_name='2_Occupancy_Rate_Property', index=False)
            
            # Sheet 3: Top 3 Properties by Arrears
            top3_arrears.to_excel(writer, sheet_name='3_Top3_Arrears_Properties', index=False)
            
            # Sheet 4: Average Monthly Rent by Property
            avg_rent_property.to_excel(writer, sheet_name='4_Avg_Rent_Property', index=False)
            
            # Sheet 5: Dashboard Instructions
            instructions = pd.DataFrame({
                'Step': ['1', '2', '3', '4'],
                'Visualization': [
                    'Total Rent Billed vs Arrears by Location',
                    'Occupancy Rate per Property', 
                    'Top 3 Properties by Arrears',
                    'Average Monthly Rent by Property'
                ],
                'Chart Type': [
                    'Clustered Bar Chart (Rent + Arrears bars)',
                    'Gauge Chart or Bar Chart with 80% target line',
                    'Horizontal Bar Chart (Top 3 only)',
                    'Bar Chart sorted by rent amount'
                ],
                'Data Source': [
                    '1_Rent_Arrears_Location sheet',
                    '2_Occupancy_Rate_Property sheet', 
                    '3_Top3_Arrears_Properties sheet',
                    '4_Avg_Rent_Property sheet'
                ]
            })
            instructions.to_excel(writer, sheet_name='0_PowerBI_Instructions', index=False)

        print('')
        print('✅ EXACT DASHBOARD DATA CREATED SUCCESSFULLY!')
        print(f'📁 File: {output_path}')
        print('')
        print('🎯 POWER BI DASHBOARD INSTRUCTIONS:')
        print('1. Open Power BI Desktop')
        print('2. Import: Dashboard_YourName_PowerBI_Ready.xlsx')
        print('3. Create these 4 visualizations:')
        print('   - Clustered Bar: Total Rent vs Arrears by Location')
        print('   - Gauge/Bar: Occupancy Rate per Property (add 80% target)')
        print('   - Horizontal Bar: Top 3 Properties by Arrears') 
        print('   - Bar: Average Monthly Rent by Property')
        print('4. Add titles and labels as specified in PDF')
        print('5. Save as: Dashboard_YourName.pbix')
        print('')
        print('📊 DATA SUMMARY:')
        print(f'   - Locations: {len(rent_arrears_location)}')
        print(f'   - Properties: {len(occupancy_property)}')
        print(f'   - Top 3 Arrears Properties: {len(top3_arrears)}')
        print(f'   - Average Rent Properties: {len(avg_rent_property)}')
        
        return True
        
    except Exception as e:
        print(f'❌ Error creating dashboard data: {e}')
        return False

if __name__ == "__main__":
    create_exact_dashboard_data()