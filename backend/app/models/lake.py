import sqlalchemy as sa
from sqlalchemy.orm import relationship, Mapped, mapped_column
from geoalchemy2 import Geometry
from app.models.base import Base
class Lake(Base):
    __tablename__ = "lakes"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(sa.String(255), nullable=False, index=True)
    district: Mapped[str | None] = mapped_column(sa.String(100), nullable=True, index=True)
    taluk: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    location: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    status: Mapped[str] = mapped_column(sa.String(50), default="registered")
    is_demo: Mapped[bool] = mapped_column(sa.Boolean, default=False)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
    updated_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now())
    boundaries = relationship("LakeBoundary", back_populates="lake", cascade="all, delete-orphan")
    observations = relationship("WaterObservation", back_populates="lake", cascade="all, delete-orphan")
    changes = relationship("WaterChangeFeature", back_populates="lake", cascade="all, delete-orphan")
    candidates = relationship("EncroachmentCandidate", back_populates="lake", cascade="all, delete-orphan")
class LakeBoundary(Base):
    __tablename__ = "lake_boundaries"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    lake_id: Mapped[int] = mapped_column(sa.ForeignKey("lakes.id", ondelete="CASCADE"), nullable=False, index=True)
    geom = mapped_column(Geometry("MULTIPOLYGON", srid=4326), nullable=False)
    source: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    provenance: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
    lake = relationship("Lake", back_populates="boundaries")
    __table_args__ = (sa.Index("ix_lake_boundaries_geom", "geom", postgresql_using="gist"),)
