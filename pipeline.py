
from src.utils import get_duckdb_connection, ensure_directory
from src.ingestion import download_tlc_data, download_taxi_zones
from src.processing import create_unified_view, detect_ghost_trips
from src.aggregation import aggregate_monthly_revenue, aggregate_speed_matrix, aggregate_daily_trips, compare_q1_volume, aggregate_zone_dropoffs
from src.congestion import analyze_zone_leakage, compare_taxi_volumes
from src.weather import analyze_weather
# Report generation will be called as a script or function at the end
from generate_report import generate_audit_report

def main():
    """
    Main orchestration script for the NYC Congestion Audit project.
    TA Note: This script runs the entire improved workflow step-by-step.
    """
    print("=== STARTING AUDIT PIPELINE ===")
    
    # 1. Initialize Database (In-Memory for speed)
    con = get_duckdb_connection(memory=True)
    
    # 2. Data Ingestion
    # Automatically downloads required 2024-2025 data + zones
    download_files, imputation_needed = download_tlc_data()
    download_taxi_zones()
    
    # 3. Data Processing & Unified Views
    # Creates 'valid_trips' and separates 'ghost_trips'
    create_unified_view(con)
    detect_ghost_trips(con)
    
    # 4. Aggregation (DuckDB)
    # Calculates revenue, speed, and handles imputation if needed
    aggregate_monthly_revenue(con, imputation_mode=imputation_needed)
    aggregate_speed_matrix(con)
    aggregate_daily_trips(con)
    compare_q1_volume(con)
    aggregate_zone_dropoffs(con)
    
    # 5. Congestion & Leakage Analysis
    analyze_zone_leakage(con)
    compare_taxi_volumes(con)
    
    # 6. Weather Correlation
    analyze_weather(con)
    
    # 7. Final Report Generation
    generate_audit_report()
    
    print("=== PIPELINE COMPLETED SUCCESSFULLY ===")

if __name__ == "__main__":
    main()
