from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

SQLALCHEMY_DATABASE_URI = settings.SQLALCHEMY_DATABASE_URI
engine = create_engine(SQLALCHEMY_DATABASE_URI, echo=True, connect_args={"check_same_thread": False})
sync_session = sessionmaker(
    bind=engine, class_=Session, expire_on_commit=False, autoflush=False
)
