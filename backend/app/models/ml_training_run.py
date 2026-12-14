import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
class MlTrainingRun(Base):
    __tablename__ = "ml_training_runs"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    model_id: Mapped[int | None] = mapped_column(sa.ForeignKey("ml_models.id", ondelete="SET NULL"), nullable=True, index=True)
    status: Mapped[str] = mapped_column(sa.String(50), default="pending")
    started_at: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    completed_at: Mapped[str | None] = mapped_column(sa.DateTime, nullable=True)
    metrics_json: Mapped[dict | None] = mapped_column(sa.JSON, nullable=True)
    artifact_path: Mapped[str | None] = mapped_column(sa.String(500), nullable=True)
    error_message: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
