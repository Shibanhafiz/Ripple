import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
class MLModel(Base):
    __tablename__ = "ml_models"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(sa.String(100), nullable=False)
    version: Mapped[str] = mapped_column(sa.String(100), nullable=False, index=True)
    model_type: Mapped[str] = mapped_column(sa.String(100), default="random_forest")
    file_path: Mapped[str | None] = mapped_column(sa.String(500), nullable=True)
    status: Mapped[str] = mapped_column(sa.String(50), default="untrained")
    metrics_json: Mapped[dict | None] = mapped_column(sa.JSON, nullable=True)
    feature_list_json: Mapped[list | None] = mapped_column(sa.JSON, nullable=True)
    training_samples: Mapped[int] = mapped_column(sa.Integer, default=0)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
