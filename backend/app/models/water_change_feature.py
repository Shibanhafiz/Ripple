import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
from app.models.base import Base
class WaterChangeFeature(Base):
    __tablename__ = "water_change_features"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    lake_id: Mapped[int] = mapped_column(sa.ForeignKey("lakes.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_run_id: Mapped[int | None] = mapped_column(sa.ForeignKey("analysis_runs.id", ondelete="SET NULL"), nullable=True, index=True)
    change_type: Mapped[str] = mapped_column(sa.String(50), nullable=False)
    geom = mapped_column(Geometry("MULTIPOLYGON", srid=4326), nullable=False)
    area_ha: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    t1_date: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    t2_date: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
    lake = relationship("Lake", back_populates="changes")
    __table_args__ = (sa.Index("ix_water_change_features_geom", "geom", postgresql_using="gist"),)
