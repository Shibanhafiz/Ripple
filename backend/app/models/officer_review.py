import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
class OfficerReview(Base):
    __tablename__ = "officer_reviews"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    candidate_id: Mapped[int] = mapped_column(sa.ForeignKey("encroachment_candidates.id", ondelete="CASCADE"), nullable=False, index=True)
    officer_id: Mapped[int | None] = mapped_column(sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    decision: Mapped[str | None] = mapped_column(sa.String(50), nullable=True)
    notes: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
    officer = relationship("User", back_populates="reviews")
