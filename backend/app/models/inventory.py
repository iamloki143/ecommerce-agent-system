
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.session import Base


class Inventory(Base):
    __tablename__ = "inventory"

    __table_args__ = (
        CheckConstraint("quantity >= 0", name="check_inventory_quantity"),
        CheckConstraint("reserved_quantity >= 0", name="check_reserved_quantity"),
        CheckConstraint(
            "reserved_quantity <= quantity",
            name="check_reserved_not_above_quantity"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"), unique=True, nullable=False
    )

    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    reserved_quantity: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
