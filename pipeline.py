import requests
import json
import pandas as pd
import time
import os
from datetime import datetime

# Configuration
API_KEY = "d846822f64c83e836956e3b45f20976a"
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
RAW_DATA_PATH = "data/raw"
PROCESSED_DATA_PATH = "data/processed"
CONFIG_FILE = "data/config.json"

# Ensure directories exist
os.makedirs(RAW_DATA_PATH, exist_ok=True)
os.makedirs(PROCESSED_DATA_PATH, exist_ok=True)

# Define default config if not exists
if not os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, 'w') as f:
        json.dump({"city": "London"}, f)

def get_target_config():
    """Read target config from shared config file."""
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return {"city": "London"}

class DataPipeline:
    def __init__(self):
        self.session = requests.Session()

    def step_1_ingestion(self):
        """Fetch data from the API with mock fallback."""
        config = get_target_config()
        
        # determine params based on config
        params = {"appid": API_KEY}
        location_label = "Unknown"
        
        if "lat" in config and "lon" in config:
            params["lat"] = config["lat"]
            params["lon"] = config["lon"]
            location_label = f"Coords({config['lat']:.2f}, {config['lon']:.2f})"
        else:
            city = config.get("city", "London")
            params["q"] = city
            location_label = city

        print(f"[{datetime.now()}] Step 1: Ingestion - Fetching weather data for {location_label}...")
        try:
            response = self.session.get(BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()
            return data
        except requests.exceptions.HTTPError as e:
            if response.status_code == 401:
                print("API Key invalid or not yet active. Using MOCK data for demonstration.")
                # Mock Data Structure
                import random
                return {
                    "weather": [{"description": random.choice(["clear sky", "light rain", "cloudy", "haze"])}],
                    "main": {
                        "temp": round(random.uniform(280, 305), 2),
                        "pressure": random.randint(1000, 1020),
                        "humidity": random.randint(40, 90)
                    },
                    "dt": int(time.time()),
                    "name": "Mock Location"
                }
            else:
                print(f"HTTP Error: {e}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data: {e}")
            return None

    def step_2_raw_storage(self, data):
        """Store the raw JSON data."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{RAW_DATA_PATH}/weather_{timestamp}.json"
        print(f"[{datetime.now()}] Step 2: Raw Storage - Saving to {filename}...")
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
        return filename

    def step_3_cleaning(self, filepath):
        """Read raw data and perform basic cleaning."""
        print(f"[{datetime.now()}] Step 3: Cleaning - Validating data...")
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            # Simple cleaning: Ensure essential keys exist
            required_keys = ['main', 'weather', 'dt']
            if not all(key in data for key in required_keys):
                print("Data missing required keys. Skipping.")
                return None
            
            # Flatten only the necessary parts for a clean record
            clean_record = {
                "timestamp": datetime.fromtimestamp(data['dt']),
                "temp_kelvin": data['main']['temp'],
                "humidity": data['main']['humidity'],
                "pressure": data['main']['pressure'],
                "condition": data['weather'][0]['description'],
                "city": data['name']
            }
            return clean_record
        except Exception as e:
            print(f"Error in cleaning step: {e}")
            return None

    def step_4_transforming(self, record):
        """Transform data (e.g., Kelvin to Celsius)."""
        print(f"[{datetime.now()}] Step 4: Transforming - Converting units...")
        if not record:
            return None
        
        # Transformation: Kelvin to Celsius
        record['temp_celsius'] = round(record['temp_kelvin'] - 273.15, 2)
        
        # Transformation: Formatting condition string
        record['condition'] = record['condition'].title()
        
        return record

    def step_5_statistics(self, new_record):
        """Append to dataset and calculate running statistics."""
        print(f"[{datetime.now()}] Step 5: Statistics - Updating historical data and stats...")
        
        csv_file = f"{PROCESSED_DATA_PATH}/weather_history.csv"
        
        # Load existing history or create new DataFrame
        if os.path.exists(csv_file):
            df = pd.read_csv(csv_file)
        else:
            df = pd.DataFrame(columns=new_record.keys())
        
        # Append new record (convert to DataFrame first to avoid warnings)
        new_df = pd.DataFrame([new_record])
        df = pd.concat([df, new_df], ignore_index=True)
        
        # Save updated history
        df.to_csv(csv_file, index=False)
        
        # Calculate Statistics
        stats = {
            "avg_temp_celsius": round(df['temp_celsius'].mean(), 2),
            "max_temp_celsius": df['temp_celsius'].max(),
            "min_temp_celsius": df['temp_celsius'].min(),
            "avg_humidity": round(df['humidity'].mean(), 2),
            "total_records": len(df)
        }
        
        # Save stats to a JSON file for easy consumption by the frontend
        with open(f"{PROCESSED_DATA_PATH}/stats.json", 'w') as f:
            json.dump(stats, f)
            
        return stats

    def run(self):
        """Execute the full pipeline."""
        raw_data = self.step_1_ingestion()
        if raw_data:
            filepath = self.step_2_raw_storage(raw_data)
            cleaned_data = self.step_3_cleaning(filepath)
            transformed_data = self.step_4_transforming(cleaned_data)
            stats = self.step_5_statistics(transformed_data)
            print(f" Pipeline Cycle Complete. Current Stats: {stats}")
            return transformed_data
        return None

if __name__ == "__main__":
    pipeline = DataPipeline()
    print("Starting Continuous Data Pipeline (Running every 3 seconds)...")
    try:
        while True:
            pipeline.run()
            time.sleep(3) # Run every 3 seconds for responsiveness
    except KeyboardInterrupt:
        print("\nPipeline stopped.")
