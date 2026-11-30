from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from routes import router as sensor_router


app = FastAPI(title="IoT Sensor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sensor_router)
dashboard_directory = Path(__file__).resolve().parent.parent / "dashboard"
app.mount(
    "/",
    StaticFiles(directory=dashboard_directory, html=True),
    name="dashboard",
)