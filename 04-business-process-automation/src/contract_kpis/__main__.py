"""Build both versions of the case from the committed OSHA extract.

    PYTHONPATH=src python -m contract_kpis            # from 04-business-process-automation
    PYTHONPATH=src python -m contract_kpis --select "ITA Data CY 2019.csv"

``--select`` first rebuilds the extract and the sector totals from OSHA's national CSV.
"""
import argparse
from pathlib import Path
from typing import List, Optional

from . import dashboard, pipeline, sources, workbook_2019

CASE = Path(__file__).resolve().parents[2] / "contract-kpi-scorecard"


def main(argv: Optional[List[str]] = None, case: Path = CASE) -> int:
    parser = argparse.ArgumentParser(prog="contract_kpis")
    parser.add_argument("--select", type=Path, help="OSHA national CSV, calendar year 2019")
    args = parser.parse_args(argv)
    extract = case / "data" / "osha_300a_2019_selected.csv"
    sector_csv = case / "data" / "osha_300a_2019_sector.csv"
    if args.select:
        print(f"extract: {sources.select_file(args.select, extract)} plants")
        print(f"sector: {sources.sector_file(args.select, sector_csv).establishments} establishments")
    plants = sources.read_selected(extract)
    rows = pipeline.build(plants)
    totals = pipeline.portfolio(rows)
    old, today = case / "version-2019-excel-dashboard", case / "version-today-pipeline"
    workbook_2019.build(plants, old / "kpi-scorecard-2019.xlsm", sources.read_sector(sector_csv))
    dashboard.workbook_png(rows, totals, old / "dashboard-2019.png")
    pipeline.write_csv(list(rows) + list(totals), today / "kpi_long.csv")
    (today / "dashboard.html").write_text(dashboard.html(rows, totals), encoding="utf-8")
    dashboard.png(rows, totals, today / "dashboard-today.png")
    print(f"rows: {len(rows)} contract rows, {len(totals)} portfolio rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
