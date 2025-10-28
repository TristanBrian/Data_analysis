# src/analyzer.py
"""
Data analysis module for business insights - UPDATED FOR NEW COLUMN NAMES
"""

import pandas as pd
import numpy as np
import logging
from config.settings import OCCUPANCY_TARGET, COLLECTION_EFFICIENCY_TARGET

logger = logging.getLogger(__name__)

class DataAnalyzer:
    """Performs business analysis on the cleaned data"""
    
    def __init__(self, cleaned_data):
        self.data = cleaned_data
        self.analysis_results = {}
    
    def perform_complete_analysis(self):
        """Execute complete business analysis"""
        logger.info("Performing comprehensive business analysis...")
        
        try:
            # Filter for valid leases only
            valid_leases = self.data[self.data['valid_lease'] == 1]
            
            # 1. Portfolio Overview
            self.analysis_results['portfolio_overview'] = self._analyze_portfolio_overview(valid_leases)
            
            # 2. Location Performance
            self.analysis_results['location_performance'] = self._analyze_location_performance(valid_leases)
            
            # 3. Property Performance
            self.analysis_results['property_performance'] = self._analyze_property_performance(valid_leases)
            
            # 4. Occupancy Analysis
            self.analysis_results['occupancy_analysis'] = self._analyze_occupancy()
            
            # 5. Arrears Analysis
            self.analysis_results['arrears_analysis'] = self._analyze_arrears(valid_leases)
            
            # 6. Data Quality Assessment
            self.analysis_results['data_quality'] = self._assess_data_quality()
            
            logger.info("✅ Business analysis completed successfully")
            return self.analysis_results
            
        except Exception as e:
            logger.error(f"❌ Error in business analysis: {e}")
            raise
    
    def _analyze_portfolio_overview(self, valid_leases):
        """Analyze overall portfolio performance"""
        total_rent = valid_leases['rent_per_month'].sum()
        total_arrears = valid_leases['arrears'].sum()
        total_units = self.data['unit_id'].nunique()
        occupied_units = valid_leases['unit_id'].nunique()
        
        return {
            'total_monthly_rent': total_rent,
            'total_arrears': total_arrears,
            'total_units': total_units,
            'occupied_units': occupied_units,
            'overall_occupancy_rate': (occupied_units / total_units) * 100,
            'collection_efficiency': (1 - (total_arrears / total_rent)) * 100 if total_rent > 0 else 0,
            'average_rent_per_unit': valid_leases['rent_per_month'].mean(),
            'total_annual_rent': valid_leases['annual_rent'].sum()
        }
    
    def _analyze_location_performance(self, valid_leases):
        """Analyze performance by location"""
        # Use the correct column name for location
        location_column = 'location_name' if 'location_name' in valid_leases.columns else 'name_location'
        
        location_stats = valid_leases.groupby(location_column).agg({
            'rent_per_month': ['sum', 'mean', 'count'],
            'arrears': 'sum',
            'unit_id': 'nunique'
        }).round(2)
        
        # Flatten column names
        location_stats.columns = ['_'.join(col).strip() for col in location_stats.columns.values]
        location_stats = location_stats.reset_index()
        
        # Calculate additional metrics
        location_stats['arrears_percentage'] = (location_stats['arrears_sum'] / location_stats['rent_per_month_sum']) * 100
        location_stats['collection_efficiency'] = 100 - location_stats['arrears_percentage']
        
        return location_stats
    
    def _analyze_property_performance(self, valid_leases):
        """Analyze performance by property"""
        # Use the correct column name for property
        property_column = 'property_name' if 'property_name' in valid_leases.columns else 'name_property'
        location_column = 'location_name' if 'location_name' in valid_leases.columns else 'name_location'
        
        property_stats = valid_leases.groupby(property_column).agg({
            'rent_per_month': ['sum', 'mean', 'count'],
            'arrears': 'sum',
            'unit_id': 'nunique',
            location_column: 'first'
        }).round(2)
        
        # Flatten column names
        property_stats.columns = ['_'.join(col).strip() for col in property_stats.columns.values]
        property_stats = property_stats.reset_index()
        
        # Calculate additional metrics
        property_stats['arrears_percentage'] = (property_stats['arrears_sum'] / property_stats['rent_per_month_sum']) * 100
        property_stats['collection_efficiency'] = 100 - property_stats['arrears_percentage']
        
        return property_stats
    
    def _analyze_occupancy(self):
        """Analyze occupancy rates across properties"""
        # Use the correct column name for property
        property_column = 'property_name' if 'property_name' in self.data.columns else 'name_property'
        
        occupancy_by_property = self.data.groupby(property_column).agg({
            'unit_id': 'nunique',
            'valid_lease': 'sum'
        })
        occupancy_by_property['occupancy_rate'] = (occupancy_by_property['valid_lease'] / occupancy_by_property['unit_id']) * 100
        occupancy_by_property = occupancy_by_property.reset_index()
        
        # Identify underperforming properties
        underperformers = occupancy_by_property[occupancy_by_property['occupancy_rate'] < (OCCUPANCY_TARGET * 100)]
        
        return {
            'all_properties': occupancy_by_property,
            'underperformers': underperformers,
            'target_occupancy': OCCUPANCY_TARGET * 100
        }
    
    def _analyze_arrears(self, valid_leases):
        """Analyze arrears distribution and patterns"""
        # Use the correct column name for property
        property_column = 'property_name' if 'property_name' in valid_leases.columns else 'name_property'
        
        # Top properties by arrears
        top_arrears_properties = valid_leases.groupby(property_column)['arrears'].sum().nlargest(5)
        
        # Arrears distribution
        arrears_bins = pd.cut(valid_leases['arrears'], bins=[-np.inf, 0, 5000, 10000, np.inf], 
                             labels=['Credit', 'Low', 'Medium', 'High'])
        arrears_distribution = arrears_bins.value_counts()
        
        return {
            'top_arrears_properties': top_arrears_properties,
            'arrears_distribution': arrears_distribution,
            'total_arrears': valid_leases['arrears'].sum(),
            'average_arrears': valid_leases['arrears'].mean()
        }
    
    def _assess_data_quality(self):
        """Assess overall data quality"""
        total_records = len(self.data)
        valid_leases_count = self.data['valid_lease'].sum()
        invalid_leases_count = total_records - valid_leases_count
        
        # Data completeness - use correct column names
        email_column = 'tenant_email' if 'tenant_email' in self.data.columns else 'email'
        completeness = {
            'missing_emails': self.data[email_column].isna().sum(),
            'missing_dates': self.data['start_date'].isna().sum() + self.data['end_date'].isna().sum(),
            'negative_rents_fixed': len(self.data[self.data['rent_per_month'] < 0])
        }
        
        return {
            'total_records': total_records,
            'valid_leases': valid_leases_count,
            'invalid_leases': invalid_leases_count,
            'data_quality_score': (valid_leases_count / total_records) * 100,
            'completeness_issues': completeness
        }
    
    def get_key_insights(self):
        """Extract key business insights from analysis"""
        portfolio = self.analysis_results['portfolio_overview']
        occupancy = self.analysis_results['occupancy_analysis']
        arrears = self.analysis_results['arrears_analysis']
        
        insights = {
            'overall_occupancy': f"{portfolio['overall_occupancy_rate']:.1f}%",
            'collection_efficiency': f"{portfolio['collection_efficiency']:.1f}%",
            'total_arrears': f"KSh {portfolio['total_arrears']:,.0f}",
            'underperforming_properties': len(occupancy['underperformers']),
            'top_arrears_property': arrears['top_arrears_properties'].index[0] if len(arrears['top_arrears_properties']) > 0 else "None",
            'data_quality_score': f"{self.analysis_results['data_quality']['data_quality_score']:.1f}%"
        }
        
        return insights