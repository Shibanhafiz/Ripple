import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
class AnalysisRun(Base):
    __tablename__ = "analysis_runs"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    lake_id: Mapped[int] = mapped_column(sa.ForeignKey("lakes.id", ondelete="CASCADE"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(sa.String(50), default="pending")
    t1_scene_id: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    t2_scene_id: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    t1_date: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    t2_date: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    threshold: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    config_json: Mapped[dict | None] = mapped_column(sa.JSON, nullable=True)
    started_at: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    completed_at: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    error_message: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
    model_version: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    data_quality_warnings: Mapped[list | None] = mapped_column(sa.JSON, nullable=True)
