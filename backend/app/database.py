from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


engine = create_engine("sqlite+pysqlite:///./database.db", echo=True)


Base = declarative_base()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()  # ouvre une session
    try:
        yield db          # donne la session au endpoint
    finally:
        db.close()        # ferme toujours la session, même si erreur
