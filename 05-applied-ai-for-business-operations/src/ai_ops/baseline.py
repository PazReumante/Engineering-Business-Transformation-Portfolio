"""Transparent rule baseline: follow up the fines with the highest amount first, reason shown."""
from __future__ import annotations

from typing import List, Sequence, Tuple

from .dataset import Record


def explain(row: Record) -> Tuple[float, List[str]]:
    """Return (score, reasons) so a person can see why a fine sits where it does."""
    amount = float(row["amount"])  # type: ignore[arg-type]
    return amount, ["amount %.2f EUR" % amount]


def score(rows: Sequence[Record]) -> List[float]:
    """Order of follow-up proposed to a PERSON. Never an automatic decision."""
    return [explain(r)[0] for r in rows]
