"""Contractul API v1 (propunere initiala - owner: Membrul 2).

Decizie importanta de echipa:
    * in baza de date si in ETL folosim numele romanesti (`denumire`, `judet`)
      - identice cu contractul data-analysis, ca sa nu traducem de 2 ori;
    * in API expunem camelCase (`name`, `city`), identic cu interfetele
      TypeScript deja scrise de frontend.
Traducerea se face o singura data, aici, prin `alias_generator`.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


def to_camel(text: str) -> str:
    first, *rest = text.split("_")
    return first + "".join(part.capitalize() for part in rest)


class ApiModel(BaseModel):
    """Baza comuna: accepta si populeaza atat snake_case cat si camelCase."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class CompanyOut(ApiModel):
    """O firma, asa cum o consuma frontend-ul (`Company` in TS)."""

    id: int = Field(description="CUI-ul firmei (cheie primara)")
    name: str | None = None
    cui: str = Field(description="CUI ca string, fara prefix RO")
    address: str | None = Field(default=None, description="Adresa completa, daca exista")
    city: str | None = None
    county: str | None = None
    caen_code: str | None = None
    caen_division: str | None = None
    domain: str | None = None
    revenue: Decimal | None = Field(default=None, description="Cifra de afaceri, RON")
    net_profit: Decimal | None = Field(default=None, description="Profit net, RON")
    net_margin: Decimal | None = Field(default=None, description="marja_net (0..1)")
    employees: int | None = None
    profit_per_employee: Decimal | None = None
    year: int | None = None
    status: str = "necunoscut"


class CompanyTopOut(ApiModel):
    """Element de clasament: firma + pozitia in top."""

    rank: int
    company: CompanyOut


class DomainOut(ApiModel):
    """Un domeniu de activitate agregat."""

    code: str = Field(description="diviziunea CAEN (2 cifre)")
    name: str | None = None
    companies_count: int = 0
    total_revenue: Decimal | None = None
    total_profit: Decimal | None = None
    median_margin: Decimal | None = None


class StatisticsOut(ApiModel):
    """Statisticile din dashboard (`DashboardStatistics` in TS)."""

    total_companies: int = 0
    total_revenue: Decimal | None = None
    total_profit: Decimal | None = None
    profitable_companies: int = 0
    total_domains: int = 0
    year: int | None = None


class PageMeta(ApiModel):
    page: int = 1
    page_size: int = 25
    total_items: int = 0
    total_pages: int = 0


class PaginatedResponse(ApiModel, Generic[T]):
    """Raspuns paginat generic: `{"items": [...], "meta": {...}}`."""

    items: list[T]
    meta: PageMeta
