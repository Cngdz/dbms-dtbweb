from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Thay đổi user, password, host, port cho phù hợp với MySQL của bạn
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:Cuong2005%40@localhost:3308/classicmodels"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()