from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .utils import Base

if TYPE_CHECKING:
    from .bestellung import Bestellung
    from .wein import Wein


class OrderItem(Base):
    __tablename__ = "order_item"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )
    bestellung_id: Mapped[int] = mapped_column(
        ForeignKey("bestellung.id"),
        nullable=False,
        doc="Die ID der Bestellung, zu der dieses OrderItem gehört"
    )
    wein_id: Mapped[int] = mapped_column(
        ForeignKey("wein.id"),
        nullable=False,
        doc="Die ID des Weins, der in diesem OrderItem enthalten ist"
    )
    quantitaet: Mapped[int] = mapped_column(
        nullable=False,
        doc="Die Menge des Weins in diesem OrderItem"
    )
    stueckpreis: Mapped[float] = mapped_column(
        nullable=False,
        doc="Der Stückpreis des Weins in diesem OrderItem"
    )

    bestellung: Mapped["Bestellung"] = relationship(back_populates="order_items")
    wein: Mapped["Wein"] = relationship(back_populates="order_items")