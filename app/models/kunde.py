from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .utils import Base

if TYPE_CHECKING:
    from .bestellung import Bestellung

class Kunde(Base):
    __tablename__ = "kunde"
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )
    vorname: Mapped[str] = mapped_column(
        nullable=False,
        doc="Der Vorname des Kunden"
    )
    nachname: Mapped[str] = mapped_column(
        nullable=False,
        doc="Der Nachname des Kunden"
    )
    email: Mapped[str] = mapped_column(
        nullable=False,
        unique=True,
        doc="Die E-Mail-Adresse des Kunden"
    )
    telefonnummer: Mapped[str] = mapped_column(
        nullable=True,
        doc="Die Telefonnummer des Kunden"
    )
    kunde_seit: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        doc="Das Datum, an dem der Kunde erstellt wurde"
    )
    strasse: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Straße, in der der Kunde wohnt"
    )
    plz: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Postleitzahl des Wohnorts des Kunden"
    )
    stadt: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Stadt, in der der Kunde wohnt"
    )
    land: Mapped[str] = mapped_column(
        nullable=False,
        doc="Das Land, in dem der Kunde wohnt"
    )

    bestellungen: Mapped[list["Bestellung"]] = relationship(back_populates="kunde", cascade="all, delete-orphan")
