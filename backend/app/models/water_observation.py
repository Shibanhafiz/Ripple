import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
class WaterObservation(Base):
    __tablename__ = "water_observations"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    lake_id: Mapped[int] = mapped_column(sa.ForeignKey("lakes.id", ondelete="CASCADE"), nullable=False, index=True)
    scene_id: Mapped[str | None] = mapped_column(sa.String(255), nullable=True, index=True)
    acquisition_date: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    satellite: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    cloud_percentage: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    water_area_ha: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    mndwi_threshold: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    data_quality: Mapped[str | None] = mapped_column(sa.String(50), nullable=True)
    processing_status: Mapped[str] = mapped_column(sa.String(50), default="pending")
    file_path: Mapped[str | None] = mapped_column(sa.String(500), nullable=True)
    is_demo: Mapped[bool] = mapped_column(sa.Boolean, default=False)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
    lake = relationship("Lake", back_populates="observations")
