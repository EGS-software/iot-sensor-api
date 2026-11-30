from pydantic import BaseModel, Field, field_validator


class SensorReadingIn(BaseModel):
    sensorId: str = Field(..., min_length=1)
    type: str = Field(..., min_length=1)
    value: float | int | bool | str
    timestamp: str = Field(..., min_length=1)

    @field_validator("value")
    @classmethod
    def normalize_value(cls, v: float | int | bool | str) -> float:
        if isinstance(v, bool):
            return 1.0 if v else 0.0
        if isinstance(v, (int, float)):
            return float(v)
        try:
            return float(v.strip())
        except ValueError as exc:
            raise ValueError("Campo 'value' deve ser numérico ou booleano.") from exc


class SensorReadingOut(BaseModel):
    id: int
    sensorId: str
    value: float
    timestamp: str