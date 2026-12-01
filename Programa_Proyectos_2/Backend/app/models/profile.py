from sqlalchemy import Column, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID

from app.models.base import Base


class Profile(Base):
    """Existing public profile; Auth users and passwords remain managed by Supabase."""

    __tablename__ = "profiles"
    id = Column(UUID(as_uuid=True), primary_key=True)
    name = Column(String, nullable=False)
    role = Column(String, nullable=False, default="driver")
    driver_id = Column(
        UUID(as_uuid=True), ForeignKey("drivers.id", ondelete="SET NULL")
    )
    avatar_initials = Column(String, nullable=False, default="XX")
