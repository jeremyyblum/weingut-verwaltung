from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship
from .utils import Base

if TYPE_CHECKING:
    from .lagerbestand import Lagerbestand
    from .lieferung import Lieferung

class Lager(Base):
    __tablename__ = "lager"
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )
    name: Mapped[str] = mapped_column(
        nullable=False,
        doc="Der Name des Lagers"
    )
    strasse: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Straße, in der sich das Lager befindet"
    )
    plz: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Postleitzahl des Lagers"
    )
    stadt: Mapped[str] = mapped_column(
        nullable=False,
        doc="Die Stadt, in der sich das Lager befindet"
    )
    land: Mapped[str] = mapped_column(
        nullable=False,
        doc="Das Land, in dem sich das Lager befindet"
    )

    lagerbestaende: Mapped[list["Lagerbestand"]] = relationship(back_populates="lager", cascade="all, delete-orphan")
    lieferungen: Mapped[list["Lieferung"]] = relationship(back_populates="lager")
