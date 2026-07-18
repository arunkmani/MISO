import requests
import pandas as pd
import time
city_coords = {
    'BIS': (46.8083, -100.7837),
    'CID': (41.9779, -91.6656),
    'DSM': (41.5868, -93.6250),
    'FAR': (46.8772, -96.7898),
    'GRB': (44.5133, -88.0133),
    'GRR': (42.9634, -85.6681),
    'LAN': (42.7325, -84.5555),
    'MKE': (43.0389, -87.9065),
    'MSN': (43.0731, -89.4012),
    'MSP': (44.9778, -93.2650),
    'YWG': (49.8951, -97.1384),
}
hourly_vars = [
    'temperature_2m',
    'relative_humidity_2m',
    'dew_point_2m',
    'precipitation',
    'rain',
    'snowfall',
    'cloud_cover',
    'wind_speed_10m',
    'soil_temperature_0_to_7cm',
    'soil_temperature_7_to_28cm',
    'soil_moisture_100_to_255cm',
]
start_date = '2024-01-01'
end_date = '2026-07-17'
BASE_URL = 'https://archive-api.open-meteo.com/v1/archive'

dataframes = {}

for city, (lat, lon) in city_coords.items():
    params = {
        'latitude': lat,
        'longitude': lon,
        'start_date': start_date,
        'end_date': end_date,
        'hourly': ','.join(hourly_vars),
        'timezone': 'UTC',  
    }

    resp = requests.get(BASE_URL, params=params)
    resp.raise_for_status()
    data = resp.json()
    df = pd.DataFrame(data['hourly'])
    df['time'] = pd.to_datetime(df['time'], utc=True)
    df = df.rename(columns={col: f"{city}_{col}" for col in df.columns if col != 'time'})
    dataframes[city] = df
    print(f"{city}: {df.shape}")
    time.sleep(1) 
from functools import reduce
merged = reduce(lambda left, right: pd.merge(left, right, on='time', how='inner'), dataframes.values())
merged.to_csv('merged_weather.csv', index=False)
print(merged.shape)