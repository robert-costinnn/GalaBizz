"""Model de date: firma + indicatorii financiari pe an fiscal.

Decizie de proiectare: datele "de identificare" (denumire, judet...) stau pe
`Firma`, iar cifrele pe an stau pe `FirmaFinanciar` (un rand per an). Asa
putem avea istoric si compara anul N cu N-1 fara sa duplicam firma.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Firma(Base):
    __tablename__ = "firme"

    cui: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    denumire: Mapped[str | None] = mapped_column(String(255), index=True)
    cod_caen: Mapped[str | None] = mapped_column(String(8), index=True)
    caen_diviziune: Mapped[str | None] = mapped_column(String(4), index=True)
    domeniu: Mapped[str | None] = mapped_column(String(128), index=True)
    judet: Mapped[str | None] = mapped_column(String(64), index=True)
    localitate: Mapped[str | None] = mapped_column(String(128), index=True)
    stare: Mapped[str] = mapped_column(String(24), default="necunoscut", index=True)

    creat_la: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actualizat_la: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    financiar: Mapped[list["FirmaFinanciar"]] = relationship(
        back_populates="firma", cascade="all, delete-orphan"
    )


class FirmaFinanciar(Base):
    __tablename__ = "firma_financiar"
    __table_args__ = (
        UniqueConstraint("cui", "an_fiscal", name="uq_firma_financiar_cui_an"),
        Index("ix_firma_financiar_an_profit", "an_fiscal", "profit_net"),
        Index("ix_firma_financiar_an_ca", "an_fiscal", "cifra_afaceri"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cui: Mapped[int] = mapped_column(BigInteger, ForeignKey("firme.cui", ondelete="CASCADE"), index=True)
    an_fiscal: Mapped[int] = mapped_column(Integer, index=True)

    cifra_afaceri: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    profit_net: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    marja_net: Mapped[Decimal | None] = mapped_column(Numeric(10, 4))
    nr_salariati: Mapped[int | None] = mapped_column(Integer)
    profit_per_angajat: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))

    are_bilant: Mapped[bool] = mapped_column(Boolean, default=True)
    sursa: Mapped[str] = mapped_column(String(64), default="MF")

    firma: Mapped[Firma] = relationship(back_populates="financiar")
