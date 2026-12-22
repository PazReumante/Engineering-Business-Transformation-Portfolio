"""Convert Spanish public procurement feeds (PLACSP, CODICE .atom) into a flat CSV.

Usage:
    python -I convert_placsp.py placsp-contracts.csv file1.atom [file2.atom ...]

Each <entry> of the feed is one contract file; a contract split into lots gives
one row per awarded lot. The same contract can appear in several feed pages;
the version with the latest <updated> is kept. Only fields
the case needs are written: no names, addresses, e-mails or phone numbers of
any party. A field missing from the entry is listed in the column `missing`;
nothing is filled in.
"""
from __future__ import annotations

import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FIELDS = [
    "entry_id", "contract_folder_id", "lot", "status", "contract_type", "cpv",
    "budget_excl_vat", "award_excl_vat", "published", "deadline", "awarded", "formalized", "updated",
    "province", "source_file", "missing",
]


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _first(node: ET.Element, *path: str) -> ET.Element | None:
    """First descendant that follows the path of local names."""
    current = node
    for name in path:
        found = next((n for n in current.iter() if n is not current and _local(n.tag) == name), None)
        if found is None:
            return None
        current = found
    return current


def _repair(value: str) -> str:
    """Undo UTF-8 text that was read once as Latin-1 (seen in some feed pages)."""
    if "\u00c3" not in value and "\u00c2" not in value:
        return value
    try:
        return value.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return value


def _text(node: ET.Element, *path: str) -> str:
    found = _first(node, *path)
    return _repair(found.text.strip()) if found is not None and found.text else ""


def _published(entry: ET.Element) -> str:
    """Earliest publication date among all the notices of the contract."""
    dates = [
        n.text.strip()
        for notice in entry.iter() if _local(notice.tag) == "ValidNoticeInfo"
        for n in notice.iter() if _local(n.tag) == "IssueDate" and n.text
    ]
    return min(dates) if dates else ""


def _children(node: ET.Element, name: str) -> list[ET.Element]:
    return [n for n in node.iter() if n is not node and _local(n.tag) == name]


def rows(entry: ET.Element, source: str) -> list[dict[str, str]]:
    """One row per awarded lot; one row for the whole contract when it has no lots."""
    base = {
        "entry_id": _text(entry, "id").rsplit("/", 1)[-1],
        "contract_folder_id": _text(entry, "ContractFolderID"),
        "status": _text(entry, "ContractFolderStatusCode"),
        "contract_type": _text(entry, "ProcurementProject", "TypeCode"),
        "cpv": _text(entry, "RequiredCommodityClassification", "ItemClassificationCode"),
        "published": _published(entry),
        "deadline": _text(entry, "TenderSubmissionDeadlinePeriod", "EndDate"),
        "updated": _text(entry, "updated")[:10],
        "province": _text(entry, "RealizedLocation", "CountrySubentity"),
        "source_file": source,
    }
    budgets = {"": _text(entry, "BudgetAmount", "TaxExclusiveAmount")}
    for lot in _children(entry, "ProcurementProjectLot"):
        lot_id = next((n.text.strip() for n in lot if _local(n.tag) == "ID" and n.text), "")
        budgets[lot_id] = _text(lot, "BudgetAmount", "TaxExclusiveAmount")
    results = _children(entry, "TenderResult")
    units = []
    for result in results or [None]:
        lot_id = _text(result, "ProcurementProjectLotID") if result is not None else ""
        out = dict(base)
        out["lot"] = lot_id
        out["budget_excl_vat"] = budgets.get(lot_id) or budgets[""]
        out["award_excl_vat"] = _text(result, "LegalMonetaryTotal", "TaxExclusiveAmount") if result is not None else ""
        out["awarded"] = _text(result, "AwardDate") if result is not None else ""
        out["formalized"] = _text(result, "Contract", "IssueDate") if result is not None else ""
        out["missing"] = ";".join(k for k in FIELDS[:-1] if k != "lot" and not out.get(k))
        units.append(out)
    return units


def read(files: list[str]) -> list[dict[str, str]]:
    """Read every page; keep the latest version of each contract (by <updated>)."""
    latest: dict[str, tuple[str, list[dict[str, str]]]] = {}
    for name in files:
        source = Path(name).name
        source = source[source.index("licitaciones"):] if "licitaciones" in source else source
        for entry in ET.parse(name).getroot():
            if _local(entry.tag) != "entry":
                continue
            units = rows(entry, source)
            stamp = _text(entry, "updated")
            key = units[0]["entry_id"]
            if key not in latest or stamp > latest[key][0]:
                latest[key] = (stamp, units)
    ordered = sorted(latest.values(), key=lambda v: int(v[1][0]["entry_id"]) if v[1][0]["entry_id"].isdigit() else 0)
    return [u for _, units in ordered for u in units]


def main(output: str, files: list[str]) -> None:
    rows = read(files)
    with open(output, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
