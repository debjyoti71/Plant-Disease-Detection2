from fastapi import FastAPI
import logging
from fastapi.middleware.cors import CORSMiddleware

from app.core.logging_config import setup_logging
from app.api import routes_Detect

# Initialize logging
setup_logging()
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Plant Disease recognization Service",
    description="Microservice for Plant Disease recognization",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://localhost:3000", "https://your-ngrok-id.ngrok-free.app"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Include routers
app.include_router(routes_Detect.router, prefix="/Detect", tags=["Detect"])


@app.on_event("startup")
async def startup_event():
    logger.info("Plant Disease recognization Service starting up")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Plant Disease recognization Service shutting down")

@app.get("/")
def root():
    logger.info("Root endpoint accessed")
    return {"message": "Plant Disease recognization Service is running!"}
