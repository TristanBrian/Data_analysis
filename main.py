# main.py
"""
Main execution file for NW Realite Data Analyst Assessment
Professional structured implementation
"""

import logging
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data_loader import DataLoader
from src.data_cleaner import DataCleaner
from src.sql_generator import SQLGenerator
from src.analyzer import DataAnalyzer
from src.reporter import ReportGenerator
from config.settings import *

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join(OUTPUT_DIR, 'analysis.log'))
    ]
)

logger = logging.getLogger(__name__)

class NWRealiteAnalysis:
    """Main analysis orchestrator"""
    
    def __init__(self):
        self.data_loader = DataLoader()
        self.data_cleaner = None
        self.sql_generator = SQLGenerator()
        self.analyzer = None
        self.reporter = None
        self.cleaned_data = None
    
    def run_complete_analysis(self):
        """Execute complete analysis pipeline with real data import"""
        logger.info("🚀 Starting NW Realite Data Analysis with Real Data Import")
        
        try:
            # Step 1: Load Data from SQL Dump
            logger.info("📥 Importing data from SQL dump...")
            if not self.data_loader.load_data("sql", SQL_DUMP_FILE):
                raise Exception("Failed to load data from SQL dump")
            
            data_summary = self.data_loader.get_data_summary()
            logger.info(f"📊 Data Summary: {data_summary}")
            
            # Validate data quality
            data_issues = self.data_loader.validate_data()
            if data_issues:
                logger.warning("⚠️ Data quality issues found:")
                for issue in data_issues:
                    logger.warning(f"  - {issue}")
            
            # Step 2: Clean Data (Task 1)
            logger.info("🛠️ Cleaning and preparing data...")
            self.data_cleaner = DataCleaner(self.data_loader)
            self.cleaned_data = self.data_cleaner.clean_data()
            
            # Save cleaned data (Task 1 Deliverable)
            cleaned_data_path = os.path.join(CLEANED_DATA_DIR, CLEANED_DATA_FILE)
            self.cleaned_data.to_excel(cleaned_data_path, index=False)
            logger.info(f"✅ Task 1 Complete: {cleaned_data_path}")
            
            # Step 3: Generate SQL Queries (Task 3)
            logger.info("📝 Generating SQL queries...")
            self.sql_generator.generate_all_queries()
            sql_file_path = os.path.join(SQL_DIR, SQL_QUERIES_FILE)
            self.sql_generator.save_queries_to_file(sql_file_path)
            logger.info(f"✅ Task 3 Complete: {sql_file_path}")
            
            # Step 4: Perform Analysis
            logger.info("📈 Performing business analysis...")
            self.analyzer = DataAnalyzer(self.cleaned_data)
            analysis_results = self.analyzer.perform_complete_analysis()
            
            # Step 5: Generate Reports (Task 4)
            logger.info("📊 Generating reports and insights...")
            self.reporter = ReportGenerator(analysis_results, self.cleaned_data)
            
            # Generate insights memo
            insights_path = os.path.join(REPORTS_DIR, INSIGHTS_FILE)
            self.reporter.generate_insights_memo(insights_path)
            logger.info(f"✅ Task 4 Complete: {insights_path}")
            
            # Generate dashboard data
            dashboard_path = os.path.join(DASHBOARD_DIR, DASHBOARD_DATA_FILE)
            self.reporter.prepare_dashboard_data(dashboard_path)
            logger.info(f"✅ Task 2 Data Prepared: {dashboard_path}")
            
            # Generate bonus prediction
            bonus_path = os.path.join(REPORTS_DIR, PREDICTION_FILE)
            self.reporter.generate_prediction_script(bonus_path)
            logger.info(f"✅ Bonus Task Complete: {bonus_path}")
            
            # Final summary
            self._print_final_summary(data_summary, analysis_results)
            
        except Exception as e:
            logger.error(f"❌ Analysis failed: {e}")
            raise
    
    def _print_final_summary(self, data_summary, analysis_results):
        """Print final execution summary"""
        insights = self.analyzer.get_key_insights()
        
        print("\n" + "="*80)
        print("🎉 NW REALITE ANALYSIS COMPLETED SUCCESSFULLY!")
        print("="*80)
        print(f"👤 Candidate: {YOUR_NAME}")
        print(f"📅 Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📊 Data Source: {data_summary}")
        
        print("\n📈 KEY INSIGHTS:")
        print(f"   • Overall Occupancy: {insights['overall_occupancy']}")
        print(f"   • Collection Efficiency: {insights['collection_efficiency']}")
        print(f"   • Total Arrears: {insights['total_arrears']}")
        print(f"   • Underperforming Properties: {insights['underperforming_properties']}")
        print(f"   • Data Quality Score: {insights['data_quality_score']}")
        
        print("\n📁 DELIVERABLES GENERATED:")
        print(f"   ✅ {CLEANED_DATA_FILE} - Task 1: Data Cleaning")
        print(f"   ✅ {SQL_QUERIES_FILE} - Task 3: SQL Queries") 
        print(f"   ✅ {INSIGHTS_FILE} - Task 4: Insight Communication")
        print(f"   ✅ {DASHBOARD_DATA_FILE} - Task 2: Dashboard Data (Power BI Ready)")
        print(f"   ✅ {PREDICTION_FILE} - Bonus: Predictive Analysis")
        
        print("\n🏆 PROFESSIONAL FEATURES:")
        print("   • Real data import from SQL dump")
        print("   • Modular architecture with separation of concerns")
        print("   • Comprehensive logging and error handling")
        print("   • Data validation and quality checks")
        print("   • Professional file organization")
        
        print("\n🎯 NEXT STEPS:")
        print("   1. Import dashboard data into Power BI for visualization")
        print("   2. Review generated insights and recommendations")
        print("   3. Submit all files to Candidate_Submissions folder")
        print("   4. Check outputs/analysis.log for detailed execution log")

def main():
    """Main execution function"""
    try:
        analysis = NWRealiteAnalysis()
        analysis.run_complete_analysis()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()