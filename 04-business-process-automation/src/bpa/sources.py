"""The two public sources of BPA-02 and the codes they use.

* EPA ICIS-NPDES Discharge Monitoring Reports (DMR), Nevada, fiscal years 2013-2019:
  one row per required value of a permit, with its limit and any violation.
* OSHA Injury Tracking Application, Form 300A summaries, calendar year 2019,
  NAICS 2213 (water, sewage and other systems): one row per establishment and year.

Code meanings are taken from the publishers' own data dictionaries, cited in
docs/kpi-dictionary.md and data/README.md.
"""

# ------------------------------------------------------------------ EPA DMR
DMR_COLUMNS = (
    "EXTERNAL_PERMIT_NMBR", "PERM_FEATURE_NMBR", "LIMIT_SET_DESIGNATOR", "PARAMETER_CODE",
    "PARAMETER_DESC", "MONITORING_LOCATION_CODE", "STATISTICAL_BASE_CODE",
    "LIMIT_VALUE_TYPE_CODE", "LIMIT_TYPE_CODE", "LIMIT_VALUE_QUALIFIER_CODE",
    "LIMIT_VALUE_STANDARD_UNITS", "STANDARD_UNIT_DESC", "MONITORING_PERIOD_END_DATE",
    "DMR_VALUE_QUALIFIER_CODE", "DMR_VALUE_STANDARD_UNITS", "NODI_CODE",
    "VALUE_RECEIVED_DATE", "DAYS_LATE", "VIOLATION_CODE",
)
DMR_DATE_FORMAT = "%m/%d/%Y"
# Parameter that marks a sanitary (sewage) treatment plant: 5-day biochemical oxygen demand.
SANITARY_PARAMETER_PREFIX = "BOD, 5-day"

LIMIT_OPERATORS = ("<=", "<", ">=", ">", "=")
LIMIT_TYPES = ("ENF", "ALR")          # enforceable limit, alert limit
VIOLATIONS = ("D80", "D90", "E90")    # value not received (x2), effluent violation
NON_RECEIPT = frozenset({"D80", "D90"})
EFFLUENT_VIOLATION = "E90"

# No-data indicator (NODI) codes, grouped for KPI-03 (EPA DMR NODI code list).
NODI_NOT_REQUIRED = frozenset({"C", "9", "7", "2", "F"})  # nothing to sample this period
NODI_ANALYSED = frozenset({"B", "Q"})                     # sampled, below detection
NODI_MISSING = frozenset({"D", "E", "M", "X", "8", "V", "R", "G", "H", "P"})
NODI_CODES = NODI_NOT_REQUIRED | NODI_ANALYSED | NODI_MISSING

# ------------------------------------------------------------------ OSHA 300A
OSHA_COLUMNS = (
    "establishment_id", "state", "naics_code", "size", "year_filing_for",
    "annual_average_employees", "total_hours_worked", "total_deaths", "total_dafw_cases",
    "total_djtr_cases", "total_other_cases", "total_dafw_days",
)
# Columns of OSHA's file that never leave the extract step (identity and address).
OSHA_DROPPED = (
    "id", "company_name", "establishment_name", "ein", "street_address", "city",
    "zip_code", "created_timestamp", "change_reason",
)
NAICS_PREFIX = "2213"
# OSHA size codes: most employees at any point of the year.
SIZE_MAX_EMPLOYEES = {1: 19, 2: 249, 3: None}   # 1: < 20, 2: 20-249, 3: 250 or more
HOURS_PER_YEAR = 8760
