"""Curatare si normalizare (regulile din contractul de date, sec. 10).

Conventii (agreate cu data-analysis):
    * encoding UTF-8, diacritice romanesti corecte
    * CUI: intreg, fara prefix "RO", fara spatii, validat cu cifra de control
    * CAEN: pastram codul din sursa + diviziunea; fara presupuneri Rev.2/Rev.3
    * localitate/judet: normalizate la nomenclatorul INS
    * sume in RON; lipsa de date = None, NICIODATA zero
"""

from __future__ import annotations

import re
import unicodedata
from decimal import Decimal, InvalidOperation

# --------------------------------------------------------------------------- #
# Numere
# --------------------------------------------------------------------------- #

_NULL_TOKENS = {"", "-", "--", "n/a", "na", "null", "none", "nan"}


def parse_decimal(value: object) -> Decimal | None:
    """Converte un string 'romanesc' in Decimal. Lipsa de date -> None.

    Accepta: ``1.234,56``, ``1234.56``, ``1 234,56``, ``(1234)``, ``-1234``.
    Nu inventeaza valori: orice token necunoscut devine ``None``.
    """
    if value is None or isinstance(value, Decimal):
        return value
    if isinstance(value, (int, float)):
        return Decimal(str(value))

    text = str(value).strip().replace("\xa0", "").replace(" ", "")
    if text.lower() in _NULL_TOKENS:
        return None

    negative = False
    if text.startswith("(") and text.endswith(")"):
        negative, text = True, text[1:-1]
    if text.startswith("-"):
        negative, text = True, text[1:]
    elif text.startswith("+"):
        text = text[1:]
    if not text:
        return None

    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):  # 1.234,56
            text = text.replace(".", "").replace(",", ".")
        else:  # 1,234.56
            text = text.replace(",", "")
    elif "," in text:  # 1234,56
        text = text.replace(".", "").replace(",", ".")
    else:  # doar puncte: separator de mii sau zecimala?
        parts = text.split(".")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) <= 3):
            text = "".join(parts)  # 1.234 -> 1234 ; 1.234.567 -> 1234567

    try:
        number = Decimal(text)
    except InvalidOperation:
        return None

    if not number.is_finite():
        return None
    return -number if negative else number


def parse_int(value: object) -> int | None:
    """Ca `parse_decimal`, dar rezultatul e intreg (rotunjire prin trunchiere)."""
    number = parse_decimal(value)
    if number is None:
        return None
    return int(number)


def scale(value: Decimal | None, factor: Decimal | int) -> Decimal | None:
    """Aplica un factor (ex. conversie mii RON -> RON)."""
    if value is None:
        return None
    return value * Decimal(str(factor))


# --------------------------------------------------------------------------- #
# Text
# --------------------------------------------------------------------------- #

_MULTISPACE = re.compile(r"\s+")


# S si T cu sedila (cum vin din sursa MF) -> cu virgula (ortografia corecta).
_SEDILA = str.maketrans("\u015e\u015f\u0162\u0163", "\u0218\u0219\u021a\u021b")


def clean_text(value: object) -> str | None:
    """Spatii multiple/leading/trailing eliminate, BOM curatat. Ghilimelele raman (fac parte din denumire)."""
    if value is None:
        return None
    text = str(value).replace("\ufeff", "").strip()
    text = text.replace("\xa0", " ").translate(_SEDILA)
    text = _MULTISPACE.sub(" ", text)
    return text or None


def strip_diacritics(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def _key(text: str) -> str:
    """Cheie de comparatie: fara diacritice, fara punctuatie, lowercase."""
    text = strip_diacritics(clean_text(text) or "").lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return _MULTISPACE.sub(" ", text).strip()


# --------------------------------------------------------------------------- #
# CUI
# --------------------------------------------------------------------------- #

_CUI_NOISE = re.compile(r"[^0-9A-Za-z]")


def parse_cui(value: object) -> int | None:
    """Extrage CUI-ul ca intreg. Accepta 'RO123456', ' ro 12 34 56 '."""
    text = _CUI_NOISE.sub("", str(value or "")).upper()
    if text.startswith("RO"):
        text = text[2:]
    if not text.isdigit():
        return None
    number = int(text)
    return number or None


# --------------------------------------------------------------------------- #
# CAEN
# --------------------------------------------------------------------------- #


def normalize_caen(value: object) -> str | None:
    """Cod CAEN pe 4 cifre, ca string. Alte lungimi se pastreaza daca-s numerice."""
    text = re.sub(r"[^0-9]", "", str(value or ""))
    if not text:
        return None
    if len(text) < 4:
        text = text.zfill(4)
    return text


def caen_division(code: str | None) -> str | None:
    """Diviziunea CAEN (primele 2 cifre) - nivelul sigur de comparatie."""
    if not code:
        return None
    text = re.sub(r"[^0-9]", "", code)
    if len(text) < 2:
        return None
    return text[:2]


# --------------------------------------------------------------------------- #
# Judet / localitate
# --------------------------------------------------------------------------- #

JUDETE: tuple[str, ...] = (
    "Alba", "Arad", "Argeș", "Bacău", "Bihor", "Bistrița-Năsăud", "Botoșani",
    "Brașov", "Brăila", "București", "Buzău", "Caraș-Severin", "Călărași",
    "Cluj", "Constanța", "Covasna", "Dâmbovița", "Dolj", "Galați", "Giurgiu",
    "Gorj", "Harghita", "Hunedoara", "Ialomița", "Iași", "Ilfov", "Maramureș",
    "Mehedinți", "Mureș", "Neamț", "Olt", "Prahova", "Satu Mare", "Sălaj",
    "Sibiu", "Suceava", "Teleorman", "Timiș", "Tulcea", "Vaslui", "Vâlcea",
    "Vrancea",
)

_JUDET_BY_KEY: dict[str, str] = {_key(j): j for j in JUDETE}

# Aliasuri intalnite in sursele oficiale
_JUDET_ALIASES: dict[str, str] = {
    "bucuresti": "București",
    "municipiul bucuresti": "București",
    "sector 1": "București",
    "sector 2": "București",
    "sector 3": "București",
    "sector 4": "București",
    "sector 5": "București",
    "sector 6": "București",
    "caras severin": "Caraș-Severin",
    "bistrita nasaud": "Bistrița-Năsăud",
    "satu mare": "Satu Mare",
}

_LOCALITATE_PREFIXES = (
    "municipiul", "municipiu", "orasul", "oras", "comuna", "sat",
)


def normalize_judet(value: object) -> str | None:
    """Judetul canonic (din nomenclatorul INS) sau None daca nu-l recunoastem."""
    text = clean_text(value)
    if not text:
        return None
    key = _key(text)
    if key in _JUDET_ALIASES:
        return _JUDET_ALIASES[key]
    return _JUDET_BY_KEY.get(key)


_LOCALITATE_ALIASES: dict[str, str] = {
    "galati": "Galați",
    "bucuresti": "București",
    "targu mures": "Târgu Mureș",
    "tirgu mures": "Târgu Mureș",
    "ramnicu valcea": "Râmnicu Vâlcea",
    "piatra neamt": "Piatra Neamț",
    "drobeta turnu severin": "Drobeta-Turnu Severin",
}


def normalize_localitate(value: object, judet: str | None = None) -> str | None:
    """Localitatea fara prefix administrativ, cu diacriticele corecte.

    Normalizarea stricta la SIRUTA este responsabilitatea stratului de
    nomenclatoare (Membrul 1 / data-analysis); aici facem curatenia de baza.
    """
    text = clean_text(value)
    if not text:
        return None

    # Prefixul se taie doar cand e cuvant separat in textul original: "Sat-Sugatag" ramane intreg.
    plain = strip_diacritics(text).lower()
    for prefix in _LOCALITATE_PREFIXES:
        if plain.startswith(prefix + " "):
            text = text[len(prefix) :].strip()
            break
    lowered = _key(text)

    if lowered in _LOCALITATE_ALIASES:
        return _LOCALITATE_ALIASES[lowered]
    if judet and lowered == _key(judet):
        return judet
    return text[:1].upper() + text[1:]


# --------------------------------------------------------------------------- #
# Stare firma
# --------------------------------------------------------------------------- #

_STARE_MAP: dict[str, str] = {
    # Valorile din identificarea MF. Active: aceeasi regula ca la Data Analysis.
    "inregistrat": "activa",
    "transfer sosire": "activa",
    "reluare activitate": "activa",
    "suspendare activitate": "suspendata",
    "radiere": "radiata",
    # Variante folosite in alte surse.
    "inmatriculat": "activa",
    "inmatriculata": "activa",
    "activa": "activa",
    "activ": "activa",
    "functionare": "activa",
    "radiat": "radiata",
    "radiata": "radiata",
    "radiati": "radiata",
    "suspendat": "suspendata",
    "suspendata": "suspendata",
    "insolventa": "insolventa",
    "insolvent": "insolventa",
    "reorganizare": "insolventa",
    "faliment": "faliment",
    "lichidare": "lichidare",
}


def normalize_stare(value: object) -> str:
    """Starea firmei intr-un vocabular inchis; altceva -> 'necunoscut'."""
    text = clean_text(value)
    if not text:
        return "necunoscut"
    return _STARE_MAP.get(_key(text), "necunoscut")
