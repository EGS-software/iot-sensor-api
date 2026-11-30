from dataclasses import dataclass
from datetime import datetime
import random


@dataclass(frozen=True)
class SensorConfig:
    sensor_id: str
    sensor_type: str
    min_value: float
    max_value: float
    decimals: int = 2
    is_boolean: bool = False


SENSORS: list[SensorConfig] = [
    SensorConfig(
        sensor_id="temp-01",
        sensor_type="temperature",
        min_value=18.0,
        max_value=32.0,
        decimals=1,
    ),
    SensorConfig(
        sensor_id="hum-01",
        sensor_type="humidity",
        min_value=35.0,
        max_value=85.0,
        decimals=1,
    ),
    SensorConfig(
        sensor_id="lum-01",
        sensor_type="luminosity",
        min_value=50.0,
        max_value=1000.0,
        decimals=0,
    ),
    SensorConfig(
        sensor_id="mot-01",
        sensor_type="motion",
        min_value=0.0,
        max_value=1.0,
        decimals=0,
        is_boolean=True,
    ),
]


def get_iso_timestamp() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def generate_reading(sensor: SensorConfig) -> dict[str, object]:
    if sensor.is_boolean:
        value: float | bool = random.choice([False, True])
    else:
        raw = random.uniform(sensor.min_value, sensor.max_value)
        value = round(raw, sensor.decimals) if sensor.decimals > 0 else int(round(raw))

    return {
        "sensorId": sensor.sensor_id,
        "type": sensor.sensor_type,
        "value": value,
        "timestamp": get_iso_timestamp(),
    }