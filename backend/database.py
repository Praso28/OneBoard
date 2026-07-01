from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

from config import DATABASE_URL, ROLE_MODEL_MAP, OLLAMA_HOST

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    pool_recycle=1800
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def seed_default_configs(db):
    from models import SystemConfig
    for role, model in ROLE_MODEL_MAP.items():
        if not db.query(SystemConfig).filter_by(role=role).first():
            db.add(SystemConfig(role=role, model_name=model, endpoint_url=OLLAMA_HOST))
    db.commit()
