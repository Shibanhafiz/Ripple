import sqlalchemy as sa
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.models.base import Base
class Role(Base):
    __tablename__ = "roles"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(sa.String(50), unique=True, nullable=False)
    users = relationship("User", back_populates="role")
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    email: Mapped[str] = mapped_column(sa.String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    full_name: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    role_id: Mapped[int | None] = mapped_column(sa.ForeignKey("roles.id", ondelete="SET NULL"), nullable=True)
    is_active: Mapped[bool] = mapped_column(sa.Boolean, default=True)
    created_at: Mapped[str] = mapped_column(sa.DateTime, server_default=sa.func.now())
    role = relationship("Role", back_populates="users")
    reports = relationship("CitizenReport", back_populates="citizen")
    reviews = relationship("OfficerReview", back_populates="officer")
