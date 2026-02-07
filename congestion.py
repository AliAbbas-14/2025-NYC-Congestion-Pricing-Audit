
import duckdb
import os
import pandas as pd
from src.config import CONGESTION_ZONE_IDS, AGGREGATED_DATA_DIR, OUTPUT_TABLES_DIR

def analyze_zone_leakage(con):
    """
    Identifies 'Leakage': Trips that entered the congestion zone but paid $0 surcharge.
    TA Note: We only look at trips after the policy start date (Jan 5, 2025).
    """
    print("Analyzing Congestion Leakage...")
    
    if not os.path.exists(OUTPUT_TABLES_DIR):
        os.makedirs(OUTPUT_TABLES_DIR)

    # Convert list of IDs to SQL-friendly string (e.g., "12, 13, 45")
    zone_list = ', '.join(map(str, CONGESTION_ZONE_IDS))
    
    # Query: Pickup OUTSIDE, Dropoff INSIDE, Surcharge is 0
    query = f"""
    SELECT 
        pickup_loc, 
        COUNT(*) as total_trips,
        SUM(CASE WHEN congestion_surcharge = 0 THEN 1 ELSE 0 END) as missed_surcharge_trips,
        (SUM(CASE WHEN congestion_surcharge = 0 THEN 1 ELSE 0 END) / COUNT(*)) * 100.0 as leakage_rate_pct
    FROM valid_trips
    WHERE 
        pickup_time > '2025-01-05'
        AND pickup_loc NOT IN ({zone_list})
        AND dropoff_loc IN ({zone_list})
    GROUP BY 1
    ORDER BY missed_surcharge_trips DESC
    LIMIT 3
    """
    
    df = con.execute(query).df()
    
    # Save the result
    path = os.path.join(OUTPUT_TABLES_DIR, 'top3_leakage_zones.csv')
    df.to_csv(path, index=False)
    print(f"Saved Top 3 Leakage Zones to: {path}")

def compare_taxi_volumes(con):
    """
    Compares Yellow vs Green taxi volume entering/exiting the zone (Q1 2024 vs Q1 2025).
    """
    print("Comparing Q1 Taxi Volumes...")
    
    zone_list = ', '.join(map(str, CONGESTION_ZONE_IDS))
    
    query = f"""
    SELECT 
        strftime(pickup_time, '%Y') as year,
        taxi_type,
        COUNT(*) as trip_count
    FROM valid_trips
    WHERE 
        strftime(pickup_time, '%m') IN ('01','02','03')
        AND strftime(pickup_time, '%Y') IN ('2024', '2025')
        AND (pickup_loc IN ({zone_list}) OR dropoff_loc IN ({zone_list}))
    GROUP BY 1, 2
    ORDER BY 1, 2
    """
    
    df = con.execute(query).df()
    path = os.path.join(AGGREGATED_DATA_DIR, 'taxi_volumes_q1.csv')
    df.to_csv(path, index=False)
    print(f"Saved Volume Comparison to: {path}")
