"""ETL: read heterogeneous synthetic CSV/XLSX sources and standardise them.

Every source (one per fictitious contract and entity) has its own schema:
different headers, delimiters, date encodings, units and decimal separators.
A ``SourceSpec`` describes one schema; ``standardise`` turns raw rows into
canonical records (money in integer cents, local naive timestamps in the fixed
UTC-03:00 of docs/kpi-dictionary.md §3.1) plus explicit rejects with a reason.
"""
import csv
import datetime as dt
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from .xlsx import read_xlsx

LOCAL_OFFSET = dt.timedelta(hours=-3)  # fixed UTC-03:00, no DST (dictionary §3.1)
EXCEL_EPOCH = dt.datetime(1899, 12, 30)

DATE_FORMATS = {
    "iso": "%Y-%m-%dT%H:%M:%S",
    "dmy_hm": "%d/%m/%Y %H:%M",
    "dmy_dash": "%d-%m-%Y %H:%M",
    "iso_date": "%Y-%m-%d",
    "dmy_date": "%d/%m/%Y",
}


@dataclass(frozen=True)
class SourceSpec:
    contract_id: str
    entity: str            # "ticket" | "invoice"
    fmt: str               # "csv" | "xlsx"
    filename: str
    columns: dict          # canonical field -> source header
    date_format: str       # key of DATE_FORMATS, or "epoch" / "excel_serial"
    delimiter: str = ","
    sheet: str = "Sheet1"
    decimal: str = "."     # decimal separator in numeric text
    pause_unit: str = "minutes"        # tickets: "minutes" | "hours"
    status_map: dict = field(default_factory=dict)   # source status -> canonical
    priority_map: dict = field(default_factory=dict)
    true_values: tuple = ("1", "true", "yes", "y", "s", "si")
    false_values: tuple = ("0", "false", "no", "n")


@dataclass(frozen=True)
class Ticket:
    contract_id: str
    ticket_id: str
    opened_at: dt.datetime
    closed_at: dt.datetime
    paused_min: int
    status: str      # "closed" | "cancelled" | "duplicate"
    priority: str    # "normal" | "consulta"

    @property
    def key(self):
        return (self.contract_id, self.ticket_id)

    @property
    def net_min(self):
        return int((self.closed_at - self.opened_at).total_seconds() // 60) - self.paused_min


@dataclass(frozen=True)
class Invoice:
    contract_id: str
    invoice_id: str
    period_close: dt.date
    issued_on: dt.date
    amount_cents: int
    corrected: bool

    @property
    def key(self):
        return (self.contract_id, self.invoice_id)


@dataclass(frozen=True)
class Reject:
    contract_id: str
    entity: str
    row_no: int
    reason: str
    amount_cents: object = None  # int when the amount was parseable, else None


class RowError(Exception):
    def __init__(self, reason, amount_cents=None):
        super().__init__(reason)
        self.reason = reason
        self.amount_cents = amount_cents


# ---------------------------------------------------------------- extraction
def extract(spec, directory):
    """Return ``[(row_no, {source_header: text})]``; row_no is 1-based data row."""
    path = f"{directory}/{spec.filename}"
    if spec.fmt == "csv":
        with open(path, newline="", encoding="utf-8") as fh:
            raw = [r for r in csv.reader(fh, delimiter=spec.delimiter)]
    elif spec.fmt == "xlsx":
        raw = read_xlsx(path, spec.sheet)
    else:
        raise ValueError(f"unknown format: {spec.fmt}")
    raw = [r for r in raw if any(str(c).strip() for c in r)]
    if not raw:
        return []
    header = [h.strip() for h in raw[0]]
    missing = [h for h in spec.columns.values() if h not in header]
    if missing:
        raise ValueError(f"{spec.filename}: missing columns {missing}")
    out = []
    for n, row in enumerate(raw[1:], 1):
        padded = list(row) + [""] * (len(header) - len(row))
        out.append((n, {h: str(v).strip() for h, v in zip(header, padded)}))
    return out


# ------------------------------------------------------------------- parsing
def parse_datetime(text, spec):
    if text == "":
        raise RowError("MISSING_DATE")
    try:
        if spec.date_format == "epoch":
            utc = dt.datetime(1970, 1, 1) + dt.timedelta(seconds=int(text))
            return utc + LOCAL_OFFSET
        if spec.date_format == "excel_serial":
            seconds = int((Decimal(text) * 86400).to_integral_value())
            return EXCEL_EPOCH + dt.timedelta(seconds=seconds)
        return dt.datetime.strptime(text, DATE_FORMATS[spec.date_format])
    except (ValueError, InvalidOperation, OverflowError) as err:
        raise RowError("BAD_DATE") from err


def parse_date(text, spec):
    return parse_datetime(text, spec).date()


def parse_decimal(text, spec):
    t = text.replace(" ", "")
    if spec.decimal == ",":
        t = t.replace(".", "").replace(",", ".")
    else:
        t = t.replace(",", "")
    try:
        return Decimal(t)
    except InvalidOperation as err:
        raise RowError("BAD_NUMBER") from err


def to_cents(text, spec):
    """Exact conversion to integer cents; > 2 decimals is rejected, never rounded."""
    d = parse_decimal(text, spec)
    cents = d * 100
    if cents != cents.to_integral_value():
        raise RowError("AMOUNT_PRECISION")
    return int(cents)


def _get(row, spec, name):
    return row[spec.columns[name]]


def _ticket(row, spec):
    tid = _get(row, spec, "ticket_id")
    if not tid:
        raise RowError("MISSING_KEY")
    opened = parse_datetime(_get(row, spec, "opened_at"), spec)
    closed = parse_datetime(_get(row, spec, "closed_at"), spec)
    raw_pause = _get(row, spec, "paused") or "0"
    pause = parse_decimal(raw_pause, spec)
    if pause < 0:
        raise RowError("NEGATIVE_PAUSE")
    pause_min = pause * (60 if spec.pause_unit == "hours" else 1)
    if pause_min != pause_min.to_integral_value():
        raise RowError("PAUSE_NOT_WHOLE_MINUTES")
    status = spec.status_map.get(_get(row, spec, "status").lower())
    if status is None:
        raise RowError("UNKNOWN_STATUS")
    prio = "normal"
    if "priority" in spec.columns:
        prio = spec.priority_map.get(_get(row, spec, "priority").lower(), "normal")
    t = Ticket(spec.contract_id, tid, opened, closed, int(pause_min), status, prio)
    if closed < opened:
        raise RowError("CLOSED_BEFORE_OPENED")
    if status != "cancelled" and t.net_min <= 0:
        raise RowError("NET_TIME_NOT_POSITIVE")  # dictionary KPI-03 / §7.1
    return t


def _invoice(row, spec):
    iid = _get(row, spec, "invoice_id")
    if not iid:
        raise RowError("MISSING_KEY")
    amount_text = _get(row, spec, "amount")
    if amount_text == "":
        raise RowError("MISSING_AMOUNT")
    try:
        cents = to_cents(amount_text, spec)
    except RowError as err:
        raise RowError(err.reason, None) from err
    try:
        close = parse_date(_get(row, spec, "period_close"), spec)
        issued = parse_date(_get(row, spec, "issued_on"), spec)
        flag = _get(row, spec, "corrected").lower()
        if flag in spec.true_values:
            corrected = True
        elif flag in spec.false_values:
            corrected = False
        else:
            raise RowError("BAD_FLAG")
        if cents < 0:
            raise RowError("NEGATIVE_AMOUNT")
        if issued < close:
            raise RowError("ISSUED_BEFORE_PERIOD_CLOSE")
    except RowError as err:
        raise RowError(err.reason, cents) from err
    return Invoice(spec.contract_id, iid, close, issued, cents, corrected)


def standardise(spec, rows):
    """Return ``(records, rejects)``; every input row ends in exactly one list."""
    build = {"ticket": _ticket, "invoice": _invoice}[spec.entity]
    records, rejects = [], []
    for n, row in rows:
        try:
            records.append((n, build(row, spec)))
        except RowError as err:
            rejects.append(Reject(spec.contract_id, spec.entity, n, err.reason, err.amount_cents))
    return records, rejects
