import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action: Mapped[str] = mapped_column(sa.String(100), nullable=False)
    target_type: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    target_id: Mapped[int | None] = mapped_column(sa.Integer, nullable=True)
    details_json: Mapped[dict | None] = mapped_column(sa.JSON, nullable=True)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
