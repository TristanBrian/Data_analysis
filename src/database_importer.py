# src/database_importer.py
"""
Import data from SQL dump file or CSV files
"""

import pandas as pd
import re
import os
import logging
from config.settings import DATA_RAW_DIR, DATA_PROCESSED_DIR

logger = logging.getLogger(__name__)

class DatabaseImporter:
    """Import data from SQL dump or CSV files"""
    
    def __init__(self):
        self.tables = {}
    
    def import_from_sql_dump(self, sql_file_path):
        """
        Import data from SQL dump file by parsing INSERT statements
        """
        logger.info(f"Importing data from SQL dump: {sql_file_path}")
        
        try:
            if not os.path.exists(sql_file_path):
                logger.warning(f"SQL dump file not found: {sql_file_path}")
                return self._create_sample_data()
            
            with open(sql_file_path, 'r', encoding='utf-8') as file:
                sql_content = file.read()
            
            # Parse tables from SQL dump
            self._parse_sql_tables(sql_content)
            logger.info(f"✅ Successfully imported {len(self.tables)} tables from SQL dump")
            return self.tables
            
        except Exception as e:
            logger.error(f"❌ Error importing from SQL dump: {e}")
            # Fall back to sample data
            return self._create_sample_data()
    
    def _parse_sql_tables(self, sql_content):
        """Parse SQL INSERT statements to extract table data"""
        
        # Define table patterns based on your SQL dump structure
        table_patterns = {
            'locations': r"INSERT INTO `locations` VALUES (\(.*?\));",
            'properties': r"INSERT INTO `properties` VALUES (\(.*?\));",
            'units': r"INSERT INTO `units` VALUES (\(.*?\));",
            'tenants': r"INSERT INTO `tenants` VALUES (\(.*?\));",
            'leases': r"INSERT INTO `leases` VALUES (\(.*?\));"
        }
        
        for table_name, pattern in table_patterns.items():
            matches = re.findall(pattern, sql_content, re.DOTALL)
            if matches:
                rows = []
                for match in matches:
                    # Handle multiple rows in one INSERT statement
                    row_matches = re.findall(r'\(([^)]+)\)', match)
                    for row_match in row_matches:
                        values = self._parse_sql_values(row_match)
                        rows.append(values)
                
                if rows:
                    # Create DataFrame with appropriate columns
                    self.tables[table_name] = self._create_dataframe(table_name, rows)
                    logger.info(f"  📊 {table_name}: {len(rows)} rows")
    
    def _parse_sql_values(self, values_string):
        """Parse SQL VALUES string into Python values"""
        # Simple parsing - split by comma but handle quoted strings
        values = []
        current = ""
        in_quotes = False
        quote_char = None
        
        for char in values_string:
            if char in ("'", '"') and not in_quotes:
                in_quotes = True
                quote_char = char
            elif char == quote_char and in_quotes:
                in_quotes = False
                quote_char = None
            elif char == ',' and not in_quotes:
                values.append(self._convert_sql_value(current.strip()))
                current = ""
                continue
            
            current += char
        
        # Add the last value
        if current.strip():
            values.append(self._convert_sql_value(current.strip()))
        
        return values
    
    def _convert_sql_value(self, value):
        """Convert SQL string value to appropriate Python type"""
        value = value.strip()
        
        if value.upper() == 'NULL':
            return None
        elif value.startswith("'") and value.endswith("'"):
            return value[1:-1].replace("\\'", "'").replace('\\"', '"')
        elif value.startswith('"') and value.endswith('"'):
            return value[1:-1].replace('\\"', '"').replace("\\'", "'")
        else:
            # Try to convert to number
            try:
                if '.' in value:
                    return float(value)
                else:
                    return int(value)
            except (ValueError, TypeError):
                return value
    
    def _create_dataframe(self, table_name, rows):
        """Create DataFrame with appropriate columns for each table"""
        
        column_definitions = {
            'locations': ['id', 'name'],
            'properties': ['id', 'name', 'location_id'],
            'units': ['id', 'property_id', 'name', 'size'],
            'tenants': ['id', 'name', 'email'],
            'leases': ['id', 'unit_id', 'tenant_id', 'rent_per_month', 'arrears', 'start_date', 'end_date']
        }
        
        columns = column_definitions.get(table_name, [f'col_{i}' for i in range(len(rows[0]))])
        
        # Ensure all rows have the same number of columns
        max_cols = len(columns)
        cleaned_rows = []
        for row in rows:
            if len(row) < max_cols:
                cleaned_rows.append(row + [None] * (max_cols - len(row)))
            else:
                cleaned_rows.append(row[:max_cols])
        
        df = pd.DataFrame(cleaned_rows, columns=columns)
        
        # Convert date columns for leases table
        if table_name == 'leases':
            df['start_date'] = pd.to_datetime(df['start_date'], errors='coerce')
            df['end_date'] = pd.to_datetime(df['end_date'], errors='coerce')
        
        # Convert numeric columns
        numeric_columns = ['id', 'location_id', 'property_id', 'unit_id', 'tenant_id', 'rent_per_month', 'arrears', 'size']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    
    def _create_sample_data(self):
        """Create sample data as fallback"""
        logger.info("Creating sample data as fallback...")
        
        self.tables['locations'] = pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['Nairobi CBD', 'Westlands', 'Kilimani']
        })
        
        self.tables['properties'] = pd.DataFrame({
            'id': [1, 2, 3, 4, 5],
            'name': ['NSSF Towers', 'Delta Corner', 'The Junction Residences', 'Riverside Court', 'Kimathi House'],
            'location_id': [1, 2, 3, 2, 1]
        })
        
        self.tables['units'] = pd.DataFrame({
            'id': list(range(1, 21)),
            'property_id': [1,1,1,1,1,2,2,2,2,2,3,3,3,3,4,4,4,5,5,5],
            'name': ['A-101', 'A-102', 'B-201', 'B-202', 'C-301', 'DC-1A', 'DC-1B', 'DC-2A', 'DC-2B', 'DC-3A', 
                    'JR-101', 'JR-102', 'JR-201', 'JR-202', 'RC-1A', 'RC-1B', 'RC-2A', 'KH-101', 'KH-201', 'KH-301'],
            'size': [75.0, 80.5, 65.0, 92.0, 120.0, 55.0, 60.0, 85.0, 100.0, 73.5, 
                    48.0, 52.0, 66.0, 70.0, 64.5, 68.0, 90.0, 40.0, 58.0, 77.0]
        })
        
        self.tables['tenants'] = pd.DataFrame({
            'id': list(range(1, 16)),
            'name': ['Amina Mwangi', 'Brian Otieno', 'Carol Wanjiru', 'David Kiptoo', 'Eunice Njeri',
                    'Farah Hassan', 'George Ouma', 'Hannah Achieng', 'Ian Wachira', 'Joy Wambui',
                    'Kelvin Muli', 'Lydia Chebet', 'Mark Ndungu', 'Naomi Nyawira', 'Oscar Owino'],
            'email': ['amina.mwangi@example.com', 'brian.otieno@example.com', 'carol.wanjiru@example.com',
                     'david.kiptoo@example.com', 'eunice.njeri@example.com', 'farah.hassan@example.com',
                     'george.ouma@example.com', 'hannah.achieng@example.com', 'ian.wachira@example.com',
                     'joy.wambui@example.com', 'kelvin.muli@example.com', 'lydia.chebet@example.com',
                     'mark.ndungu@example.com', None, 'oscar.owino@example.com']
        })
        
        self.tables['leases'] = pd.DataFrame({
            'id': list(range(1, 13)),
            'unit_id': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
            'tenant_id': [1, 2, 3, 4, 3, 5, 6, 7, 8, 2, 9, 10],
            'rent_per_month': [45000.00, 55000.00, 65000.00, -30000.00, 70000.00, 40000.00, 
                             52000.00, 38000.00, 60000.00, -45000.00, 31000.00, 47000.00],
            'arrears': [0.00, 5000.00, -2000.00, 1000.00, 0.00, 8000.00, 0.00, 12000.00, 
                       0.00, 1000.00, 0.00, 3000.00],
            'start_date': ['2024-01-01', '2023-11-01', '2024-02-01', '2024-03-01', '2025-02-01',
                          '2024-06-15', '2024-08-01', '2023-09-01', '2025-01-01', '2024-02-01',
                          '2023-05-01', '2024-10-01'],
            'end_date': [None, '2024-10-31', None, None, '2025-12-31', '2025-06-14', '2024-07-31',
                        None, None, '2024-12-31', '2024-04-30', '2025-09-30']
        })
        
        # Convert date columns
        self.tables['leases']['start_date'] = pd.to_datetime(self.tables['leases']['start_date'])
        self.tables['leases']['end_date'] = pd.to_datetime(self.tables['leases']['end_date'])
        
        return self.tables
    
    def save_tables_to_csv(self, output_directory):
        """Save all tables to CSV files for inspection"""
        os.makedirs(output_directory, exist_ok=True)
        
        for table_name, df in self.tables.items():
            file_path = os.path.join(output_directory, f"{table_name}.csv")
            df.to_csv(file_path, index=False)
            logger.info(f"💾 Saved {table_name} to {file_path}")