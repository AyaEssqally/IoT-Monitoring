import os
import logging
from typing import Final

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import redis

USER_DB: Final[str] = os.getenv("USER_DB", "admin")
PASSWORD_DB: Final[str] = os.getenv("PASSWORD_DB", "1234")
NAME_DB: Final[str] = os.getenv("NAME_DB", "db_devices")
SERVER_DB: Final[str] = os.getenv("SERVER_DB", "localhost")
URL_DB: Final[str] = (
    f"postgresql+psycopg2://{USER_DB}:{PASSWORD_DB}@{SERVER_DB}:5432/{NAME_DB}"
)

REDIS_HOST: Final[str] = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT: Final[int] = int(os.getenv("REDIS_PORT", "6379"))
RABBITMQ_HOST: Final[str] = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT: Final[int] = int(os.getenv("RABBITMQ_PORT", "5672"))
JWT_SECRET: Final[str] = os.getenv("JWT_SECRET", "your_secret_key")

engine = create_engine(URL_DB, pool_size=10)
LocalSession = sessionmaker(bind=engine)
Base = declarative_base()


def session_factory():
    session = LocalSession()
    try:
        yield session
    finally:
        session.close()


redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

formater = logging.Formatter(fmt="%(asctime)s-%(levelname)s-%(message)s")
handler = logging.FileHandler("./logs/device.log")
handler.setFormatter(formater)
logger = logging.getLogger("device-management")
logger.setLevel(logging.INFO)
if not logger.handlers:
    logger.addHandler(handler)
