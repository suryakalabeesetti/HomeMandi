from sqlalchemy import Column, Integer, String

from app.database import Base


class PlatformSetting(Base):
    """Simple key/value store for platform-wide configuration (commission %, delivery fee, etc.)."""

    __tablename__ = "platform_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(String(255), nullable=False)
    description = Column(String(255), nullable=True)
