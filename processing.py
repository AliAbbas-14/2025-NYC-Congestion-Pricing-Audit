
import duckdb
import os
from src.config import MAX_VALID_SPEED_MPH, MIN_DURATION_MINUTES, MIN_FARE_DOLLARS, RAW_DATA_DIR, AUDIT_LOG_DIR

def create_unified_view(con):
    """
    Creates a single view 'raw_trips' from both Yellow and Green taxi parquet files.
    TA Note: DuckDB allows us to query parquet files directly without loading them into memory.
    We normalize the column names here (e.g., tpep_pickup_datetime -> pickup_time).
    """
    # Use forward slashes for SQL path compatibility
    raw_path = RAW_DATA_DIR.replace(os.sep, '/')
    
    query = f"""
    CREATE OR REPLACE VIEW raw_trips AS
    SELECT 
        VendorID,
        tpep_pickup_datetime AS pickup_time,
        tpep_dropoff_datetime AS dropoff_time,
        PULocationID AS pickup_loc,
        DOLocationID AS dropoff_loc,
        trip_distance,
        fare_amount,
        tip_amount,
        total_amount,
        congestion_surcharge,
        'yellow' AS taxi_type
    FROM read_parquet('{raw_path}/**/yellow_tripdata_*.parquet', hive_partitioning=true, union_by_name=true)
    
    UNION ALL
    
    SELECT 
        VendorID,
        lpep_pickup_datetime AS pickup_time,
        lpep_dropoff_datetime AS dropoff_time,
        PULocationID AS pickup_loc,
        DOLocationID AS dropoff_loc,
        trip_distance,
        fare_amount,
        tip_amount,
        total_amount,
        congestion_surcharge,
        'green' AS taxi_type
    FROM read_parquet('{raw_path}/**/green_tripdata_*.parquet', hive_partitioning=true, union_by_name=true)
    """
    con.execute(query)
    print("Created 'raw_trips' view from Parquet files.")

def detect_ghost_trips(con):
    """
    Identifies and separates 'Ghost Trips' (fraud or error) from valid data.
    TA Note: We calculate derived metrics (duration, speed) first.
    """
    print("Detecting GHOST TRIPS...")
    
    # 1. Calculate duration (minutes) and speed (mph)
    # Filter only completed trips (duration > 0) to avoid division by zero
    con.execute("""
    CREATE OR REPLACE VIEW calculated_trips AS
    SELECT *,
        date_diff('second', pickup_time, dropoff_time) / 60.0 AS duration_min,
        CASE 
            WHEN date_diff('second', pickup_time, dropoff_time) > 0 
            THEN (trip_distance / (date_diff('second', pickup_time, dropoff_time) / 3600.0))
            ELSE 0 
        END AS speed_mph
    FROM raw_trips
    """)
    
    # 2. Flag rows based on specific rules
    # Rule A: Impossible Speed (> 65 MPH)
    # Rule B: Teleporter (Short duration but high fare)
    # Rule C: Stationary (No distance but charged fare)
    
    if not os.path.exists(AUDIT_LOG_DIR):
        os.makedirs(AUDIT_LOG_DIR)

    audit_path = AUDIT_LOG_DIR.replace(os.sep, '/')
    ghost_file_path = f"{audit_path}/ghost_trips.parquet"

    # Define the status logic
    status_logic = f"""
        CASE 
            WHEN speed_mph > {MAX_VALID_SPEED_MPH} THEN 'Impossible Speed'
            WHEN duration_min < {MIN_DURATION_MINUTES} AND fare_amount > {MIN_FARE_DOLLARS} THEN 'Teleporter'
            WHEN trip_distance = 0 AND fare_amount > 0 THEN 'Stationary'
            ELSE 'Valid'
        END
    """
    
    # Save Ghost Trips to Parquet (Audit Log)
    con.execute(f"""
    COPY (
        SELECT *, {status_logic} AS trip_status
        FROM calculated_trips
        WHERE {status_logic} != 'Valid'
    ) TO '{ghost_file_path}' (FORMAT PARQUET)
    """)
    print(f"Saved Ghost Trips to: {ghost_file_path}")

    # Create 'valid_trips' view for downstream analysis
    con.execute(f"""
    CREATE OR REPLACE VIEW valid_trips AS
    SELECT * 
    FROM calculated_trips
    WHERE {status_logic} = 'Valid'
    """)
    print("Created 'valid_trips' view (Clean Data).")
