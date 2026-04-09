from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .utils import Base

if TYPE_CHECKING:
    from .kunde import Kunde
    from .lieferung import Lieferung
    from .order_item import OrderItem

class Bestellung(Base):
    __tablename__ = "bestellung"
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )
    kunde_id: Mapped[int] = mapped_column(
        ForeignKey("kunde.id"),
        nullable=False,
        doc="Die ID des Kunden, der die Bestellung aufgegeben hat"
    )
    status: Mapped[str] = mapped_column(
        nullable=False,
        doc="Der Status der Bestellung, z.B. 'offen', 'in Bearbeitung', 'abgeschlossen'"
    )
    bestelldatum: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        doc="Das Datum, an dem die Bestellung aufgegeben wurde"
    )
    strasse: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Straße, an die die Bestellung geliefert werden soll"
    )
    plz: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Postleitzahl, an die die Bestellung geliefert werden soll"
    )
    stadt: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Stadt, an die die Bestellung geliefert werden soll"
    )
    land: Mapped[str] = mapped_column(
        nullable=False,
        doc="Das Land, an das die Bestellung geliefert werden soll"
    )

    kunde: Mapped["Kunde"] = relationship(back_populates="bestellungen")
    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="bestellung", cascade="all, delete-orphan")
    lieferungen: Mapped[list["Lieferung"]] = relationship(back_populates="bestellung", cascade="all, delete-orphan")
