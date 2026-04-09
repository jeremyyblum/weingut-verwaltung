from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .utils import Base

if TYPE_CHECKING:
    from .lager import Lager
    from .wein import Wein

class Lagerbestand(Base):
    __tablename__ = "lagerbestand"
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )
    wein_id: Mapped[int] = mapped_column(
        ForeignKey("wein.id"),
        nullable=False,
        doc="Die ID des Weins, der im Lagerbestand geführt wird"
    )
    lager_id: Mapped[int] = mapped_column(
        ForeignKey("lager.id"),
        nullable=False,
        doc="Die ID des Lagers, in dem der Wein gelagert wird"
    )
    quantitaet: Mapped[int] = mapped_column(
        nullable=False,
        doc="Die Menge des Weins im Lagerbestand"
    )

    wein: Mapped["Wein"] = relationship(back_populates="lagerbestaende")
    lager: Mapped["Lager"] = relationship(back_populates="lagerbestaende")