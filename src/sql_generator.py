# src/sql_generator.py
"""
SQL query generation module
"""

import pandas as pd
from datetime import datetime
import logging
from config.settings import YOUR_NAME

logger = logging.getLogger(__name__)

class SQLGenerator:
    """Generates SQL queries for the assessment"""
    
    def __init__(self):
        self.queries = {}
    
    def generate_all_queries(self):
        """Generate all required SQL queries"""
        logger.info("Generating SQL queries...")
        
        try:
            # Query 1: Properties with occupancy below 80%
            self.queries['occupancy_underperformers'] = self._query_occupancy_underperformers()
            
            # Query 2: Total arrears by location
            self.queries['arrears_by_location'] = self._query_arrears_by_location()
            
            # Query 3: Top 3 properties by collection efficiency
            self.queries['collection_efficiency'] = self._query_collection_efficiency()
            
            # Query 4: Invalid leases
            self.queries['invalid_leases'] = self._query_invalid_leases()
            
            # Query 5: Multi-unit tenants
            self.queries['multi_unit_tenants'] = self._query_multi_unit_tenants()
            
            logger.info("✅ SQL queries generated successfully")
            return self.queries
            
        except Exception as e:
            logger.error(f"❌ Error generating SQL queries: {e}")
            raise
    
    def _query_occupancy_underperformers(self):
        """Query 1: Properties with occupancy below 80%"""
        return """
-- 1. Properties with occupancy below 80%
SELECT 
    p.id as property_id,
    p.name as property_name,
    ROUND(
        (COUNT(DISTINCT CASE WHEN l.valid_lease = 1 THEN u.id END) / 
         COUNT(DISTINCT u.id)) * 100, 2
    ) as occupancy_rate
FROM properties p
LEFT JOIN units u ON p.id = u.property_id
LEFT JOIN (
    SELECT unit_id,
        CASE 
            WHEN end_date < start_date THEN 0
            WHEN end_date IS NULL AND start_date <= CURDATE() THEN 1
            WHEN start_date <= end_date THEN 1
            ELSE 0
        END as valid_lease
    FROM leases
) l ON u.id = l.unit_id
GROUP BY p.id, p.name
HAVING occupancy_rate < 80
ORDER BY occupancy_rate ASC;
"""
    
    def _query_arrears_by_location(self):
        """Query 2: Total arrears by location"""
        return """
-- 2. Total arrears per location
SELECT 
    loc.name as location,
    COALESCE(SUM(l.arrears), 0) as total_arrears
FROM locations loc
LEFT JOIN properties p ON loc.id = p.location_id
LEFT JOIN units u ON p.id = u.property_id
LEFT JOIN leases l ON u.id = l.unit_id
GROUP BY loc.id, loc.name
ORDER BY total_arrears DESC;
"""
    
    def _query_collection_efficiency(self):
        """Query 3: Top 3 properties by collection efficiency"""
        return """
-- 3. Top 3 properties by collection efficiency
WITH property_metrics AS (
    SELECT 
        p.id as property_id,
        p.name as property_name,
        SUM(CASE 
            WHEN l.end_date < l.start_date THEN 0
            WHEN l.end_date IS NULL AND l.start_date <= CURDATE() THEN 1
            WHEN l.start_date <= l.end_date THEN 1
            ELSE 0
        END = 1 THEN l.rent_per_month ELSE 0 END) as total_rent,
        SUM(CASE 
            WHEN l.end_date < l.start_date THEN 0
            WHEN l.end_date IS NULL AND l.start_date <= CURDATE() THEN 1
            WHEN l.start_date <= l.end_date THEN 1
            ELSE 0
        END = 1 THEN l.arrears ELSE 0 END) as total_arrears
    FROM properties p
    LEFT JOIN units u ON p.id = u.property_id
    LEFT JOIN leases l ON u.id = l.unit_id
    GROUP BY p.id, p.name
)
SELECT 
    property_id,
    property_name,
    CASE 
        WHEN total_rent = 0 THEN 0
        ELSE ROUND((1 - (total_arrears / NULLIF(total_rent, 0))) * 100, 2)
    END as collection_efficiency
FROM property_metrics
ORDER BY collection_efficiency DESC
LIMIT 3;
"""
    
    def _query_invalid_leases(self):
        """Query 4: Invalid/dirty leases"""
        return """
-- 4. Invalid/dirty leases (negative rent or invalid dates)
SELECT 
    l.id as lease_id,
    p.name as property_name,
    u.name as unit_name,
    t.name as tenant_name,
    CASE 
        WHEN l.rent_per_month < 0 THEN 'NEGATIVE_RENT'
        WHEN l.end_date < l.start_date THEN 'END_BEFORE_START'
        ELSE 'OTHER'
    END as reason_flag
FROM leases l
LEFT JOIN units u ON l.unit_id = u.id
LEFT JOIN properties p ON u.property_id = p.id
LEFT JOIN tenants t ON l.tenant_id = t.id
WHERE l.rent_per_month < 0 OR l.end_date < l.start_date;
"""
    
    def _query_multi_unit_tenants(self):
        """Query 5: Tenants with 2 or more units"""
        return """
-- 5. Tenants with 2 or more units
SELECT 
    t.name as tenant_name,
    COUNT(DISTINCT l.unit_id) as unit_count,
    GROUP_CONCAT(DISTINCT p.name SEPARATOR ', ') as properties
FROM tenants t
JOIN leases l ON t.id = l.tenant_id
JOIN units u ON l.unit_id = u.id
JOIN properties p ON u.property_id = p.id
GROUP BY t.id, t.name
HAVING COUNT(DISTINCT l.unit_id) >= 2
ORDER BY unit_count DESC;
"""
    
    def save_queries_to_file(self, filepath):
        """Save all queries to a SQL file"""
        try:
            header = f"""-- SQL_Queries_{YOUR_NAME}.sql
-- NW Realite Ltd - SQL Queries for Data Analyst Assessment
-- Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
-- Candidate: {YOUR_NAME}

"""
            
            content = header
            for query_name, query in self.queries.items():
                content += f"\n-- {query_name.upper().replace('_', ' ')}\n"
                content += query
                content += "\n" + "-" * 80 + "\n"
            
            with open(filepath, 'w') as f:
                f.write(content)
            
            logger.info(f"✅ SQL queries saved to: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error saving SQL queries: {e}")
            return False