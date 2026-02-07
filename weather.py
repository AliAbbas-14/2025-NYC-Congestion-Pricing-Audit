
import pandas as pd
import requests
import os
from src.config import AGGREGATED_DATA_DIR, WEATHER_API_URL, LATITUDE_NYC, LONGITUDE_NYC

def analyze_weather(con):
    """
    Fetches daily precipitation data from Open-Meteo API and calculates correlation with taxi trip volume.
    TA Note: Join is performed in DuckDB for efficiency.
    """
    print("Fetching Weather Data (Open-Meteo API)...")
    
    # 1. Fetch Weather Data (2025)
    params = {
        "latitude": LATITUDE_NYC,
        "longitude": LONGITUDE_NYC,
        "start_date": "2025-01-01",
        "end_date": "2025-12-31",
        "daily": "precipitation_sum",
        "timezone": "America/New_York"
    }
    
    try:
        response = requests.get(WEATHER_API_URL, params=params)
        response.raise_for_status()
        data = response.json()
        
        if 'daily' not in data:
            print("No daily weather data found.")
            return

        # Create DataFrame
        weather_df = pd.DataFrame({
            "date": data['daily']['time'],
            "precipitation_mm": data['daily']['precipitation_sum']
        })
        
        # 2. Register Weather Data in DuckDB
        # DuckDB can query Pandas DataFrames directly using variable replacement or creating a table
        con.execute("CREATE OR REPLACE TABLE weather_daily AS SELECT * FROM weather_df")
        
        # 3. Join with Trip Counts (2025 only)
        # We aggregate daily trips from the 'valid_trips' view we created earlier
        query = """
        SELECT 
            t.date,
            t.trip_count,
            w.precipitation_mm
        FROM (
            SELECT strftime(pickup_time, '%Y-%m-%d') as date, COUNT(*) as trip_count
            FROM valid_trips
            WHERE strftime(pickup_time, '%Y') = '2025'
            GROUP BY 1
        ) t
        JOIN weather_daily w ON t.date = w.date
        ORDER BY t.date
        """
        
        result_df = con.execute(query).df()
        
        if result_df.empty:
            print("No 2025 trip data available to correlate with weather.")
            return

        # 4. Calculate Elasticity (Simple Correlation)
        correlation = result_df['trip_count'].corr(result_df['precipitation_mm'])
        print(f"Rain Elasticity (Correlation): {correlation:.3f}")
        
        elasticity_label = "Elastic" if abs(correlation) > 0.5 else "Inelastic"
        
        # 5. Save Results
        csv_path = os.path.join(AGGREGATED_DATA_DIR, 'weather_elasticity.csv')
        result_df.to_csv(csv_path, index=False)
        print(f"Saved Weather Analysis: {csv_path}")
        
        # Save the single metric for the report generator
        txt_path = os.path.join(AGGREGATED_DATA_DIR, 'elasticity_score.txt')
        with open(txt_path, 'w') as f:
            f.write(f"{correlation:.3f},{elasticity_label}")
            
    except Exception as e:
        print(f"Error in Weather Analysis: {e}")
