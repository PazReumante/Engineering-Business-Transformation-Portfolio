"""SCADA-01 -- test oracles for the temporal filter (see docs/temporal-contract.md).

This file holds a *reference oracle*: a deliberately small, stdlib-only
implementation of the temporal contract, plus hand-built fixtures whose
expected results are written out literally (not computed by the oracle).

Rules of use
------------
* The oracle is the executable form of ``docs/temporal-contract.md``. If the
  two disagree, the document wins and the oracle is the defect.
* The production filter (SCADA-02) must reproduce ``oracle_filter`` output for
  every fixture here. It must NOT import this module's helpers at runtime.
* All data is synthetic and written by hand in this file.
"""
from __future__ import annotations

import csv
import io
import math
import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

import pytest

# --------------------------------------------------------------------------
# Contract constants (section 2 and 3 of temporal-contract.md)
# --------------------------------------------------------------------------
DAY_S = 24 * 3600
SHIFT_S = 12 * 3600
STEPS_S = {"10min": 600, "60min": 3600}
SENTINEL = -9999.0
HEADER_SCAN_LINES = 50

# Single-column timestamp sources and date+time pairs (case-insensitive).
SINGLE_TS_NAMES = ("timestamp", "datetime", "date_time", "fecha_hora")
PAIR_TS_NAMES = (("date", "time"), ("fecha", "hora"))

DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y")
TIME_FORMATS = ("%H:%M:%S", "%H:%M:%S.%f")


class HeaderNotFoundError(ValueError):
    """No header with a timestamp source in the first HEADER_SCAN_LINES lines."""


class AmbiguousTimestampError(ValueError):
    """More than one timestamp source and none chosen explicitly."""


# --------------------------------------------------------------------------
# Oracle
# --------------------------------------------------------------------------
def expected_marks(start: datetime, duration_s: int, step_s: int) -> list[datetime]:
    """Marks of the half-open window [start, start + duration): start + k*step."""
    if step_s <= 0 or duration_s <= 0 or duration_s % step_s:
        raise ValueError("step must divide the window duration exactly")
    if (start.hour * 3600 + start.minute * 60 + start.second) % step_s or start.microsecond:
        raise ValueError("window start must be aligned to the step")
    return [start + timedelta(seconds=k * step_s) for k in range(duration_s // step_s)]


def parse_date(s: str) -> datetime | None:
    for f in DATE_FORMATS:
        try:
            return datetime.strptime(s.strip(), f)
        except ValueError:
            pass
    return None


def parse_time(s: str) -> timedelta | None:
    for f in TIME_FORMATS:
        try:
            t = datetime.strptime(s.strip(), f)
        except ValueError:
            continue
        return timedelta(hours=t.hour, minutes=t.minute, seconds=t.second,
                         microseconds=t.microsecond)
    return None  # includes the literal "24:00:00"


def parse_timestamp(s: str) -> datetime | None:
    s = s.strip()
    for sep in (" ", "T"):
        if s.count(sep) == 1:
            d, t = s.split(sep)
            dd, tt = parse_date(d), parse_time(t)
            if dd is not None and tt is not None:
                return dd + tt
    return None


def _sources(header: list[str]) -> list[str | tuple[str, str]]:
    low = [h.strip().lower() for h in header]
    found: list[str | tuple[str, str]] = [n for n in SINGLE_TS_NAMES if n in low]
    found += [p for p in PAIR_TS_NAMES if p[0] in low and p[1] in low]
    return found


@dataclass
class Table:
    header: list[str]
    rows: list[list[str]]
    source: str | tuple[str, str]
    header_line: int  # 0-based physical line of the header


def read_table(text: str, timestamp: str | tuple[str, str] | None = None) -> Table:
    """Locate the header (possibly shifted) and the timestamp source."""
    lines = list(csv.reader(io.StringIO(text)))
    for i, cells in enumerate(lines[:HEADER_SCAN_LINES]):
        src = _sources(cells)
        if not src:
            continue
        if timestamp is None:
            if len(src) > 1:
                raise AmbiguousTimestampError(f"candidate timestamp sources: {src}")
            chosen = src[0]
        else:
            chosen = timestamp.lower() if isinstance(timestamp, str) else \
                (timestamp[0].lower(), timestamp[1].lower())
            if chosen not in src:
                raise ValueError(f"requested source {timestamp!r} not in header {cells}")
        body = [r for r in lines[i + 1:] if any(c.strip() for c in r)]
        return Table([c.strip() for c in cells], body, chosen, i)
    raise HeaderNotFoundError(f"no timestamp header in first {HEADER_SCAN_LINES} lines")


def _row_ts(t: Table, row: list[str]) -> datetime | None:
    low = [h.lower() for h in t.header]
    try:
        if isinstance(t.source, str):
            return parse_timestamp(row[low.index(t.source)])
        d = parse_date(row[low.index(t.source[0])])
        tm = parse_time(row[low.index(t.source[1])])
    except IndexError:
        return None
    return d + tm if d is not None and tm is not None else None


def _value(s: str) -> float | None:
    """Numeric value, or None if empty / non-numeric / NaN."""
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v


def _invalid(v: float | None, lo_hi: tuple[float, float] | None) -> bool:
    if v is None or v == SENTINEL:
        return True
    return lo_hi is not None and not (lo_hi[0] <= v <= lo_hi[1])


@dataclass
class MarkResult:
    mark: datetime
    status: str  # ok | missing | conflict | invalid_value
    values: dict[str, str] = field(default_factory=dict)
    invalid_columns: list[str] = field(default_factory=list)


@dataclass
class FilterResult:
    marks: list[MarkResult]
    counts: dict[str, int]


def oracle_filter(table: Table, start: datetime, duration_s: int, step_s: int,
                  value_columns: list[str], ranges: dict[str, tuple[float, float]] | None = None,
                  ) -> FilterResult:
    """Exact-mode filter (contract section 4). Never picks the nearest row."""
    ranges = ranges or {}
    marks = expected_marks(start, duration_s, step_s)
    end = start + timedelta(seconds=duration_s)
    idx = {h: i for i, h in enumerate(table.header)}
    by_ts: dict[datetime, list[tuple[str, ...]]] = {}
    counts = dict.fromkeys(
        ["expected", "ok", "missing", "conflict", "invalid_value",
         "duplicates_collapsed", "invalid_timestamp", "out_of_window"], 0)
    counts["expected"] = len(marks)
    for row in table.rows:
        ts = _row_ts(table, row)
        if ts is None:
            counts["invalid_timestamp"] += 1
            continue
        if not (start <= ts < end):
            counts["out_of_window"] += 1
            continue
        vals = tuple(row[idx[c]].strip() if idx[c] < len(row) else "" for c in value_columns)
        by_ts.setdefault(ts, []).append(vals)

    out: list[MarkResult] = []
    for m in marks:
        cands = by_ts.get(m, [])
        if not cands:
            out.append(MarkResult(m, "missing"))
            counts["missing"] += 1
            continue
        parsed = {tuple(_value(v) if _value(v) is not None else v for v in c) for c in cands}
        if len(parsed) > 1:
            out.append(MarkResult(m, "conflict"))
            counts["conflict"] += 1
            continue
        counts["duplicates_collapsed"] += len(cands) - 1
        values = dict(zip(value_columns, cands[0]))
        bad = [c for c in value_columns if _invalid(_value(values[c]), ranges.get(c))]
        status = "invalid_value" if bad else "ok"
        out.append(MarkResult(m, status, values, bad))
        counts[status] += 1
    return FilterResult(out, counts)


# --------------------------------------------------------------------------
# Helpers to build synthetic fixtures
# --------------------------------------------------------------------------
D0 = datetime(2026, 3, 14)


def csv_text(header: list[str], rows: list[list[object]], preamble: list[str] = ()) -> str:
    buf = io.StringIO()
    for p in preamble:
        buf.write(p + "\n")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def series(start: datetime, n: int, step_s: int = 1, fmt: str = "%Y-%m-%d %H:%M:%S"):
    """n rows [timestamp, value] with value = seconds since D0 (traceable)."""
    out = []
    for k in range(n):
        t = start + timedelta(seconds=k * step_s)
        out.append([t.strftime(fmt), str(int((t - D0).total_seconds()))])
    return out


def statuses(res: FilterResult) -> dict[str, str]:
    return {r.mark.strftime("%Y-%m-%d %H:%M:%S"): r.status for r in res.marks}


def assert_invariant(res: FilterResult) -> None:
    c = res.counts
    assert c["expected"] == c["ok"] + c["missing"] + c["conflict"] + c["invalid_value"]
    assert c["expected"] == len(res.marks)


# --------------------------------------------------------------------------
# 1. Mark counts in the half-open interval
# --------------------------------------------------------------------------
@pytest.mark.parametrize("duration, step, n", [
    (DAY_S, 600, 144), (DAY_S, 3600, 24), (SHIFT_S, 600, 72), (SHIFT_S, 3600, 12)])
def test_mark_counts(duration, step, n):
    m = expected_marks(D0, duration, step)
    assert len(m) == n
    assert m[0] == D0                                         # 00:00:00 included
    assert m[-1] == D0 + timedelta(seconds=duration - step)   # 23:50 / 23:00 / 11:50 / 11:00
    assert D0 + timedelta(seconds=duration) not in m          # 24:00:00 / 12:00:00 excluded


def test_day_is_union_of_two_shifts():
    a = expected_marks(D0, SHIFT_S, 600)
    b = expected_marks(D0 + timedelta(hours=12), SHIFT_S, 600)
    assert a + b == expected_marks(D0, DAY_S, 600)
    assert not set(a) & set(b)


def test_shift_crossing_midnight_has_72_marks():
    m = expected_marks(D0 + timedelta(hours=20), SHIFT_S, 600)
    assert len(m) == 72
    assert m[0] == datetime(2026, 3, 14, 20) and m[-1] == datetime(2026, 3, 15, 7, 50)
    assert datetime(2026, 3, 15, 0, 0) in m


@pytest.mark.parametrize("start, duration, step", [
    (D0, DAY_S, 700),                          # step does not divide 24 h
    (D0 + timedelta(minutes=5), DAY_S, 600),   # start not aligned to step
    (D0, DAY_S, 0)])
def test_bad_window_rejected(start, duration, step):
    with pytest.raises(ValueError):
        expected_marks(start, duration, step)


# --------------------------------------------------------------------------
# 2. Exact mode: never the nearest sample; missing marks are counted
# --------------------------------------------------------------------------
def test_exact_match_never_nearest():
    rows = [["2026-03-14 00:00:00", "1"],
            ["2026-03-14 00:09:59", "2"],   # 1 s before mark
            ["2026-03-14 00:10:01", "3"],   # 1 s after mark
            ["2026-03-14 00:20:00", "4"]]
    t = read_table(csv_text(["timestamp", "v"], rows))
    res = oracle_filter(t, D0, 1800, 600, ["v"])
    assert statuses(res) == {"2026-03-14 00:00:00": "ok",
                             "2026-03-14 00:10:00": "missing",
                             "2026-03-14 00:20:00": "ok"}
    assert res.counts["missing"] == 1
    assert [r.values.get("v") for r in res.marks] == ["1", None, "4"]
    assert_invariant(res)


def test_fractional_seconds():
    rows = [["2026-03-14 00:00:00.000", "1"], ["2026-03-14 00:10:00.400", "2"]]
    res = oracle_filter(read_table(csv_text(["timestamp", "v"], rows)), D0, 1200, 600, ["v"])
    assert statuses(res) == {"2026-03-14 00:00:00": "ok", "2026-03-14 00:10:00": "missing"}


def test_full_1hz_day_all_marks_found():
    t = read_table(csv_text(["timestamp", "v"], series(D0, DAY_S)))
    for step, n in ((600, 144), (3600, 24)):
        res = oracle_filter(t, D0, DAY_S, step, ["v"])
        assert res.counts["ok"] == n and res.counts["missing"] == 0
        # value = seconds since D0, so mark k carries value k*step
        assert [int(r.values["v"]) for r in res.marks] == [k * step for k in range(n)]


def test_empty_series_all_missing():
    t = read_table(csv_text(["timestamp", "v"], []))
    res = oracle_filter(t, D0, DAY_S, 600, ["v"])
    assert res.counts["missing"] == 144 and res.counts["ok"] == 0


# --------------------------------------------------------------------------
# 3. Midnight
# --------------------------------------------------------------------------
def test_midnight_belongs_to_next_day():
    rows = series(datetime(2026, 3, 14, 23, 50), 1201)  # 23:50:00 .. 00:10:00
    t = read_table(csv_text(["timestamp", "v"], rows))
    d1 = oracle_filter(t, D0, DAY_S, 600, ["v"])
    d2 = oracle_filter(t, D0 + timedelta(days=1), DAY_S, 600, ["v"])
    assert d1.counts["ok"] == 1 and d1.counts["missing"] == 143      # only 23:50
    assert d1.counts["out_of_window"] == 601                         # 00:00:00..00:10:00
    assert statuses(d2)["2026-03-15 00:00:00"] == "ok"
    assert d2.counts["ok"] == 2                                      # 00:00 and 00:10
    assert_invariant(d1)
    assert_invariant(d2)


def test_literal_2400_is_invalid_timestamp():
    rows = [["2026-03-14 23:50:00", "1"], ["2026-03-14 24:00:00", "2"]]
    t = read_table(csv_text(["timestamp", "v"], rows))
    d2 = oracle_filter(t, D0 + timedelta(days=1), DAY_S, 600, ["v"])
    assert d2.counts["invalid_timestamp"] == 1
    assert statuses(d2)["2026-03-15 00:00:00"] == "missing"   # not reinterpreted


# --------------------------------------------------------------------------
# 4. Shifted header (export preamble)
# --------------------------------------------------------------------------
def test_shifted_header():
    pre = ["Export,synthetic RO plant", "Generated,2026-03-15", ""]
    text = csv_text(["Timestamp", "v"], series(D0, 3, 600), preamble=pre)
    t = read_table(text)
    assert t.header_line == 3 and t.source == "timestamp"
    res = oracle_filter(t, D0, 1800, 600, ["v"])
    assert res.counts["ok"] == 3 and res.counts["invalid_timestamp"] == 0


def test_header_not_found():
    pre = [f"meta,{i}" for i in range(HEADER_SCAN_LINES)]
    with pytest.raises(HeaderNotFoundError):
        read_table(csv_text(["timestamp", "v"], [], preamble=pre))


# --------------------------------------------------------------------------
# 5. Date and time in separate columns
# --------------------------------------------------------------------------
@pytest.mark.parametrize("dfmt", ["%Y-%m-%d", "%d/%m/%Y"])
def test_separate_date_time_equals_combined(dfmt):
    base = series(datetime(2026, 3, 14, 23, 0), 7200, 1)  # crosses midnight
    combined = read_table(csv_text(["timestamp", "v"], base))
    split_rows = []
    for ts, v in base:
        dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
        split_rows.append([dt.strftime(dfmt), dt.strftime("%H:%M:%S"), v])
    split = read_table(csv_text(["Date", "Time", "v"], split_rows))
    assert split.source == ("date", "time")
    for day in (D0, D0 + timedelta(days=1)):
        a = oracle_filter(combined, day, DAY_S, 600, ["v"])
        b = oracle_filter(split, day, DAY_S, 600, ["v"])
        assert statuses(a) == statuses(b)
        assert [r.values for r in a.marks] == [r.values for r in b.marks]
        assert a.counts == b.counts


def test_spanish_pair_and_ambiguous_dates_not_guessed():
    rows = [["14/03/2026", "00:00:00", "1"], ["03/14/2026", "00:10:00", "2"]]  # 2nd is M/D
    t = read_table(csv_text(["fecha", "hora", "v"], rows))
    res = oracle_filter(t, D0, 1200, 600, ["v"])
    assert statuses(res) == {"2026-03-14 00:00:00": "ok", "2026-03-14 00:10:00": "missing"}
    assert res.counts["invalid_timestamp"] == 1


# --------------------------------------------------------------------------
# 6. Two candidate timestamp columns
# --------------------------------------------------------------------------
def _two_candidates():
    rows = []
    for k in range(3):
        t = D0 + timedelta(minutes=10 * k)
        rows.append([t.strftime("%Y-%m-%d %H:%M:%S"),
                     (t + timedelta(seconds=5)).strftime("%Y-%m-%d %H:%M:%S"), str(k)])
    return csv_text(["timestamp", "datetime", "v"], rows)


def test_two_candidates_is_an_error_without_choice():
    with pytest.raises(AmbiguousTimestampError):
        read_table(_two_candidates())


def test_two_candidates_explicit_choice():
    a = oracle_filter(read_table(_two_candidates(), "timestamp"), D0, 1800, 600, ["v"])
    b = oracle_filter(read_table(_two_candidates(), "datetime"), D0, 1800, 600, ["v"])
    assert a.counts["ok"] == 3
    assert b.counts["ok"] == 0 and b.counts["missing"] == 3   # +5 s offset: no nearest


def test_single_and_pair_candidates_is_ambiguous():
    text = csv_text(["timestamp", "date", "time", "v"], [])
    with pytest.raises(AmbiguousTimestampError):
        read_table(text)
    assert read_table(text, ("date", "time")).source == ("date", "time")


def test_requested_source_absent():
    with pytest.raises(ValueError):
        read_table(csv_text(["timestamp", "v"], []), "datetime")


# --------------------------------------------------------------------------
# 7. Duplicates
# --------------------------------------------------------------------------
def test_identical_duplicates_collapse():
    rows = [["2026-03-14 00:00:00", "5.0"], ["2026-03-14 00:00:00", "5"],  # same number
            ["2026-03-14 00:10:00", "6"]]
    res = oracle_filter(read_table(csv_text(["timestamp", "v"], rows)), D0, 1200, 600, ["v"])
    assert statuses(res)["2026-03-14 00:00:00"] == "ok"
    assert res.counts["duplicates_collapsed"] == 1
    assert_invariant(res)


def test_conflicting_duplicates_are_conflict():
    rows = [["2026-03-14 00:00:00", "5"], ["2026-03-14 00:00:00", "7"]]
    res = oracle_filter(read_table(csv_text(["timestamp", "v"], rows)), D0, 600, 600, ["v"])
    assert res.marks[0].status == "conflict" and res.marks[0].values == {}
    assert res.counts["conflict"] == 1 and res.counts["ok"] == 0


def test_duplicates_outside_marks_are_ignored():
    rows = [["2026-03-14 00:00:01", "5"], ["2026-03-14 00:00:01", "7"]]
    res = oracle_filter(read_table(csv_text(["timestamp", "v"], rows)), D0, 600, 600, ["v"])
    assert res.counts["conflict"] == 0 and res.counts["missing"] == 1


# --------------------------------------------------------------------------
# 8. Invalid timestamps and invalid values
# --------------------------------------------------------------------------
def test_invalid_timestamps_counted_and_mark_missing():
    rows = [["2026-03-14 00:00:00", "1"], ["not a date", "2"], ["", "3"],
            ["2026-02-30 00:10:00", "4"], ["2026-03-14 00:10", "5"]]
    res = oracle_filter(read_table(csv_text(["timestamp", "v"], rows)), D0, 1200, 600, ["v"])
    assert res.counts["invalid_timestamp"] == 4
    assert statuses(res) == {"2026-03-14 00:00:00": "ok", "2026-03-14 00:10:00": "missing"}


def test_invalid_values_flagged_not_replaced():
    rows = [["2026-03-14 00:00:00", "", "1"],         # empty
            ["2026-03-14 00:10:00", "nan", "1"],      # NaN
            ["2026-03-14 00:20:00", "-9999", "1"],    # PLC sentinel
            ["2026-03-14 00:30:00", "1000", "1"],     # out of range
            ["2026-03-14 00:40:00", "abc", "1"],      # non-numeric
            ["2026-03-14 00:50:00", "120", "999"]]    # second column out of range
    t = read_table(csv_text(["timestamp", "feed_flow_m3h", "feed_ph"], rows))
    res = oracle_filter(t, D0, 3600, 600, ["feed_flow_m3h", "feed_ph"],
                        ranges={"feed_flow_m3h": (0, 200), "feed_ph": (5.5, 9)})
    assert [r.status for r in res.marks] == ["invalid_value"] * 6
    assert res.marks[3].values["feed_flow_m3h"] == "1000"           # reported as-is
    assert res.marks[5].invalid_columns == ["feed_ph"]
    assert res.counts["invalid_value"] == 6 and res.counts["ok"] == 0
    assert_invariant(res)


# --------------------------------------------------------------------------
# 9. Invariant on randomised synthetic series (seeded)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("seed", range(5))
def test_invariant_random(seed):
    rng = random.Random(seed)
    rows = series(D0 - timedelta(hours=1), DAY_S + 7200, 1)
    rows = [r for r in rows if rng.random() > 0.002]                 # drop rows
    for _ in range(20):                                              # duplicates
        rows.insert(rng.randrange(len(rows)), list(rows[rng.randrange(len(rows))]))
    for _ in range(10):                                              # bad timestamps
        rows[rng.randrange(len(rows))][0] = "garbage"
    t = read_table(csv_text(["timestamp", "v"], rows))
    for step in (600, 3600):
        res = oracle_filter(t, D0, DAY_S, step, ["v"])
        assert_invariant(res)
        present = {datetime.strptime(r[0], "%Y-%m-%d %H:%M:%S") for r in rows if r[0] != "garbage"}
        exp_missing = sum(m not in present for m in expected_marks(D0, DAY_S, step))
        assert res.counts["missing"] == exp_missing


# --------------------------------------------------------------------------
# 10. Cross-check on the SCADA-00 sample, when present (generated in FRO-19)
# --------------------------------------------------------------------------
SAMPLE = Path(__file__).resolve().parents[1] / "data" / "sample_24h.csv"


@pytest.mark.skipif(not SAMPLE.exists(), reason="data/sample_24h.csv not present (SCADA-00)")
def test_sample_24h_cross_check():
    text = SAMPLE.read_text()
    t = read_table(text)
    raw = list(csv.reader(io.StringIO(text)))[1:]
    present = {datetime.strptime(r[0], "%Y-%m-%d %H:%M:%S") for r in raw}
    start = datetime(2026, 3, 14, 12)                    # file window: 12:00 -> 12:00
    for duration, step, n in ((DAY_S, 600, 144), (SHIFT_S, 600, 72),
                              (DAY_S, 3600, 24), (SHIFT_S, 3600, 12)):
        res = oracle_filter(t, start, duration, step, ["feed_flow_m3h"])
        assert res.counts["expected"] == n
        assert_invariant(res)
        assert res.counts["missing"] == sum(r.mark not in present for r in res.marks)
    # Calendar day 2026-03-14 only has its afternoon in the file: 72 marks absent.
    d = oracle_filter(t, D0, DAY_S, 600, ["feed_flow_m3h"])
    assert sum(r.status == "missing" and r.mark.hour < 12 for r in d.marks) == 72
