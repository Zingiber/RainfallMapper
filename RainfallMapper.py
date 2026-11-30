# Read the API key from the .env file
from dotenv import load_dotenv
import os
load_dotenv()
NOAA_api_key = os.getenv("NOAA_api_key")

# Fetch rainfall data from NOAA API
import requests

api_key = NOAA_api_key
headers = {'token': api_key}
base_url = 'https://www.ncdc.noaa.gov/cdo-web/api/v2/data'
params = {
    'datasetid': 'GHCND',   # Daily Summaries dataset
    'datatypeid': 'PRCP',   # Precipitation
    'locationid': 'FIPS:04', # Arizona
    'startdate': '2026-01-01',
    'enddate': '2026-12-31',
    'limit': 1000
}

response = requests.get(base_url, headers=headers, params=params)

if response.status_code == 200:
    data = response.json()
    #print(data)
else:
    print(f"Error: {response.status_code}")

# Process the data to extract rainfall information
import pandas as pd
results = data['results']
df = pd.DataFrame(results)
# Uncomment the following line to see the first few rows of the DataFrame
print(df.head())  # This will show you the first few rows
# Aggregate the data to get total rainfall per month
df['date'] = pd.to_datetime(df['date'])

# Aggregate by date, for example
daily_rainfall = df.groupby(['date']).sum().reset_index()


# Extract station coordinates (latitude and longitude) for mapping
# Define the column specifications as per the NOAA documentation for ghcnd-stations.txt
colspecs = [(0, 11), (14, 20), (23, 30), (31, 37), (38, 40), (41, 71), (72, 75), (76, 79), (80, 85)]

# Define column names
column_names = ['station', 'latitude', 'longitude', 'elevation', 'state', 'name', 'gsn_flag', 'hcn_flag', 'wmo_id']

# Read the fixed-width file into a DataFrame
station_metadata_df = pd.read_fwf('C:\\Users\\bjr\\OneDrive\\Documents\\Code\\RainfallMapper\\ghcnd-stations.txt', colspecs=colspecs, names=column_names)

# Display the first few rows to verify
print(station_metadata_df.head())

df_with_coords = df.merge(station_metadata_df[['station', 'latitude', 'longitude']], on='station', how='left')


# Set Up Folium for Mapping
import folium

# Initial map setup (centered on a specific location, adjust as needed)
m = folium.Map(location=[34.563637, -111.854317], zoom_start=7)

# Example of mapping each station's average precipitation
#stations = df.groupby('station').mean().reset_index()
stations = df_with_coords.groupby('station')['value'].mean().reset_index()
for _, row in stations.iterrows():
    # Replace these with real latitude and longitude fields from your data
    station_lat = row['latitude']
    station_lon = row['longitude']
    folium.CircleMarker(
        location=[station_lat, station_lon],
        radius=5,
        popup=f"Avg. Rainfall: {row['value']} mm",
        color='blue',
        fill=True,
        fill_color='blue'
    ).add_to(m)
print(stations_avg.head())
# To save your map to an HTML file
m.save('rainfall_map.html')