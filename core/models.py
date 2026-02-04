"""Base SQLAlchemy models for the application."""
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import Column, Integer, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from .database import Base


class BaseModel(Base):
    """Base model with common fields.
    
    Attributes:
        id: Primary key for the model
        created_at: Timestamp when the record was created
        updated_at: Timestamp when the record was last updated
    """
    __abstract__ = True
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now()
    )
    
    def to_dict(self) -> dict[str, Any]:
        """Convert model to dictionary.
        
        Returns:
            dict: Dictionary representation of the model
        """
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }


class TimestampMixin:
    """Mixin for adding created_at and updated_at timestamps to models.
    
    Attributes:
        created_at: Timestamp when the record was created
        updated_at: Timestamp when the record was last updated
    """
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now()
    )


class SoftDeleteMixin:
    """Mixin for soft delete functionality.
    
    Attributes:
        deleted_at: Timestamp when the record was soft deleted (None if not deleted)
    """
    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), 
        nullable=True
    )
    
    @property
    def is_deleted(self) -> bool:
        """Check if the record is soft deleted.
        
        Returns:
            bool: True if the record is soft deleted, False otherwise
        """
        return self.deleted_at is not None
