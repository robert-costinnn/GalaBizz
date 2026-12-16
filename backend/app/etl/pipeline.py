"""Pipeline ETL: raw -> staging -> output + raport de calitate a datelor.

Reguli de baza (contract de date, sec. 9-10 din documentatia data-analysis):
    * un CUI = o firma = o intrare (deduplicare)
    * lipsa de date = None, niciodata zero
    * sumele sunt in RON, asa cum vin din sursa (unitatea se confirma in E1)
    * fiecare cifra e trasabila: sursa -> rand -> fisier de output
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from dataclasses import dataclass, field, asdict
from datetime import UTC, datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Iterable, Sequence

from app.etl import caen, normalizers, readers, validators
from app.utils.logging import get_logger

logger = get_logger(__name__)

OUTPUT_COLUMNS: tuple[str, ...] = (
    "cui",
    "denumire",
    "cod_caen",
    "caen_diviziune",
    "domeniu",
    "judet",
    "localitate",
    "stare",
    "stare_sursa",
    "an_fiscal",
    "cifra_afaceri",
    "profit_net_brut",
    "pierdere_neta_brut",
    "profit_net",
    "marja_net",
    "nr_salariati",
    "profit_per_angajat",
    "are_bilant",
    "sursa",
    "sursa_bilant",
)

_TWO = Decimal("0.01")
_FOUR = Decimal("0.0001")


@dataclass
class FirmaRecord:
    """O firma normalizata + indicatorii derivati (un rand de output)."""

    cui: int
    denumire: str | None = None
    cod_caen: str | None = None
    caen_diviziune: str | None = None
    domeniu: str | None = None
    judet: str | None = None
    localitate: str | None = None
    stare: str = "necunoscut"
    stare_sursa: str | None = None
    an_fiscal: int | None = None
    cifra_afaceri: Decimal | None = None
    profit_net_brut: Decimal | None = None
    pierdere_neta_brut: Decimal | None = None
    profit_net: Decimal | None = None
    marja_net: Decimal | None = None
    nr_salariati: int | None = None
    profit_per_angajat: Decimal | None = None
    are_bilant: bool = False
    sursa: str = "MF"
    sursa_bilant: str | None = None

    def as_row(self) -> dict[str, object]:
        return {column: getattr(self, column) for column in OUTPUT_COLUMNS}


@dataclass
class QualityReport:
    """Raportul de calitate - intra in `date/output/` si il citeste QA."""

    generat_la: str = field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds"))
    an_fiscal: int | None = None
    fisiere_sursa: list[dict[str, object]] = field(default_factory=list)
    citite: dict[str, int] = field(default_factory=dict)
    respingeri: dict[str, int] = field(default_factory=dict)
    anomalii: dict[str, int] = field(default_factory=dict)
    duplicate: int = 0
    acoperire: dict[str, int] = field(default_factory=dict)
    valori_nule: dict[str, int] = field(default_factory=dict)
    reconciliere: dict[str, object] = field(default_factory=dict)
    avertismente: list[str] = field(default_factory=list)
    esantion_respins: list[dict[str, object]] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _quantize(value: Decimal | None, quant: Decimal) -> Decimal | None:
    if value is None:
        return None
    return value.quantize(quant, rounding=ROUND_HALF_UP)


_BANK_FILE = re.compile(r"inst(it)?_?de_?credit", re.IGNORECASE)


_YEAR = re.compile(r"(?<!\d)(20\d{2})(?!\d)")

CONFLICT_COLUMNS = ["cui", "camp", "valoare_pastrata", "sursa_pastrata", "valoare_ignorata", "sursa_ignorata"]


def _completeaza(baza: FirmaRecord, nou: FirmaRecord, conflicte: list[tuple]) -> FirmaRecord:
    """Completeaza golurile din `baza` cu ce aduce `nou`. Nu suprascrie si nu sterge nimic."""
    grupuri = {
        "cod_caen": ("cod_caen", "caen_diviziune", "domeniu"),
        "cifra_afaceri": ("cifra_afaceri",),
        "profit_net": ("profit_net", "profit_net_brut", "pierdere_neta_brut"),
        "nr_salariati": ("nr_salariati",),
    }
    pastrata, ignorata = baza.sursa_bilant, nou.sursa_bilant
    completat = False
    for camp, campuri in grupuri.items():
        veche, adusa = getattr(baza, camp), getattr(nou, camp)
        if adusa is None:
            continue
        if veche is None:
            for nume in campuri:
                setattr(baza, nume, getattr(nou, nume))
            completat = True
        elif veche != adusa:
            conflicte.append((baza.cui, camp, veche, pastrata, adusa, ignorata))
    if completat:
        baza.marja_net = _ratio(baza.profit_net, baza.cifra_afaceri, _FOUR)
        baza.profit_per_angajat = _ratio(baza.profit_net, baza.nr_salariati, _TWO)
        if ignorata not in (pastrata or "").split("+"):
            baza.sursa_bilant = f"{pastrata}+{ignorata}"
    return baza


def _sursa_bilant(path: Path) -> str:
    """web_uu_an2025.txt -> "uu"; web_bl_bs_sl_an2025.txt -> "bl_bs_sl"; altfel numele fisierului."""
    match = re.match(r"web_(uu|bl_bs_sl|ir)_", path.name, re.IGNORECASE)
    return match.group(1).lower() if match else path.stem


def _ratio(numerator: Decimal | None, denominator: Decimal | int | None, quant: Decimal) -> Decimal | None:
    """Impartire defensiva: None sau numitor <= 0 => None (nu 0, nu inf)."""
    if numerator is None or denominator is None:
        return None
    divisor = Decimal(str(denominator))
    if divisor <= 0:
        return None
    return (numerator / divisor).quantize(quant, rounding=ROUND_HALF_UP)


class EtlPipeline:
    """Orchestreaza importul: bilanturi MF + identificare platitori."""

    MAX_REJECTED = 10_000  # cat pastram pentru fisierul de respinse

    def __init__(self, an_fiscal: int, out_dir: str | Path = "data/output") -> None:
        self.an_fiscal = an_fiscal
        self.out_dir = Path(out_dir)
        self.report = QualityReport(an_fiscal=an_fiscal)
        self.rejected: list[readers.RawBilant] = []
        self.conflicte: list[tuple] = []

    # ------------------------------------------------------------------ #
    # Pas 1 - bilanturi
    # ------------------------------------------------------------------ #
    def read_bilanturi(
        self, paths: str | Path | Sequence[str | Path], limit: int | None = None
    ) -> dict[int, FirmaRecord]:
        """Citeste unul sau mai multe fisiere de bilant intr-o singura lista, unica pe CUI.

        `limit` se aplica fiecarui fisier.
        """
        files = [paths] if isinstance(paths, (str, Path)) else list(paths)
        for path in files:  # verificam toate numele inainte de a citi ceva
            if _BANK_FILE.search(Path(path).name):
                raise ValueError(f"{Path(path).name}: bilanturile bancilor au alt format (I22/I23), nu se importa aici")

        for path in files:
            self._check_year(Path(path).name)

        companies: dict[int, FirmaRecord] = {}
        reasons: Counter[str] = Counter()
        anomalies: Counter[str] = Counter()
        read = 0

        for path in files:
            profile, rows = readers.iter_bilant(path, limit=limit)
            self._register_source(profile)
            sursa_bilant = _sursa_bilant(profile.path)

            for raw in rows:
                read += 1
                cui = normalizers.parse_cui(raw.cui)
                reason = validators.validate_cui(cui)
                if reason:
                    reasons[reason] += 1
                    self._add_rejection(reason, raw)
                    continue

                code = normalizers.normalize_caen(raw.caen)
                division = normalizers.caen_division(code)
                info = caen.resolve(code, division)

                profit = normalizers.parse_decimal(raw.profit)
                pierdere = normalizers.parse_decimal(raw.pierdere)
                cifra_afaceri = normalizers.parse_decimal(raw.cifra_afaceri)
                salariati = normalizers.parse_int(raw.salariati)

                for field_name, value in (("cifra_afaceri", cifra_afaceri), ("profit_net", profit)):
                    issue = validators.validate_financial(value, field_name)
                    if issue:  # valorile absurde se raporteaza, dar randul nu se pierde
                        anomalies[issue] += 1

                profit_net = None
                if profit is not None or pierdere is not None:
                    profit_net = (profit or Decimal(0)) - (pierdere or Decimal(0))

                record = FirmaRecord(
                    cui=cui,  # type: ignore[arg-type]
                    cod_caen=code,
                    caen_diviziune=division,
                    domeniu=info.domeniu,
                    an_fiscal=self.an_fiscal,
                    cifra_afaceri=cifra_afaceri,
                    profit_net_brut=profit,
                    pierdere_neta_brut=pierdere,
                    profit_net=profit_net,
                    marja_net=_ratio(profit_net, cifra_afaceri, _FOUR),
                    nr_salariati=salariati,
                    profit_per_angajat=_ratio(profit_net, salariati, _TWO),
                    are_bilant=True,
                    sursa=f"MF/bilanturi",
                    sursa_bilant=sursa_bilant,
                )

                if cui in companies:  # aceeasi firma: unim randurile, nu aruncam informatie
                    self.report.duplicate += 1
                    baza, nou = companies[cui], record
                    # intre fisiere castiga primul din comanda; in acelasi fisier, randul mai bogat
                    if baza.sursa_bilant == sursa_bilant and _richness(nou) > _richness(baza):
                        baza, nou = nou, baza
                    companies[cui] = _completeaza(baza, nou, self.conflicte)
                    continue
                companies[cui] = record

        self.report.citite["bilant_linii"] = read
        self.report.citite["bilant_cui_unice"] = len(companies)
        self.report.citite["diferente_intre_surse"] = len(self.conflicte)
        self.report.respingeri.update(reasons)
        self.report.anomalii.update(anomalies)
        logger.info("Bilanturi: %d linii citite, %d CUI-uri valide, %d duplicate",
                    read, len(companies), self.report.duplicate)
        return companies

    # ------------------------------------------------------------------ #
    # Pas 2 - identificare (nume, judet, localitate, stare)
    # ------------------------------------------------------------------ #
    def enrich_identificare(
        self,
        path: str | Path,
        companies: dict[int, FirmaRecord],
        limit: int | None = None,
    ) -> None:
        profile, rows = readers.iter_identificare(path, limit=limit)
        self._register_source(profile)

        wanted = set(companies)
        matched = 0
        read = 0
        reasons: Counter[str] = Counter()

        for raw in rows:
            read += 1
            cui = normalizers.parse_cui(raw.cui)
            if cui is None or cui not in wanted:
                if cui is None:
                    reasons["cui_lipsa_sau_nevalid"] += 1
                continue

            record = companies[cui]
            record.denumire = normalizers.clean_text(raw.denumire)
            judet = normalizers.normalize_judet(raw.judet)
            if judet is None and normalizers.clean_text(raw.judet):
                reasons["judet_nerecunoscut"] += 1
            record.judet = judet
            record.localitate = normalizers.normalize_localitate(raw.localitate, judet)
            record.stare = normalizers.normalize_stare(raw.stare)
            record.stare_sursa = normalizers.clean_text(raw.stare)
            matched += 1

        for key, value in (("identificare_linii", read), ("identificare_potriviri", matched)):
            self.report.citite[key] = self.report.citite.get(key, 0) + value
        self.report.respingeri.update(reasons)
        logger.info("Identificare: %d linii citite, %d potriviri pe CUI", read, matched)

    # ------------------------------------------------------------------ #
    # Pas 3 - finalizare + raport
    # ------------------------------------------------------------------ #
    def finalize(self, companies: dict[int, FirmaRecord]) -> list[FirmaRecord]:
        records = sorted(
            companies.values(),
            key=lambda rec: (rec.profit_net is None, -(rec.profit_net or Decimal(0)), rec.cui),
        )

        for record in records:
            if record.cod_caen is None:
                self.report.valori_nule["cod_caen"] = self.report.valori_nule.get("cod_caen", 0) + 1
            if record.domeniu is None and record.cod_caen:
                self.report.respingeri["caen_fara_domeniu"] = (
                    self.report.respingeri.get("caen_fara_domeniu", 0) + 1
                )

        self.report.acoperire = {
            "firme_output": len(records),
            "firme_cu_bilant": sum(1 for rec in records if rec.are_bilant),
            "firme_cu_denumire": sum(1 for rec in records if rec.denumire),
            "firme_cu_judet": sum(1 for rec in records if rec.judet),
            "firme_cu_caen": sum(1 for rec in records if rec.cod_caen),
            "firme_cu_ca": sum(1 for rec in records if rec.cifra_afaceri is not None),
            "firme_cu_profit": sum(1 for rec in records if rec.profit_net is not None),
            "firme_profitabile": sum(
                1 for rec in records if rec.profit_net is not None and rec.profit_net > 0
            ),
            "firme_inactive_sau_radiate": sum(
                1 for rec in records if rec.stare in {"radiata", "suspendata", "faliment", "lichidare"}
            ),
        }

        total_ca = sum((rec.cifra_afaceri for rec in records if rec.cifra_afaceri), Decimal(0))
        total_profit = sum((rec.profit_net for rec in records if rec.profit_net), Decimal(0))
        self.report.reconciliere = {
            "suma_cifra_afaceri": str(total_ca),
            "suma_profit_net": str(total_profit),
            "unitate": "RON (de confirmat in E1: RON vs mii RON)",
        }

        self._add_unit_warning(records)
        if self.report.duplicate:
            self.report.avertismente.append(
                f"{self.report.duplicate} randuri duplicate pe CUI au fost unite (golurile completate, diferentele notate)."
            )
        return records

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _check_year(self, name: str) -> None:
        ani = {int(an) for an in _YEAR.findall(name)}
        if not ani:
            self.report.avertismente.append(f"{name}: nu are anul in nume, verifica daca e din {self.an_fiscal}.")
        elif ani != {self.an_fiscal}:
            gasit = ", ".join(map(str, sorted(ani)))
            raise readers.FisierNepotrivit(f"{name}: fisierul e din {gasit}, dar ai cerut anul {self.an_fiscal}")

    def _register_source(self, profile: readers.FileProfile) -> None:
        self.report.fisiere_sursa.append(
            {
                "fisier": profile.path.name,
                "marime_mb": round(profile.path.stat().st_size / 1_048_576, 2),
                "encoding": profile.encoding,
                "separator": profile.delimiter,
                "header": profile.has_header,
                "coloane_detectate": profile.n_columns,
            }
        )

    def _add_rejection(self, reason: str, raw: readers.RawBilant) -> None:
        """Pastreaza dovada respingerii, dar cu memorie marginita."""
        if len(self.report.esantion_respins) < 50:
            self.report.esantion_respins.append(
                {"motiv": reason, "linie": raw.linie, "cui_brut": raw.cui}
            )
        if len(self.rejected) < self.MAX_REJECTED:
            self.rejected.append(raw)

    def _add_unit_warning(self, records: list[FirmaRecord]) -> None:
        valori = sorted(
            rec.cifra_afaceri for rec in records if rec.cifra_afaceri and rec.cifra_afaceri > 0
        )
        if len(valori) < 100:
            return
        p99 = valori[int(len(valori) * 0.99)]
        if p99 < Decimal(10_000_000):
            self.report.avertismente.append(
                "p99(cifra_afaceri) < 10 mil. -> posibil ca sursa sa fie in MII RON. "
                "De confirmat unitatea inainte de publicare."
            )


def _richness(record: FirmaRecord) -> int:
    """Cat de complet e un rand (pentru alegerea intre duplicate)."""
    return sum(
        1
        for value in (record.cifra_afaceri, record.profit_net, record.nr_salariati, record.cod_caen)
        if value is not None
    )


def _json_number(value: Decimal | None) -> int | float | None:
    if value is None:
        return None
    if value == value.to_integral_value():
        return int(value)
    return float(value)


def record_to_json(record: FirmaRecord) -> dict[str, object]:
    """Formatul din contractul de date (snake_case, numere JSON)."""
    return {
        "cui": record.cui,
        "denumire": record.denumire,
        "cod_caen": record.cod_caen,
        "caen_diviziune": record.caen_diviziune,
        "domeniu": record.domeniu,
        "judet": record.judet,
        "localitate": record.localitate,
        "stare": record.stare,
        "stare_sursa": record.stare_sursa,
        "an_fiscal": record.an_fiscal,
        "cifra_afaceri": _json_number(record.cifra_afaceri),
        "profit_net": _json_number(record.profit_net),
        "marja_net": _json_number(record.marja_net),
        "nr_salariati": record.nr_salariati,
        "profit_per_angajat": _json_number(record.profit_per_angajat),
        "are_bilant": record.are_bilant,
        "sursa_bilant": record.sursa_bilant,
    }


def write_csv(records: Iterable[FirmaRecord], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        for record in records:
            writer.writerow(record.as_row())
    return path


def write_json(records: Iterable[FirmaRecord], path: str | Path, meta: dict[str, object]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"meta": meta, "firme": [record_to_json(record) for record in records]}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def run(
    bilant_path: str | Path | Sequence[str | Path],
    identificare_path: str | Path | Sequence[str | Path] | None,
    an_fiscal: int,
    out_dir: str | Path = "data/output",
    staging_dir: str | Path = "data/staging",
    limit: int | None = None,
) -> tuple[list[FirmaRecord], QualityReport, list[readers.RawBilant]]:
    """Ruleaza pipeline-ul cap-coada si scrie livrabilele."""
    pipeline = EtlPipeline(an_fiscal=an_fiscal, out_dir=out_dir)

    companies = pipeline.read_bilanturi(bilant_path, limit=limit)
    if identificare_path:
        files = [identificare_path] if isinstance(identificare_path, (str, Path)) else identificare_path
        for path in files:
            pipeline.enrich_identificare(path, companies, limit=limit)

    records = pipeline.finalize(companies)

    # staging: stadiul intermediar, util pentru debugging si reprocesare
    write_csv(records, Path(staging_dir) / f"firme_{an_fiscal}_staging.csv")

    meta = {
        "generat_la": pipeline.report.generat_la,
        "an_fiscal": an_fiscal,
        "numar_firme": len(records),
        "contract": "GalaBizz data contract v1",
        "sursa": "MF - situatii financiare anuale + identificare platitori",
    }
    write_csv(records, Path(out_dir) / f"firme_{an_fiscal}.csv")
    write_json(records, Path(out_dir) / f"firme_{an_fiscal}.json", meta)

    with (Path(out_dir) / f"diferente_surse_{an_fiscal}.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(CONFLICT_COLUMNS)
        writer.writerows(pipeline.conflicte)

    report_path = Path(out_dir) / f"raport_calitate_{an_fiscal}.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(pipeline.report.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    logger.info("Livrabile scrise in %s (raport: %s)", out_dir, report_path.name)
    return records, pipeline.report, pipeline.rejected
