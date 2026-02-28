from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import pandas as pd
import json
import os
import uvicorn
from pydantic import BaseModel

app = FastAPI()

# Constants
PROCESSED_DATA_PATH = "data/processed"
STATS_FILE = f"{PROCESSED_DATA_PATH}/stats.json"
HISTORY_FILE = f"{PROCESSED_DATA_PATH}/weather_history.csv"
CONFIG_FILE = "data/config.json"

class CityUpdate(BaseModel):
    city: str

class LocationUpdate(BaseModel):
    lat: float
    lon: float

# Serve static files (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_root():
    return FileResponse('static/index.html')

@app.get("/api/data")
def get_data():
    """Step 6: Visualization Data Endpoint"""
    # Get Stats
    stats = {}
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, 'r') as f:
            stats = json.load(f)
    
    # Get History Data (Last 20 records for the chart)
    history = []
    if os.path.exists(HISTORY_FILE):
        try:
            df = pd.read_csv(HISTORY_FILE)
            # Take the last 20 records
            recent_df = df.tail(20)
            history = recent_df.to_dict(orient='records')
        except Exception as e:
            print(f"Error reading history file: {e}")

    return {
        "stats": stats,
        "history": history
    }

@app.post("/api/update-city")
def update_city(update: CityUpdate):
    """Update the target city for the pipeline."""
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump({"city": update.city}, f)
        
        # Optional: Clear history when city changes so the chart resets?
        # For now, let's keep history to show the transition or we can clear it.
        # Let's clear it to avoid confusion in the chart.
        if os.path.exists(HISTORY_FILE):
             os.remove(HISTORY_FILE)
             # Also reset stats
             if os.path.exists(STATS_FILE):
                 os.remove(STATS_FILE)
        
        return {"status": "success", "city": update.city}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/update-location")
def update_location(update: LocationUpdate):
    """Update the target location by coordinates."""
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump({"lat": update.lat, "lon": update.lon}, f)
        
        if os.path.exists(HISTORY_FILE):
             os.remove(HISTORY_FILE)
        if os.path.exists(STATS_FILE):
             os.remove(STATS_FILE)
        
        return {"status": "success", "lat": update.lat, "lon": update.lon}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
