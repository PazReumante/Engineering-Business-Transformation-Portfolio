"""Build the two committed extracts from the publishers' original files.

    PYTHONPATH=src python -m bpa extract --epa-dir DIR --osha-csv FILE

* EPA: the seven Nevada DMR files (fiscal years 2013-2019) are checked against their
  SHA-256; the rows of every permit that reports 5-day BOD (a sanitary treatment
  plant) are kept, with the 19 columns the ETL reads, values unchanged.
* OSHA: the rows with a NAICS code starting 2213 are kept, with 12 columns. The
  establishment's name, company, tax number (EIN) and address never leave this step.
  Establishments of the author's former employers are excluded (portfolio rule:
  no employer data is published).
"""
import csv
import gzip
import hashlib
import io
from pathlib import Path
from typing import Dict, List

from . import sources as S

FISCAL_YEARS = range(2013, 2020)
EPA_SHA256 = {
    2013: "b8726aee6b951da46f992dac251c95f7937cc7513a1084a223cf528b166fd7f3",
    2014: "061a02c85a3a7c11f60a824910b6a70c2f8ce1881a1cdc3546f878027981e420",
    2015: "488c313bb25f0c236d4af14da764d46676d48711ea41823de5da909ee7eaed93",
    2016: "1158d58020965afd5520d9b69ca74597b961bc050720c5a8fac55fbad06d98f3",
    2017: "70c42f8891d9227e084c0a2742547a2ad0a8f334cc6f81a5e2e36c73cf716f09",
    2018: "a7d6b70e018f6c33c5672354e837bf4a3ca99e35181a2083a68a271958eb4e9e",
    2019: "967dd9a42149cb7c8ce213dbd2c35c287fe77bf3f25b4c0bcff2072c995174c1",
}
# OSHA's national file for calendar year 2019, or its NAICS 2213 rows saved unchanged.
OSHA_SHA256 = {
    "2c6c51b520cdd40a2aa5b01381528b7baa5c8780f02c0ca1fd2dc37751f196ec": "national file",
    "9d37fabfe58c094ac4158483fcf369aabf4ca1bb60b14cfbde4a617ae9de33f1": "NAICS 2213 rows",
}
EXCLUDED_ESTABLISHMENTS = frozenset({
    "352411", "639864", "639866", "639867", "639869", "639870", "639871", "639872", "639873",
    "639874", "639875", "639876", "639877", "639878", "639879", "639880", "639881", "639882",
    "639883", "639885", "639886", "639887", "639888", "639889", "639890", "639891", "639892",
    "639893", "639894", "639895", "639896", "639897", "639898", "639899", "639900", "639901",
    "639902", "639903", "639904", "639905", "639906", "639907", "639914", "639916", "639921",
    "639923", "639924", "639926", "639930", "639935", "639936", "639939", "639940",
})


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _read(path, encoding: str) -> List[Dict[str, str]]:
    with open(path, newline="", encoding=encoding) as fh:
        return list(csv.DictReader(fh))


def _write(rows: List[Dict[str, str]], columns, path: Path) -> None:
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=list(columns), lineterminator="\n")
    w.writeheader()
    w.writerows({c: r[c] for c in columns} for r in rows)
    data = buf.getvalue().encode("utf-8")
    if path.suffix == ".gz":
        with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", filename="",
                                                    mtime=0) as gz:
            gz.write(data)
    else:
        path.write_bytes(data)


def extract_epa(directory, out: Path, check: bool = True) -> Dict[str, int]:
    rows: List[Dict[str, str]] = []
    for fy in FISCAL_YEARS:
        path = Path(directory) / f"NV_FY{fy}_NPDES_DMRS.csv"
        if check and sha256(path) != EPA_SHA256[fy]:
            raise ValueError(f"{path.name}: SHA-256 differs from the documented download")
        rows += _read(path, "latin-1")
    sanitary = {r["EXTERNAL_PERMIT_NMBR"] for r in rows
                if r["PARAMETER_DESC"].startswith(S.SANITARY_PARAMETER_PREFIX)}
    kept = [r for r in rows if r["EXTERNAL_PERMIT_NMBR"] in sanitary]
    _write(kept, S.DMR_COLUMNS, out)
    return {"rows_read": len(rows), "permits": len(sanitary), "rows_kept": len(kept)}


def extract_osha(path, out: Path, check: bool = True) -> Dict[str, int]:
    if check and sha256(path) not in OSHA_SHA256:
        raise ValueError(f"{Path(path).name}: SHA-256 differs from the documented download")
    try:
        rows = _read(path, "utf-8")
    except UnicodeDecodeError:
        rows = _read(path, "latin-1")
    sector = [r for r in rows if r["naics_code"].startswith(S.NAICS_PREFIX)]
    kept = [r for r in sector
            if str(int(float(r["establishment_id"]))) not in EXCLUDED_ESTABLISHMENTS]
    _write(kept, S.OSHA_COLUMNS, out)
    return {"rows_read": len(rows), "sector_rows": len(sector), "excluded": len(sector) - len(kept),
            "rows_kept": len(kept)}
