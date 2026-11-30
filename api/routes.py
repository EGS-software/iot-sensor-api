from fastapi import APIRouter, Query
from database import fetch_readings, insert_reading
from schemas import SensorReadingIn, SensorReadingOut

router = APIRouter(prefix="/api/sensor", tags=["Sensors"])


@router.post("/data", response_model=SensorReadingOut, status_code=201)
def create_sensor_reading(payload: SensorReadingIn):
    reading_id = insert_reading(
        sensor_id=payload.sensorId,
        value=float(payload.value),
        timestamp=payload.timestamp,
    )
    return SensorReadingOut(
        id=reading_id,
        sensorId=payload.sensorId,
        value=float(payload.value),
        timestamp=payload.timestamp,
    )


@router.get("/data", response_model=list[SensorReadingOut])
def get_sensor_readings(
    limit: int = Query(default=100, ge=1, le=1000),
    sensorId: str | None = Query(default=None),
):
    return fetch_readings(limit=limit, sensor_id=sensorId)


@router.get("/data/latest", response_model=list[SensorReadingOut])
def get_latest_per_sensor():
    rows = fetch_readings(limit=1000)
    latest_by_sensor: dict[str, dict] = {}
    for row in rows:
        sid = row["sensorId"]
        if sid not in latest_by_sensor:
            latest_by_sensor[sid] = row
    return list(latest_by_sensor.values())