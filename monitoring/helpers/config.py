import os
import logging
from typing import Final

from motor.motor_asyncio import AsyncIOMotorClient

MONGO_HOST: Final[str] = os.getenv("MONGO_HOST", "localhost")
MONGO_PORT: Final[int] = int(os.getenv("MONGO_PORT", "27017"))
MONGO_DB: Final[str] = os.getenv("MONGO_DB", "monitoring_db")
RABBITMQ_HOST: Final[str] = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT: Final[int] = int(os.getenv("RABBITMQ_PORT", "5672"))
JWT_SECRET: Final[str] = os.getenv("JWT_SECRET", "your_secret_key")
SOCKETIO_CORS_ORIGIN: Final[str] = os.getenv("SOCKETIO_CORS_ORIGIN", "http://localhost:3000")

mongo_client = AsyncIOMotorClient(f"mongodb://{MONGO_HOST}:{MONGO_PORT}")
db = mongo_client[MONGO_DB]

formater = logging.Formatter(fmt="%(asctime)s-%(levelname)s-%(message)s")
handler = logging.FileHandler("./logs/monitoring.log")
handler.setFormatter(formater)
logger = logging.getLogger("monitoring")
logger.setLevel(logging.INFO)
if not logger.handlers:
    logger.addHandler(handler)
