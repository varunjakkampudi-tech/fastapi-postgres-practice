import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


database_url = os.environ.get("DATABASE_URL")
if not database_url:
    raise RuntimeError("Set DATABASE_URL before starting the practice API.")

engine = create_engine(database_url)
session = sessionmaker(bind=engine)
