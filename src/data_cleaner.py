# src/data_cleaner.py - SIMPLIFIED WORKING VERSION
"""
Data cleaning and transformation module - SIMPLIFIED VERSION
"""

import pandas as pd
import numpy as np
from datetime import datetime
import logging
from config.settings import CURRENT_DATE

logger = logging.getLogger(__name__)

class DataCleaner:
    """Handles data cleaning and feature engineering"""
    
    def __init__(self, data_loader):
        self.loader = data_loader
        self.cleaning_log = []
    
    def clean_data(self):
        """Execute complete data cleaning pipeline"""
        logger.info("Starting data cleaning pipeline...")
        
        try:
            # Create copies to avoid modifying original data
            leases_clean = self.loader.leases.copy()
            
            # Document cleaning steps
            self.cleaning_log.append({
                'step': 'Initialization',
                'timestamp': datetime.now(),
                'details': 'Data cleaning pipeline started'
            })
            
            # 1. Fix negative rent values
            negative_rents = leases_clean[leases_clean['rent_per_month'] < 0]
            if not negative_rents.empty:
                leases_clean['rent_per_month'] = leases_clean['rent_per_month'].abs()
                self.cleaning_log.append({
                    'step': 'Negative Rent Fix',
                    'timestamp': datetime.now(),
                    'details': f'Fixed {len(negative_rents)} negative rent values'
                })
            
            # 2. Calculate lease duration
            leases_clean['lease_duration_months'] = leases_clean.apply(
                lambda x: self._calculate_lease_duration(x['start_date'], x['end_date']), 
                axis=1
            )
            
            # 3. Determine lease status
            leases_clean['lease_status'] = leases_clean.apply(
                self._determine_lease_status, 
                axis=1
            )
            
            # 4. Valid lease flag
            leases_clean['valid_lease'] = leases_clean.apply(
                self._determine_valid_lease, 
                axis=1
            )
            
            # 5. Annual rent calculation
            leases_clean['annual_rent'] = leases_clean['rent_per_month'] * 12
            
            self.cleaning_log.append({
                'step': 'Feature Engineering',
                'timestamp': datetime.now(),
                'details': 'Added calculated columns: lease_duration_months, lease_status, valid_lease, annual_rent'
            })
            
            # Merge all data with explicit column selection to avoid conflicts
            merged_data = self._safe_merge_datasets(leases_clean)
            
            logger.info("✅ Data cleaning completed successfully")
            return merged_data
            
        except Exception as e:
            logger.error(f"❌ Error in data cleaning: {e}")
            raise
    
    def _calculate_lease_duration(self, start_date, end_date):
        """Calculate lease duration in months"""
        if pd.isna(start_date):
            return 0
        
        end_date = end_date if pd.notna(end_date) else CURRENT_DATE
        
        # Handle cases where end_date is before start_date
        if end_date < start_date:
            return 0
            
        return (end_date - start_date).days // 30
    
    def _determine_lease_status(self, row):
        """Determine the status of a lease"""
        if pd.isna(row['start_date']):
            return 'invalid'
        elif pd.notna(row['end_date']) and row['end_date'] < row['start_date']:
            return 'invalid'
        elif pd.isna(row['end_date']) and row['start_date'] <= CURRENT_DATE:
            return 'ongoing'
        elif pd.notna(row['end_date']) and row['end_date'] < CURRENT_DATE:
            return 'expired'
        elif row['start_date'] > CURRENT_DATE:
            return 'future'
        else:
            return 'ongoing'
    
    def _determine_valid_lease(self, row):
        """Determine if a lease is valid"""
        if pd.isna(row['start_date']):
            return 0
        elif pd.notna(row['end_date']) and row['end_date'] < row['start_date']:
            return 0
        elif pd.isna(row['end_date']) and row['start_date'] <= CURRENT_DATE:
            return 1
        elif pd.notna(row['end_date']) and row['start_date'] <= row['end_date']:
            return 1
        else:
            return 0
    
    def _safe_merge_datasets(self, leases_clean):
        """Safe merge approach to avoid column conflicts"""
        # Create copies with renamed columns
        units_renamed = self.loader.units.rename(columns={
            'id': 'unit_id_orig',
            'name': 'unit_name', 
            'size': 'unit_size'
        })
        
        properties_renamed = self.loader.properties.rename(columns={
            'id': 'property_id_orig', 
            'name': 'property_name'
        })
        
        locations_renamed = self.loader.locations.rename(columns={
            'id': 'location_id_orig',
            'name': 'location_name'
        })
        
        tenants_renamed = self.loader.tenants.rename(columns={
            'id': 'tenant_id_orig',
            'name': 'tenant_name',
            'email': 'tenant_email'
        })
        
        # Step-by-step merging with explicit column mapping
        merged_data = leases_clean.merge(
            units_renamed, 
            left_on='unit_id', 
            right_on='unit_id_orig'
        )
        
        merged_data = merged_data.merge(
            properties_renamed,
            left_on='property_id', 
            right_on='property_id_orig'
        )
        
        merged_data = merged_data.merge(
            locations_renamed,
            left_on='location_id', 
            right_on='location_id_orig'
        )
        
        merged_data = merged_data.merge(
            tenants_renamed,
            left_on='tenant_id', 
            right_on='tenant_id_orig'
        )
        
        # Drop the temporary ID columns
        columns_to_drop = ['unit_id_orig', 'property_id_orig', 'location_id_orig', 'tenant_id_orig']
        for col in columns_to_drop:
            if col in merged_data.columns:
                merged_data = merged_data.drop(columns=[col])
        
        return merged_data
    
    def get_cleaning_report(self):
        """Generate a cleaning report"""
        return pd.DataFrame(self.cleaning_log)