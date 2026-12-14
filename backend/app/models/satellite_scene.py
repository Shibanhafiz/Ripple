import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
class SatelliteScene(Base):
    __tablename__ = "satellite_scenes"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    lake_id: Mapped[int] = mapped_column(sa.ForeignKey("lakes.id", ondelete="CASCADE"), nullable=False, index=True)
    scene_id: Mapped[str] = mapped_column(sa.String(255), nullable=False, index=True)
    satellite: Mapped[str] = mapped_column(sa.String(100), nullable=False)
    acquisition_date: Mapped[str] = mapped_column(sa.DateTime, nullable=False)
    cloud_percentage: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    data_quality: Mapped[str | None] = mapped_column(sa.String(50), nullable=True)
    file_path: Mapped[str | None] = mapped_column(sa.String(500), nullable=True)
    is_demo: Mapped[bool] = mapped_column(sa.Boolean, default=False)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
