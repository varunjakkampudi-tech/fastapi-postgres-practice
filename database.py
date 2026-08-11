from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

dbURL = "postgresql://postgres:12345@localhost:5432/test"
engine = create_engine(dbURL)
session = sessionmaker(bind=engine)
