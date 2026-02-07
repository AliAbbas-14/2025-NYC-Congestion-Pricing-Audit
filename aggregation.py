
import duckdb
import os
import pandas as pd
from src.config import AGGREGATED_DATA_DIR

def aggregate_monthly_revenue(con, imputation_mode=False):
    """
    Aggregates monthly revenue, surcharge, and tip %.
    TA Note: This is where we apply the Dec 2025 imputation rule if needed.
    """
    print("Aggregating Monthly Revenue...")

    if not os.path.exists(AGGREGATED_DATA_DIR):
        os.makedirs(AGGREGATED_DATA_DIR)
    
    query = """
    SELECT 
        strftime(pickup_time, '%Y-%m') as year_month,
        SUM(total_amount) as total_revenue,
        SUM(congestion_surcharge) as total_surcharge,
        AVG(tip_amount / NULLIF(total_amount, 0)) * 100 as avg_tip_pct
    FROM valid_trips
    GROUP BY 1
    ORDER BY 1
    """
    
    df = con.execute(query).df()
    
    # Impute Logic
    if imputation_mode:
        if '2025-12' not in df['year_month'].values:
            print("Imputing December 2025 data (Rule: 30% Dec 2023 + 70% Dec 2024)...")
            
            row_23 = df[df['year_month'] == '2023-12']
            row_24 = df[df['year_month'] == '2024-12']
            
            if not row_23.empty and not row_24.empty:
                new_rev = 0.3 * row_23['total_revenue'].values[0] + 0.7 * row_24['total_revenue'].values[0]
                new_sur = 0.3 * row_23['total_surcharge'].values[0] + 0.7 * row_24['total_surcharge'].values[0]
                new_tip = (0.3 * row_23['avg_tip_pct'].values[0]) + (0.7 * row_24['avg_tip_pct'].values[0])
                
                new_row = pd.DataFrame([{
                    'year_month': '2025-12',
                    'total_revenue': new_rev,
                    'total_surcharge': new_sur,
                    'avg_tip_pct': new_tip
                }])
                df = pd.concat([df, new_row], ignore_index=True).sort_values('year_month')
            else:
                 print("Warning: Missing Dec 2023 or Dec 2024 data. Cannot impute.")
    
    path = os.path.join(AGGREGATED_DATA_DIR, 'monthly_revenue.csv')
    df.to_csv(path, index=False)
    print(f"Saved: {path}")

def aggregate_speed_matrix(con):
    """
    Aggregates average speed by Hour vs Day-of-Week for Q1 comparison.
    """
    print("Aggregating Speed Matrix...")
    query = """
    SELECT 
        strftime(pickup_time, '%Y') as year,
        CASE 
            WHEN strftime(pickup_time, '%m') IN ('01','02','03') THEN 1 
            ELSE 0 
        END as is_q1,
        extract(dow from pickup_time) as day_of_week,
        extract(hour from pickup_time) as hour_of_day,
        AVG(speed_mph) as avg_speed
    FROM valid_trips
    WHERE is_q1 = 1
    GROUP BY 1, 2, 3, 4
    """
    df = con.execute(query).df()
    path = os.path.join(AGGREGATED_DATA_DIR, 'speed_matrix.csv')
    df.to_csv(path, index=False)
    print(f"Saved: {path}")

def aggregate_daily_trips(con):
    """
    Aggregates total trips per day for weather analysis.
    """
    print("Aggregating Daily Trips...")
    query = """
    SELECT 
        strftime(pickup_time, '%Y-%m-%d') as date,
        COUNT(*) as trip_count
    FROM valid_trips
    GROUP BY 1
    ORDER BY 1
    """
    con.execute(f"COPY ({query}) TO '{os.path.join(AGGREGATED_DATA_DIR, 'daily_trips.csv')}' (HEADER, DELIMITER ',')")
    print(f"Saved: daily_trips.csv")

def compare_q1_volume(con):
    """
    Compares total trip volume Q1 2024 vs Q1 2025.
    """
    print("Comparing Q1 Volumes...")
    query = """
    SELECT 
        strftime(pickup_time, '%Y') as year,
        COUNT(*) as total_trips
    FROM valid_trips
    WHERE strftime(pickup_time, '%m') IN ('01', '02', '03')
    GROUP BY 1
    """
    con.execute(f"COPY ({query}) TO '{os.path.join(AGGREGATED_DATA_DIR, 'q1_comparison.csv')}' (HEADER, DELIMITER ',')")
    print(f"Saved: q1_comparison.csv")

def aggregate_zone_dropoffs(con):
    """
    Aggregates total dropoffs per zone per year (for the Dashboard Map).
    """
    print("Aggregating Zone Dropoffs (Border Effect)...")
    query = """
    SELECT 
        dropoff_loc as location_id,
        strftime(pickup_time, '%Y') as year,
        COUNT(*) as dropoff_count
    FROM valid_trips
    GROUP BY 1, 2
    """
    con.execute(f"COPY ({query}) TO '{os.path.join(AGGREGATED_DATA_DIR, 'zone_dropoffs.csv')}' (HEADER, DELIMITER ',')")
    print(f"Saved: zone_dropoffs.csv")
