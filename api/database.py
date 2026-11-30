from typing import Any
from sqlalchemy import create_engine, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from config import DATABASE_URL
from models import SensorReading


connect_args = (
    {"check_same_thread": False}
    if make_url(DATABASE_URL).get_backend_name() == "sqlite"
    else {}
)
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def insert_reading(sensor_id: str, value: float, timestamp: str) -> int:
    with SessionLocal.begin() as session:
        reading = SensorReading(
            sensorId=sensor_id,
            value=value,
            timestamp=timestamp,
        )
        session.add(reading)
        session.flush()
        return reading.id


def fetch_readings(limit: int = 100, sensor_id: str | None = None) -> list[dict[str, Any]]:
    statement = select(SensorReading).order_by(SensorReading.id.desc()).limit(limit)
    if sensor_id:
        statement = statement.where(SensorReading.sensorId == sensor_id)

    with SessionLocal() as session:
        readings = session.scalars(statement).all()

    return [
        {
            "id": reading.id,
            "sensorId": reading.sensorId,
            "value": reading.value,
            "timestamp": reading.timestamp,
        }
        for reading in readings
    ]