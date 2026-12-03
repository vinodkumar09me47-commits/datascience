import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()
engine = create_engine(URL.create("postgresql+psycopg", username=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], host=os.environ["DB_HOST"], port=int(os.environ["DB_PORT"]), database=os.environ["DB_NAME"]), pool_pre_ping=True)
Session = sessionmaker(bind=engine)
class Base(DeclarativeBase):
    pass

def get_db():
    with Session() as db:
        yield db
