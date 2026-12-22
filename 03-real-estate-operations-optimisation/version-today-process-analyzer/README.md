# Today's version: process analyzer

Spanish version: [README.es.md](README.es.md). 2026 version: [`../version-2026-excel-control/`](../version-2026-excel-control/README.md). Automatic checks in Python: [`../version-today-control-checks/`](../version-today-control-checks/README.md).

A web page that applies the method of my 2026 operational control to any process that leaves an event log, whether a sale, an order, a case file or a work order. Three columns are enough: the case, the stage and the date. The page checks data quality, ranks cases in a priority queue with an alert rule set per stage, measures how long each step takes and which paths the process follows, and reconciles two tables by a key and an amount. The file is processed in the browser and is not sent to any server.

## Files

| File | Contents |
|---|---|
| [`index.html`](index.html) | The analyzer page, in Spanish and English. |
| [`motor.js`](motor.js) | Calculation engine: CSV and Excel reading, column detection, quality checks, alert rule, time between stages, paths and reconciliation. |
| [`demo/`](demo/) | Example data the page loads: the fines created from January to March 2009 in the public log in [`../data/road-traffic-fines/`](../data/road-traffic-fines/README.md), with all their events. |
| [`build_demo.py`](build_demo.py) | Rebuilds the three files in `demo/` from the public log. |

## How to use it

Browsers do not let a page opened from disk read other files, so serve the project folder:

```bash
cd 03-real-estate-operations-optimisation
python -m http.server 8000
```

Then open <http://localhost:8000/version-today-process-analyzer/>.

1. **Use example data** loads the 2009 cohort with the rule already set. For another process, load its log as CSV or Excel.
2. In **Columns and alert rule**, check which column holds the case, the stage and the date. Each stage is marked as in progress, closed or blocked, and can have its own deadline.
3. The rule is the 2026 one: a case at a blocked stage is **Blocked**; at a closed stage, **OK**; if the days left to meet its stage's deadline are no more than the margin, **Urgent**; otherwise, **Follow-up**.
4. The priority queue, the data-quality table and the reconciliation export to CSV. Fonts and the Excel library load from the internet.

## Results on public data

*Measured with the files in this repository, with a cut-off date of 30 June 2009.*

- The cohort has 2,611 cases and 9,218 events. None of the six quality checks finds a faulty row. 3,006 events fall after the cut-off date and are left out of the calculation.
- With a 90-day deadline for creation, 60 days for every other stage and a 10-day margin, the queue holds 244 urgent cases, 19 blocked, 1,399 in follow-up and 949 closed.
- The longest step runs from creating a fine to sending it: 1,455 times, with a median of 104 days and a 90th percentile of 124 days. The median exceeds the 90-day deadline the rule uses.
- The process follows 13 distinct paths. The three most frequent are creation, sending and notification (1,020 cases, 39.1 %), creation and payment (941 cases, 36.0 %), and creation and sending (357 cases, 13.7 %).
- Reconciling the total paid the system recorded with the sum of the payments finds a difference in 1 of the 2,611 cases. It is the same case that check C08 flags in [`../version-today-control-checks/`](../version-today-control-checks/README.md).

*Interpretation.* The rule and the deadlines are settings of the page, not the rules of the body that managed these fines. The results show how the method behaves on a real process; they do not assess that body.

## Code and tests

`../tests/test_process_analyzer.py` checks that the files in `demo/` match the public log, that every file the page loads exists, that the page sends no data to any server and that the Spanish and English texts use the same keys. With Node, it also runs the engine on the cohort: the alerts add up to every case, the reconciliation finds the same cases as check C08, and date and amount reading, the quality checks and the reconciliation's difference types give the expected results. The full page does not run in continuous integration.

## Source

de Leoni, M. and Mannhardt, F. (2015). *Road Traffic Fine Management Process*. 4TU.ResearchData. <https://doi.org/10.4121/uuid:270fd440-1057-4fb9-89a9-b699b47990f5>. Details of the copy used and its conversion in [`../data/road-traffic-fines/README.md`](../data/road-traffic-fines/README.md).
