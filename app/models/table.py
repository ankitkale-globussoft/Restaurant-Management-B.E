import enum
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Enum as SqlEnum

from app.models.base import Base

class TableStatus(str, enum.Enum):
    AVAILABLE = "AVAILABLE"
    OCCUPIED = "OCCUPIED"
    RESERVED = "RESERVED"
    CLEANING = "CLEANING"

class Table(Base):
    __tablename__ = "table"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    table_number: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, default=2)
    status: Mapped[TableStatus] = mapped_column(
        SqlEnum(TableStatus), 
        default=TableStatus.AVAILABLE,
        nullable=False
    )
