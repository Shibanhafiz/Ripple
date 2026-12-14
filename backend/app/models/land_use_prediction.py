import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from geoalchemy2 import Geometry
from app.models.base import Base
class LandUsePrediction(Base):
    __tablename__ = "land_use_predictions"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    change_feature_id: Mapped[int | None] = mapped_column(sa.ForeignKey("water_change_features.id", ondelete="SET NULL"), nullable=True, index=True)
    predicted_class: Mapped[str] = mapped_column(sa.String(50), nullable=False)
    confidence: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    model_version: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    features_json: Mapped[dict | None] = mapped_column(sa.JSON, nullable=True)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
