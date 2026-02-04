"""
Base models for the application.
"""
from datetime import datetime
from typing import Any

from sqlalchemy import Column, DateTime
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base model class that provides common functionality to all models."""
    __abstract__ = True
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    @declared_attr
    def __tablename__(cls) -> str:
        """Generate table name from model name.
        
        Converts CamelCase class name to snake_case table name.
        Example: MyModel -> my_models
        
        Returns:
            str: Generated table name
        """
        name = ''.join(['_' + i.lower() if i.isupper() else i for i in cls.__name__])
        return name.lstrip('_') + 's'
