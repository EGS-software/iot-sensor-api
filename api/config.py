from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "sensors.db"
TABLE_NAME = "sensor_readings"