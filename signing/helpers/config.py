from typing import Final
import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

EXPIRE_TIME: Final[str] = os.getenv("EXPIRE_TIME", os.getenv("JWT_EXPIRE_MINUTES", "60"))
SECRET_KEY: Final[str] = os.getenv("SECRET_KEY", os.getenv("JWT_SECRET", "your_secret_key"))
USER_DB: Final[str] = os.getenv("USER_DB", "admin")
PASSWORD_DB: Final[str] = os.getenv("PASSWORD_DB", "1234")
NAME_DB: Final[str] = os.getenv("NAME_DB", "db_auth")
SERVER_DB: Final[str] = os.getenv("SERVER_DB", "localhost")
URL_DB: Final[str] = (
    f"postgresql+psycopg2://{USER_DB}:{PASSWORD_DB}@{SERVER_DB}:5432/{NAME_DB}"
)

engine = create_engine(URL_DB, pool_size=10)
LocalSession = sessionmaker(bind=engine)
Base = declarative_base()


def session_factory():
    session = LocalSession()
    try:
        yield session
    finally:
        session.close()


formater = logging.Formatter(fmt="%(asctime)s-%(levelname)s-%(message)s")
handler = logging.FileHandler("./logs/auth.log")
handler.setFormatter(formater)
logger = logging.getLogger("signing")
logger.setLevel(logging.INFO)
logger.addHandler(handler)
