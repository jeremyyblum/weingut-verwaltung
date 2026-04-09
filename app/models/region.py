from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship
from .utils import Base

if TYPE_CHECKING:
    from .wein import Wein

class Region(Base):
    __tablename__ = "region"
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )
    subregion: Mapped[str] = mapped_column(
        nullable=True,
        doc="Die Subregion der Weinregion, falls vorhanden"
    )
    land: Mapped[str] = mapped_column(
        nullable=False,
        doc="Das Land, in dem sich die Weinregion befindet"
    )
    name: Mapped[str] = mapped_column(
        nullable=False,
        doc="Der Name der Weinregion"
    )
    beschreibung: Mapped[str] = mapped_column(
        nullable=True,
        doc="Eine Beschreibung der Weinregion"
    )

    weine: Mapped[list["Wein"]] = relationship(back_populates="region", cascade="all, delete-orphan")
