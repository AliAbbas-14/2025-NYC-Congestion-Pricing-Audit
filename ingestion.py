
import os
import requests
from src.config import RAW_DATA_DIR, TLC_TRIP_URL, TAXI_ZONE_SHAPEFILE_URL
from src.utils import ensure_directory

def download_file(url, local_path):
    """
    Downloads a single file from a given URL to the local disk.
    TA Note: We use chunks to avoid loading the whole file into RAM at once.
    """
    if os.path.exists(local_path):
        print(f"Skipping (Exists): {local_path}")
        return True
    
    print(f"Downloading: {url}...")
    try:
        response = requests.get(url, stream=True)
        # Check if the file exists (status 200)
        if response.status_code == 200:
            with open(local_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=1024):
                    if chunk:
                        f.write(chunk)
            print(f"Verified: {local_path}")
            return True
        else:
            print(f"Missing (Status {response.status_code}): {url}")
            return False
            
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return False

def download_tlc_data(years=[2024, 2025], months=range(1, 13)):
    """
    Downloads Yellow & Green Taxi data for specified years/months.
    TA Note: The '2025' data may not be fully available yet.
    We also download Dec 2023 & Dec 2024 for the imputation rule.
    """
    ensure_directory(RAW_DATA_DIR)
    
    # Yellow and Green Taxis (as per requirement)
    taxi_types = ['yellow', 'green']
    
    downloaded_files = []
    
    # Add 2023 for the imputation rule (30% * 2023)
    extra_months = [(2023, 12)] 
    
    # Combine target years with extra required months
    all_targets = extra_months + [(y, m) for y in years for m in months]
    
    for year, month in all_targets:
        month_str = f"{month:02d}"
        month_dir = os.path.join(RAW_DATA_DIR, str(year), month_str)
        ensure_directory(month_dir)
        
        for t_type in taxi_types:
            filename = f"{t_type}_tripdata_{year}-{month_str}.parquet"
            url = f"{TLC_TRIP_URL}/{filename}"
            local_path = os.path.join(month_dir, filename)
            
            if download_file(url, local_path):
                downloaded_files.append(local_path)

    # Check specifically for Dec 2025 (Project Requirement)
    dec_2025_path = os.path.join(RAW_DATA_DIR, "2025", "12", "yellow_tripdata_2025-12.parquet")
    if not os.path.exists(dec_2025_path):
        print("ALERT: December 2025 data is missing. Imputation will be required later.")
        imputation_mode = True
    else:
        imputation_mode = False
        
    return downloaded_files, imputation_mode

def download_taxi_zones():
    """
    Downloads the Taxi Zone shapefiles for geospatial analysis.
    """
    local_path = os.path.join(RAW_DATA_DIR, "taxi_zones.zip")
    download_file(TAXI_ZONE_SHAPEFILE_URL, local_path)
