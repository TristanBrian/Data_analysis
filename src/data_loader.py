# src/data_loader.py
"""
Data loading module for NW Realite analysis
"""

import pandas as pd
import logging
from src.database_importer import DatabaseImporter

logger = logging.getLogger(__name__)

class DataLoader:
    """Handles loading data from various sources"""
    
    def __init__(self):
        self.importer = DatabaseImporter()
        self.locations = None
        self.properties = None
        self.units = None
        self.tenants = None
        self.leases = None
    
    def load_data(self, source_type="sql", source_path=None):
        """
        Load data from specified source
        """
        logger.info(f"Loading data from {source_type} source...")
        
        try:
            if source_type == "sql":
                tables = self.importer.import_from_sql_dump(source_path)
            else:
                raise ValueError(f"Unsupported source type: {source_type}")
            
            # Assign to class attributes
            self.locations = tables.get('locations')
            self.properties = tables.get('properties')
            self.units = tables.get('units')
            self.tenants = tables.get('tenants')
            self.leases = tables.get('leases')
            
            logger.info("✅ Data loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error loading data: {e}")
            return False
    
    def get_data_summary(self):
        """Get summary of loaded data"""
        if self.leases is None:
            return "No data loaded"
        
        summary = {
            'locations': len(self.locations) if self.locations is not None else 0,
            'properties': len(self.properties) if self.properties is not None else 0,
            'units': len(self.units) if self.units is not None else 0,
            'tenants': len(self.tenants) if self.tenants is not None else 0,
            'leases': len(self.leases) if self.leases is not None else 0
        }
        
        return summary
    
    def validate_data(self):
        """Perform basic data validation"""
        issues = []
        
        if self.leases is not None:
            # Check for negative rents
            negative_rents = self.leases[self.leases['rent_per_month'] < 0]
            if len(negative_rents) > 0:
                issues.append(f"Found {len(negative_rents)} leases with negative rent")
            
            # Check for invalid date ranges
            invalid_dates = self.leases[self.leases['end_date'] < self.leases['start_date']]
            if len(invalid_dates) > 0:
                issues.append(f"Found {len(invalid_dates)} leases with invalid date ranges")
        
        if self.tenants is not None:
            # Check for missing emails
            missing_emails = self.tenants[self.tenants['email'].isna()]
            if len(missing_emails) > 0:
                issues.append(f"Found {len(missing_emails)} tenants with missing emails")
        
        return issues