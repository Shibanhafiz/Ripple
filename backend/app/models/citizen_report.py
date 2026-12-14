import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
from app.models.base import Base
class CitizenReport(Base):
    __tablename__ = "citizen_reports"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    citizen_id: Mapped[int | None] = mapped_column(sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    lake_id: Mapped[int | None] = mapped_column(sa.ForeignKey("lakes.id", ondelete="SET NULL"), nullable=True, index=True)
    title: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
    geom = mapped_column(Geometry("POINT", srid=4326), nullable=False)
    photo_paths_json: Mapped[list | None] = mapped_column(sa.JSON, nullable=True)
    status: Mapped[str] = mapped_column(sa.String(50), default="submitted")
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
    updated_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now())
    citizen = relationship("User", back_populates="reports")
    __table_args__ = (sa.Index("ix_citizen_reports_geom", "geom", postgresql_using="gist"),)
