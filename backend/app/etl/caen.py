"""Mapare CAEN -> diviziune -> domeniu de afisare.

Atentie (vezi `data-analysis/documentatie/surse.md`): bilanturile 2025 amesteca
CAEN Rev.2 cu Rev.3, deci comparatiile sigure se fac pe **diviziune** (primele
2 cifre), nu pe clasa (4 cifre). De aceea expunem ambele niveluri si un
`domeniu` derivat din diviziune.
"""

from __future__ import annotations

from dataclasses import dataclass

# Sectiuni CAEN (Rev.2 si Rev.3 impart aceleasi mari sectiuni A..U).
SECTION_NAMES: dict[str, str] = {
    "A": "Agricultura, silvicultura si pescuit",
    "B": "Industria extractiva",
    "C": "Industria prelucratoare",
    "D": "Productia si furnizarea de energie",
    "E": "Alimentarea cu apa si gestionarea deseurilor",
    "F": "Constructii",
    "G": "Comert cu ridicata si cu amanuntul",
    "H": "Transport si depozitare",
    "I": "Hoteluri si restaurante",
    "J": "Informatii si comunicatii",
    "K": "Intermedieri financiare si asigurari",
    "L": "Tranzactii imobiliare",
    "M": "Activitati profesionale, stiintifice si tehnice",
    "N": "Activitati de servicii administrative",
    "O": "Administratie publica",
    "P": "Invatamant",
    "Q": "Sanatate si asistenta sociala",
    "R": "Activitati de spectacole, culturale si recreative",
    "S": "Alte activitati de servicii",
    "T": "Activitati ale gospodariilor private",
    "U": "Activitati ale organizatiilor extrateritoriale",
}

# (diviziune_start, diviziune_stop, sectiune) - interval inchis
_SECTION_RANGES: tuple[tuple[int, int, str], ...] = (
    (1, 3, "A"),
    (5, 9, "B"),
    (10, 33, "C"),
    (35, 35, "D"),
    (36, 39, "E"),
    (41, 43, "F"),
    (45, 47, "G"),
    (49, 53, "H"),
    (55, 56, "I"),
    (58, 63, "J"),
    (64, 66, "K"),
    (68, 68, "L"),
    (69, 75, "M"),
    (77, 82, "N"),
    (84, 84, "O"),
    (85, 85, "P"),
    (86, 88, "Q"),
    (90, 93, "R"),
    (94, 96, "S"),
    (97, 98, "T"),
    (99, 99, "U"),
)


@dataclass(frozen=True)
class CaenInfo:
    cod: str | None  # clasa CAEN, 4 cifre (ex. "2410")
    diviziune: str | None  # primele 2 cifre (ex. "24")
    sectiune: str | None  # litera A..U (ex. "C")
    domeniu: str | None  # denumirea sectiunii, pentru UI

    @property
    def is_known(self) -> bool:
        return self.sectiune is not None


def section_for_division(division: str | int) -> str | None:
    """Returneaza litera sectiunii CAEN pentru o diviziune (2 cifre)."""
    try:
        value = int(str(division)[:2])
    except (TypeError, ValueError):
        return None
    for start, stop, section in _SECTION_RANGES:
        if start <= value <= stop:
            return section
    return None


def resolve(code: str | None, division: str | None = None) -> CaenInfo:
    """Construieste `CaenInfo` pornind de la codul (sau diviziunea) CAEN."""
    sectiune = section_for_division(division) if division else None
    if sectiune is None and code:
        sectiune = section_for_division(code[:2])
    return CaenInfo(
        cod=code,
        diviziune=division,
        sectiune=sectiune,
        domeniu=SECTION_NAMES.get(sectiune) if sectiune else None,
    )
