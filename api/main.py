from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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