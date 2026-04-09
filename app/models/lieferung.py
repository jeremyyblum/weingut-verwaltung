from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .utils import Base

if TYPE_CHECKING:
    from .bestellung import Bestellung
    from .lager import Lager


class Lieferung(Base):
    __tablename__ = "lieferung"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )
    bestellung_id: Mapped[int] = mapped_column(
        ForeignKey("bestellung.id"),
        nullable=False,
        doc="Die ID der Bestellung, zu der diese Lieferung gehört"
    )
    lager_id: Mapped[int] = mapped_column(
        ForeignKey("lager.id"),
        nullable=False,
        doc="Die ID des Lagers, aus dem die Lieferung erfolgt"
    )
    status: Mapped[str] = mapped_column(
        nullable=False,
        doc="Der Status der Lieferung, z.B. 'vorbereitet', 'versendet', 'zugestellt'"
    )
    versanddatum: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        doc="Das Datum, an dem die Lieferung versandt wurde"
    )

    bestellung: Mapped["Bestellung"] = relationship(back_populates="lieferungen")
    lager: Mapped["Lager"] = relationship(back_populates="lieferungen")