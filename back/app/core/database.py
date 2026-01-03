from app.models import Account, Profile, RefreshTokenDB, Message

from app.core.config import settings

from sqlmodel import SQLModel, create_engine


engine = create_engine(settings.SQLALCHEMY_DATABASE_URI, echo=settings.DATABASE_ECHO)


def create_db_and_tables():
    # This works because the models are already imported and registered from app.models
    SQLModel.metadata.create_all(engine)
