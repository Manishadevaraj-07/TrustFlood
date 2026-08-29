from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import engine, Base
from app.api import sensors, dams, health

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TrustFlood API",
    description="Trust-aware flood early-warning and response system",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sensors.router, prefix="/api/v1")
app.include_router(dams.router, prefix="/api/v1")
app.include_router(health.router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"status": "ok", "message": "TrustFlood API is running"}
