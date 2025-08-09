# database/session.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.tax_record import Base
import os

class DatabaseManager:
    def __init__(self, db_path=None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), '../secure_data/tax_data.db')
        self.db_path = db_path
        self.db_url = f'sqlite:///{os.path.abspath(self.db_path)}'
        self.engine = create_engine(self.db_url, connect_args={"check_same_thread": False})
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    def init_db(self, base):
        base.metadata.create_all(bind=self.engine)
        print("[INFO] Database tables created.")

database_manager = DatabaseManager()
def init_db():
    database_manager.init_db(Base)
    # cd Application; ..\Application\venv\Scripts\python.exe -c "from database.session import init_db; init_db()"
