"""Citirea fisierelor oficiale (MF / ANAF).

Fisierele vin in formate pe care `surse.md` le noteaza ca "de confirmat":
separator, encoding, prezenta header-ului. In loc sa presupunem, le detectam
si le raportam - asa E1 (validare surse) devine reproductibil.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from app.utils.logging import get_logger

logger = get_logger(__name__)

CANDIDATE_ENCODINGS = ("utf-8", "cp1250", "latin-1")
BOM = b"\xef\xbb\xbf"
CANDIDATE_DELIMITERS = ("^", "\t", ";", "|", ",")

# Coloanele-cheie din bilanturi (vezi surse.md, setul MF)
BILANT_COLUMNS: dict[str, str] = {
    "cui": "CUI",
    "caen": "CAEN",
    "cifra_afaceri": "I13",  # cifra de afaceri neta
    "profit": "I18",  # profit net
    "pierdere": "I19",  # pierdere neta
    "salariati": "I20",  # numar mediu de salariati
}

# Fallback pozitional: CUI, CAEN, I1..I20
_BILANT_FALLBACK = {
    "cui": 0,
    "caen": 1,
    "cifra_afaceri": 14,  # 2 + 12 (I13)
    "profit": 19,  # 2 + 17 (I18)
    "pierdere": 20,  # 2 + 18 (I19)
    "salariati": 21,  # 2 + 19 (I20)
}

_IDENT_ALIASES: dict[str, tuple[str, ...]] = {
    "cui": ("cui", "cod fiscal", "codfiscal", "cod identificare fiscala"),
    "denumire": ("denumire", "nume", "denumire platitor"),
    "judet": ("judet",),
    "localitate": ("localitate", "localitate platitor", "oras"),
    "stare": ("stare", "stare platitor", "stare firma"),
}

_IDENT_FALLBACK = {"cui": 0, "denumire": 1, "judet": 2, "localitate": 3, "stare": 4}

class FisierNepotrivit(ValueError):
    """Fisierul nu are forma asteptata; importul se opreste in loc sa produca date gresite."""


_HEADER_HINTS = ("cui", "cod fiscal", "denumire", "caen", "judet", "localitate", "stare")


@dataclass(frozen=True)
class FileProfile:
    """Ce am detectat despre un fisier sursa (se raporteaza in QA)."""

    path: Path
    encoding: str
    delimiter: str
    has_header: bool
    header: tuple[str, ...]
    sample: tuple[tuple[str, ...], ...]
    n_columns: int


@dataclass
class RawBilant:
    """Rand brut de bilant, inca neinterpretat (string-uri)."""

    linie: int
    cui: str
    caen: str
    cifra_afaceri: str
    profit: str
    pierdere: str
    salariati: str


@dataclass
class RawIdentificare:
    linie: int
    cui: str
    denumire: str
    judet: str
    localitate: str
    stare: str


def _normalize_header_key(value: str) -> str:
    text = value.strip().strip('"').lower()
    text = re.sub(r"[_\-]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _read_head(path: Path, max_bytes: int = 16_384) -> tuple[str, str]:
    """Decodeaza inceputul fisierului si alege encoding-ul cel mai plauzibil."""
    raw = path.read_bytes()[:max_bytes]
    encoding = "utf-8-sig" if raw.startswith(BOM) else None
    if encoding:
        return raw.decode(encoding, errors="replace"), encoding
    for encoding in CANDIDATE_ENCODINGS:
        try:
            return raw.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace"), "latin-1"


def _detect_delimiter(lines: list[str]) -> str:
    """Delimiteratorul care apare de cel mai multe ori, constant pe linii."""
    best, best_score = "\t", 0.0
    for candidate in CANDIDATE_DELIMITERS:
        counts = [line.count(candidate) for line in lines if line.strip()]
        if not counts:
            continue
        non_zero = [count for count in counts if count]
        if not non_zero:
            continue
        consistency = len(non_zero) / len(counts)
        score = consistency * (sum(non_zero) / len(non_zero))
        if score > best_score:
            best, best_score = candidate, score
    return best


def _is_header(cells: tuple[str, ...]) -> bool:
    keys = [_normalize_header_key(cell) for cell in cells]
    hits = sum(1 for key in keys if key in _HEADER_HINTS or re.fullmatch(r"i\d{1,2}", key))
    return hits >= 2


def _quoting(delimiter: str) -> int:
    """Fisierele MF cu `^` nu folosesc ghilimele ca delimitator de camp: sunt text din denumire.

    Altfel o ghilimea neinchisa inghite liniile urmatoare pana la urmatoarea ghilimea.
    """
    return csv.QUOTE_NONE if delimiter == "^" else csv.QUOTE_MINIMAL


def sniff(path: str | Path) -> FileProfile:
    """Detecteaza encoding, separator, header si numarul de coloane."""
    path = Path(path)
    head, encoding = _read_head(path)
    lines = [line for line in head.splitlines() if line.strip()]
    delimiter = _detect_delimiter(lines[:20])

    rows: list[tuple[str, ...]] = []
    for line in lines[:5]:
        try:
            rows.append(tuple(next(csv.reader(
                [line], delimiter=delimiter, quoting=_quoting(delimiter)
            ))))
        except (csv.Error, StopIteration):  # linie trunchiata in eșantion
            continue

    has_header = bool(rows) and _is_header(rows[0])
    data_rows = rows[1:] if has_header else rows
    n_columns = max((len(row) for row in data_rows), default=0)

    profile = FileProfile(
        path=path,
        encoding=encoding,
        delimiter=delimiter,
        has_header=has_header,
        header=rows[0] if has_header else (),
        sample=tuple(data_rows),
        n_columns=n_columns,
    )
    logger.debug("sniff %s: enc=%s sep=%r header=%s cols=%d",
                 path.name, encoding, delimiter, has_header, n_columns)
    return profile


def iter_rows(profile: FileProfile) -> Iterator[tuple[int, list[str]]]:
    """Itereaza randurile utile (fara header), cu numarul liniei din fisier."""
    with profile.path.open("r", encoding=profile.encoding, errors="replace", newline="") as handle:
        reader = csv.reader(
            handle, delimiter=profile.delimiter, quoting=_quoting(profile.delimiter)
        )
        for line_no, cells in enumerate(reader, start=1):
            if not any(cell.strip() for cell in cells):
                continue  # linii goale
            if line_no == 1 and profile.has_header:
                continue
            yield line_no, cells


def _resolve_columns(
    profile: FileProfile,
    aliases: dict[str, tuple[str, ...]],
    fallback: dict[str, int],
    eticheta: str,
) -> dict[str, int]:
    """Mapare camp_logic -> index, din header sau pozitional (cu warning)."""
    if profile.has_header:
        keys = [_normalize_header_key(cell) for cell in profile.header]
        mapping: dict[str, int] = {}
        for field_name, names in aliases.items():
            for index, key in enumerate(keys):
                if key in names:
                    mapping[field_name] = index
                    break
        missing = [name for name in aliases if name not in mapping]
        if missing:
            cautate = ", ".join(f"{name} ({aliases[name][0]})" for name in missing)
            raise FisierNepotrivit(f"{eticheta}: nu gasesc coloanele: {cautate}")
        return mapping

    if profile.n_columns != len(fallback_columns := range(max(fallback.values()) + 1)):
        raise FisierNepotrivit(
            f"{eticheta}: fisier fara antet, cu {profile.n_columns} coloane in loc de {len(fallback_columns)}"
        )
    logger.warning("%s: fara header, folosesc maparea pozitionala (de confirmat in E1)",
                   eticheta)
    return dict(fallback)


def _column_indices_i(profile: FileProfile) -> dict[str, int] | None:
    """Daca header-ul contine numele I1..I20, le folosim pe acelea."""
    if not profile.has_header:
        return None
    keys = [_normalize_header_key(cell) for cell in profile.header]
    found: dict[str, int] = {}
    for index, key in enumerate(keys):
        match = re.fullmatch(r"i(\d{1,2})", key)
        if match:
            found[f"I{match.group(1)}"] = index
    return found or None


def _cell(cells: list[str], index: int) -> str:
    return cells[index] if index < len(cells) else ""


def iter_bilant(path: str | Path, limit: int | None = None) -> tuple[FileProfile, Iterator[RawBilant]]:
    """Randurile brute din fisierul de bilanturi MF."""
    profile = sniff(path)
    mapping = _resolve_columns(
        profile,
        {name: (name_req.lower(),) for name, name_req in BILANT_COLUMNS.items()}
        | {"caen": ("caen", "cod caen")},
        _BILANT_FALLBACK,
        f"bilant[{Path(path).name}]",
    )
    i_indices = _column_indices_i(profile)
    if i_indices:
        for field_name, code in BILANT_COLUMNS.items():
            if code in i_indices:
                mapping[field_name] = i_indices[code]

    def generator() -> Iterator[RawBilant]:
        total = 0
        for line_no, cells in iter_rows(profile):
            total += 1
            if limit and total > limit:
                return
            yield RawBilant(
                linie=line_no,
                cui=_cell(cells, mapping["cui"]),
                caen=_cell(cells, mapping["caen"]),
                cifra_afaceri=_cell(cells, mapping["cifra_afaceri"]),
                profit=_cell(cells, mapping["profit"]),
                pierdere=_cell(cells, mapping["pierdere"]),
                salariati=_cell(cells, mapping["salariati"]),
            )

    return profile, generator()


def iter_identificare(path: str | Path, limit: int | None = None) -> tuple[FileProfile, Iterator[RawIdentificare]]:
    """Randurile brute din fisierul de identificare platitori (ANAF/MF)."""
    profile = sniff(path)
    mapping = _resolve_columns(
        profile, _IDENT_ALIASES, _IDENT_FALLBACK, f"identificare[{Path(path).name}]"
    )

    def generator() -> Iterator[RawIdentificare]:
        total = 0
        for line_no, cells in iter_rows(profile):
            total += 1
            if limit and total > limit:
                return
            yield RawIdentificare(
                linie=line_no,
                cui=_cell(cells, mapping["cui"]),
                denumire=_cell(cells, mapping["denumire"]),
                judet=_cell(cells, mapping["judet"]),
                localitate=_cell(cells, mapping["localitate"]),
                stare=_cell(cells, mapping["stare"]),
            )

    return profile, generator()
