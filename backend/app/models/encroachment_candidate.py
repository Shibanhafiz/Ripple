import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
from app.models.base import Base
class EncroachmentCandidate(Base):
    __tablename__ = "encroachment_candidates"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    lake_id: Mapped[int] = mapped_column(sa.ForeignKey("lakes.id", ondelete="CASCADE"), nullable=False, index=True)
    change_feature_id: Mapped[int | None] = mapped_column(sa.ForeignKey("water_change_features.id", ondelete="SET NULL"), nullable=True, index=True)
    geom = mapped_column(Geometry("MULTIPOLYGON", srid=4326), nullable=False)
    area_ha: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    land_use_class: Mapped[str] = mapped_column(sa.String(50), nullable=False)
    model_confidence: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    candidate_score: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    supporting_indices_json: Mapped[dict | None] = mapped_column(sa.JSON, nullable=True)
    t1_date: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    t2_date: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    model_version: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    detection_method: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    review_status: Mapped[str] = mapped_column(sa.String(50), default="pending")
    officer_notes: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
    updated_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now())
    lake = relationship("Lake", back_populates="candidates")
    __table_args__ = (sa.Index("ix_encroachment_candidates_geom", "geom", postgresql_using="gist"),)
