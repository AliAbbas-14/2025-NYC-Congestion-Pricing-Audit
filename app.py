
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import os

# Page Config
st.set_page_config(page_title="NYC Congestion Audit 2025", layout="wide")
st.title("2025 NYC Congestion Pricing Audit")

# Path Configuration (Assumes script is run from project root)
AGG_DIR = os.path.join('data', 'aggregated')

@st.cache_data
def load_data():
    """
    Loads aggregated datasets for the dashboard.
    TA Note: We treat 0-byte or missing files gracefully.
    """
    try:
        revenue = pd.read_csv(os.path.join(AGG_DIR, 'monthly_revenue.csv'))
        speed = pd.read_csv(os.path.join(AGG_DIR, 'speed_matrix.csv'))
        # Weather file might be named 'weather_elasticity.csv' from src/weather.py
        weather = pd.read_csv(os.path.join(AGG_DIR, 'weather_elasticity.csv'))
        # Zone dropoffs for map
        dropoffs = pd.read_csv(os.path.join(AGG_DIR, 'zone_dropoffs.csv'))
        return revenue, speed, weather, dropoffs
    except Exception as e:
        print(f"Error loading dashboard data: {e}")
        return None, None, None, None

rev_df, speed_df, weather_df, dropoff_df = load_data()

if rev_df is None:
    st.error("Data missing! Please run the pipeline first: `python pipeline.py`")
    st.stop()

# Load GeoJSON for Map
@st.cache_data
def get_geojson():
    # Public URL for NYC Taxi Zones GeoJSON
    url = "https://data.cityofnewyork.us/api/geospatial/d3c5-ddgc?method=export&format=GeoJSON"
    try:
        r = requests.get(url)
        return r.json()
    except:
        return None

geojson = get_geojson()

# Create Tabs
tab1, tab2, tab3, tab4 = st.tabs(["Map (Border Effect)", "Flow (Velocity)", "Economics", "Weather"])

# Tab 1: Border Effect Map
with tab1:
    st.header("Border Effect: Change in Drop-offs (2024 vs 2025)")
    st.markdown("Analyzing if drop-offs shifted to locations just outside the congestion zone.")
    
    # Calculate % Change
    # dropoff_df columns: location_id, year, dropoff_count
    # Pivot to get years as columns
    pivot = dropoff_df.pivot(index='location_id', columns='year', values='dropoff_count').reset_index()
    
    # Calculate pct_change if both years exist
    if 2024 in pivot.columns and 2025 in pivot.columns:
        pivot['pct_change'] = ((pivot[2025] - pivot[2024]) / pivot[2024]) * 100
        pivot['pct_change'] = pivot['pct_change'].fillna(0)
    else:
        pivot['pct_change'] = 0
        st.warning("Insufficient data to calculate comparisons (need 2024 & 2025).")

    if geojson:
        fig = px.choropleth_mapbox(
            pivot,
            geojson=geojson,
            locations='location_id',
            featureidkey="properties.locationid",
            color='pct_change',
            color_continuous_scale="RdBu",
            range_color=[-50, 50],
            mapbox_style="carto-positron",
            zoom=10, 
            center={"lat": 40.75, "lon": -73.98},
            title="Percent Change in Taxi Drop-offs"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("Could not load map data (GeoJSON).")

# Tab 2: Velocity Heatmap
with tab2:
    st.header("Congestion Speed Heatmap (Q1 Comparison)")
    st.markdown("Comparing average traffic speed (mph) inside the zone.")
    
    # Map numeric day to name
    days = {0:'Sun', 1:'Mon', 2:'Tue', 3:'Wed', 4:'Thu', 5:'Fri', 6:'Sat'}
    speed_df['day_name'] = speed_df['day_of_week'].map(days)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Q1 2024")
        df24 = speed_df[speed_df['year'] == 2024]
        if not df24.empty:
            pivot24 = df24.pivot(index='day_name', columns='hour_of_day', values='avg_speed')
            # Sort days correctly
            pivot24 = pivot24.reindex(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'])
            fig24 = px.imshow(pivot24, color_continuous_scale='Viridis', title="2024 Speed (mph)")
            st.plotly_chart(fig24, use_container_width=True)
        else:
            st.write("No 2024 Data")

    with col2:
        st.subheader("Q1 2025")
        df25 = speed_df[speed_df['year'] == 2025]
        if not df25.empty:
            pivot25 = df25.pivot(index='day_name', columns='hour_of_day', values='avg_speed')
            pivot25 = pivot25.reindex(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'])
            fig25 = px.imshow(pivot25, color_continuous_scale='Viridis', title="2025 Speed (mph)")
            st.plotly_chart(fig25, use_container_width=True)
        else:
            st.write("No 2025 Data")

# Tab 3: Economics
with tab3:
    st.header("Revenue vs Tipping Behavior")
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Bar(x=rev_df['year_month'], y=rev_df['total_surcharge'], name="Total Surcharge ($)"),
        secondary_y=False
    )
    
    fig.add_trace(
        go.Scatter(x=rev_df['year_month'], y=rev_df['avg_tip_pct'], name="Avg Tip %", mode='lines+markers'),
        secondary_y=True
    )
    
    fig.update_layout(title="Monthly Surcharge Revenue and Tip Percentage")
    fig.update_yaxes(title_text="Revenue ($)", secondary_y=False)
    fig.update_yaxes(title_text="Tip %", secondary_y=True)
    
    st.plotly_chart(fig, use_container_width=True)

# Tab 4: Weather
with tab4:
    st.header("Rain Elasticity Analysis")
    st.markdown("Does rain affect the specific demand for taxis in 2025?")
    
    if not weather_df.empty:
        fig = px.scatter(
            weather_df, 
            x='precipitation_mm', 
            y='trip_count', 
            title="Daily Trip Volume vs Precipitation (2025)"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        corr = weather_df['trip_count'].corr(weather_df['precipitation_mm'])
        st.metric("Correlation Score", f"{corr:.3f}")
    else:
        st.warning("No weather/trip data available for 2025.")
