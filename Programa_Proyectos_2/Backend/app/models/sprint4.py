import uuid

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, Uuid, text
from sqlalchemy.dialects.postgresql import JSONB

from app.models.base import Base


class SustainabilitySetting(Base):
    __tablename__ = "sustainability_settings"
    id = Column(Integer, primary_key=True)
    data = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=False)


class RouteRevision(Base):
    __tablename__ = "route_revisions"
    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    route_id = Column(
        Uuid(as_uuid=True), ForeignKey("routes.id", ondelete="SET NULL"), index=True
    )
    route_code = Column(String, nullable=False)
    actor_id = Column(Uuid(as_uuid=True), nullable=False)
    reason = Column(String, nullable=False)
    outcome = Column(String, nullable=False)
    elapsed_ms = Column(Integer, nullable=False)
    before = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=False)
    after = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=True)
    request = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=False)
    result = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=False)
    created_at = Column(
        DateTime(timezone=True), server_default=text("CURRENT_TIMESTAMP")
    )
