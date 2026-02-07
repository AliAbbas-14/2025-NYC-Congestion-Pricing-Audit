
import os

# Define project directories for data storage and output
BASE_DIR = os.getcwd()
RAW_DATA_DIR = os.path.join(BASE_DIR, 'data', 'raw')
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, 'data', 'processed')
AGGREGATED_DATA_DIR = os.path.join(BASE_DIR, 'data', 'aggregated')
AUDIT_LOG_DIR = os.path.join(BASE_DIR, 'data', 'audit_logs')
OUTPUT_TABLES_DIR = os.path.join(BASE_DIR, 'output', 'tables')
OUTPUT_FIGURES_DIR = os.path.join(BASE_DIR, 'output', 'figures')

# URLs for public taxi data
TLC_TRIP_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"
TAXI_ZONE_SHAPEFILE_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip"
WEATHER_API_URL = "https://archive-api.open-meteo.com/v1/archive"

# Constants for Ghost Trip detection
MAX_VALID_SPEED_MPH = 65
MIN_DURATION_MINUTES = 1
MIN_FARE_DOLLARS = 20
ZERO_DISTANCE_THRESHOLD = 0.1

# Coordinates for Central Park (Weather API)
LATITUDE_NYC = 40.785091
LONGITUDE_NYC = -73.968285

# Congestion Pricing Zone: Manhattan South of 60th St
# Zone IDs are specific to the TLC Taxi Zone Lookup (these are standard IDs for Manhattan < 60th St)
CONGESTION_ZONE_IDS = [
    12, 13, 43, 45, 48, 50, 68, 79, 87, 88, 90, 100, 107, 113, 114, 116, 120, 125, 
    137, 140, 141, 142, 143, 144, 148, 151, 152, 153, 158, 161, 162, 163, 164, 166, 
    170, 186, 209, 211, 224, 229, 230, 231, 232, 233, 234, 236, 237, 238, 239, 243, 
    244, 246, 249, 261, 262, 263
]
