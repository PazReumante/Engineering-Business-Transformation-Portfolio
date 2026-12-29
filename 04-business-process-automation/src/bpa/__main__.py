"""Run the BPA-02 pipeline on the committed extracts, or rebuild the extracts.

    PYTHONPATH=src python -m bpa run                      # from 04-business-process-automation
    PYTHONPATH=src python -m bpa extract --epa-dir DIR --osha-csv FILE

``run`` loads both sources into SQLite, reconciles them and writes
data/load_report.csv and data/kpi_values.csv.
"""
import argparse
import csv
from pathlib import Path
from typing import List, Optional

from . import extract, kpis, migration

DATA = migration.DATA


def write_outputs(conn, reports, out: Path) -> None:
    with open(out / "load_report.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["source", "read", "loaded", "duplicates", "merged", "rejected",
                    "reject_reasons", "reconciled"])
        for r in reports:
            reasons = ";".join(f"{k}={v}" for k, v in sorted(r.reject_reasons.items()))
            w.writerow([r.source, r.read, r.loaded, r.duplicates, r.merged, r.rejected,
                        reasons or "none", "yes" if r.reconciled else "no"])
    with open(out / "kpi_values.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["kpi", "name", "unit", "source", "scope_type", "scope", "period",
                    "numerator", "denominator", "value"])
        for k in kpis.compute(conn):
            name, unit = kpis.NAMES[k.kpi]
            w.writerow([k.kpi, name, unit, k.source, k.scope_type, k.scope, k.period,
                        k.numerator, k.denominator, k.present()])


def main(argv: Optional[List[str]] = None, data: Path = DATA) -> int:
    parser = argparse.ArgumentParser(prog="bpa")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("run", help="load the extracts and write the KPI files")
    ex = sub.add_parser("extract", help="rebuild the extracts from the original downloads")
    ex.add_argument("--epa-dir", type=Path, required=True)
    ex.add_argument("--osha-csv", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "extract":
        print("epa:", extract.extract_epa(args.epa_dir, data / migration.SOURCE_FILES["epa_dmr"]))
        print("osha:", extract.extract_osha(args.osha_csv,
                                            data / migration.SOURCE_FILES["osha_300a"]))
        return 0
    conn = migration.connect()
    reports = migration.migrate(conn, data)
    write_outputs(conn, reports, data)
    for r in reports:
        print(r.source, "read", r.read, "loaded", r.loaded, "reconciled", r.reconciled)
    print("limit check:", kpis.limit_check(conn))
    return 0 if all(r.reconciled for r in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
