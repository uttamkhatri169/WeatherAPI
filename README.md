# Data Pipeline Prototype

This project implements a continuous data pipeline with 6 stages:
1. **Ingestion**: Fetches weather data from OpenWeatherMap API.
2. **Raw Storage**: Saves raw JSON responses to `data/raw`.
3. **Cleaning**: Validates and extracts necessary fields.
4. **Transforming**: Converts Kelvin to Celsius and formats conditions.
5. **Statistics**: Calculates running averages and tracks history in `data/processed`.
6. **Visualization**: A real-time web dashboard.

## Requirements
- Python 3.x
- pip install requests pandas fastapi uvicorn matplotlib

## Setup & Run
Run the helper script to start both the pipeline and the dashboard:

```bash
sh start.sh
```

Or run them manually:

1. **Start the Pipeline** (Background):
   ```bash
   python3 pipeline.py
   ```

2. **Start the Dashboard** (Web Server):
   ```bash
   python3 app.py
   ```

## Dashboard
Access the dashboard at: [http://localhost:8000](http://localhost:8000)

## Note on API Key
The provided API Key `d846822f64c83e836956e3b45f20976a` seems to be inactive or invalid (Step 1 of pipeline).
**The pipeline currently falls back to MOCK data automatically so you can see the system working.**
Once the key becomes active, the pipeline will automatically switch to real data.
