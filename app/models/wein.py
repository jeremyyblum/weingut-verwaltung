from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .utils import Base

if TYPE_CHECKING:
    from .lagerbestand import Lagerbestand
    from .order_item import OrderItem
    from .region import Region

class Wein(Base):
    __tablename__ = "wein"
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )
    region_id: Mapped[int] = mapped_column(
        ForeignKey("region.id"),
        nullable=False,
        doc="Die ID der Region, aus der der Wein stammt"
    )
    alkoholgehalt: Mapped[float] = mapped_column(
        nullable=False,
        doc="Der Alkoholgehalt des Weins in Prozent"
    )
    jahrgang: Mapped[int] = mapped_column(
        nullable=False,
        doc="Das Jahr, in dem die Trauben geerntet wurden"
    )
    name: Mapped[str] = mapped_column(
        nullable=False,
        doc="Der Name des Weins"
    )
    rebsorte: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Rebsorte, aus der der Wein hergestellt wurde"
    )
    preis: Mapped[float] = mapped_column(
        nullable=False,
        doc="Der Preis des Weins in Euro"
    )
    beschreibung: Mapped[str] = mapped_column(
        nullable=True,
        doc="Eine Beschreibung des Weins"
    )
    auszeichnungen: Mapped[str] = mapped_column(
        nullable=True,
        doc="Auszeichnungen, die der Wein erhalten hat"
    )

    region: Mapped["Region"] = relationship(back_populates="weine")
    lagerbestaende: Mapped[list["Lagerbestand"]] = relationship(back_populates="wein", cascade="all, delete-orphan")
    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="wein")