"""CLI pentru ETL.

Exemple
-------
    python -m app.etl.cli sniff --file data/raw/2025/web_bl_bs_sl_an2025.txt
    python -m app.etl.cli run --bilant data/raw/2025/web_bl_bs_sl_an2025.txt \
        --identificare data/raw/2025/identificare.txt --year 2025 --limit 5000
    python -m app.etl.cli run ... --year 2025 --db
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.config import settings
from app.etl import loaders, pipeline, readers
from app.utils.logging import get_logger, setup_logging

logger = get_logger(__name__)


def _cmd_sniff(args: argparse.Namespace) -> int:
    profile = readers.sniff(args.file)
    print(f"fisier      : {profile.path}")
    print(f"encoding    : {profile.encoding}")
    print(f"separator   : {profile.delimiter!r}")
    print(f"header      : {profile.has_header} {list(profile.header)}")
    print(f"coloane     : {profile.n_columns}")
    print("primele randuri:")
    for row in profile.sample[:3]:
        print("  ", row[:6], "..." if len(row) > 6 else "")
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    try:
        records, report, rejected = pipeline.run(
            bilant_path=args.bilant,
            identificare_path=args.identificare,
            an_fiscal=args.year,
            out_dir=args.outdir,
            staging_dir=args.staging,
            limit=args.limit,
        )
    except readers.FisierNepotrivit as error:
        print(f"OPRIT: {error}", file=sys.stderr)
        return 1
    loaders.write_rejected(
        rejected, Path(args.outdir) / f"firme_respinse_{args.year}.csv"
    )

    print("\n=== RAPORT DE CALITATE ===")
    for key, value in report.citite.items():
        print(f"{key:32} {value}")
    if report.respingeri:
        print("respingeri:")
        for reason, count in sorted(report.respingeri.items()):
            print(f"  {reason:34} {count}")
    print(f"{'firme in output':32} {len(records)}")
    for key, value in report.reconciliere.items():
        print(f"{key:32} {value}")
    for warning in report.avertismente:
        print(f"AVERTISMENT: {warning}")

    if args.db:
        try:
            fisiere = [path.name for path in args.bilant]
            raport_db = loaders.load_to_db(records, an_fiscal=args.year, fisiere=fisiere)
            print("\n=== BAZA DE DATE ===")
            for key, value in raport_db.items():
                print(f"{key:36} {value}")
        except ModuleNotFoundError as error:
            logger.error("Nu pot incarca in DB (%s). Instaleaza dependintele: pip install -r requirements.txt", error)
            return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="app.etl.cli", description="ETL GalaBizz")
    parser.add_argument("--log-level", default=settings.log_level)
    subparsers = parser.add_subparsers(dest="command", required=True)

    sniff = subparsers.add_parser("sniff", help="inspecteaza un fisier sursa")
    sniff.add_argument("--file", required=True, type=Path)
    sniff.set_defaults(func=_cmd_sniff)

    run = subparsers.add_parser("run", help="ruleaza pipeline-ul cap-coada")
    run.add_argument(
        "--bilant", required=True, type=Path, nargs="+",
        help="unul sau mai multe fisiere de bilant, in ordinea increderii (primul castiga)",
    )
    run.add_argument(
        "--identificare", type=Path, default=None, nargs="+",
        help="unul sau mai multe fisiere cu denumire, judet, localitate, stare",
    )
    run.add_argument("--year", required=True, type=int, dest="year")
    run.add_argument("--outdir", type=Path, default=settings.data_output_dir)
    run.add_argument("--staging", type=Path, default=settings.data_staging_dir)
    run.add_argument("--limit", type=int, default=None, help="doar primele N randuri (smoke test)")
    run.add_argument("--db", action="store_true", help="incarca rezultatul in PostgreSQL")
    run.set_defaults(func=_cmd_run)

    args = parser.parse_args(argv)
    setup_logging(args.log_level)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
