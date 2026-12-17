# RE-01 AS-IS / TO-BE of property appraisal control and state machine

**Project:** RE (Real Estate Operations Optimisation)  
**Evidence label:** AS-IS = *inspected artefact* (anonymised summary of an internal procedure, two private presentations reviewed on 2026-12-10; nothing copied). TO-BE and the state machine = *prototype* (a new proposal, not used in operation).  
**Individual contribution:** not declared here. This document does not claim any historical result.  
**Status:** draft; independent review pending.

## 1. Scope and privacy

The case concerns the daily control of property appraisal requests ordered by a PropTech company to external appraisal firms, so that a mortgage lender can confirm the value of a financed asset. The source describes an internal operations procedure and, separately, a billing procedure. Only the operations procedure is modelled here.

No company, client, lender, person, system or file name appears in this repository. Systems are described by role ("request mailbox", "document repository", "management system A/B"). Figures that appear in the private source (counts of active, urgent or blocked operations, invoice amounts) are **not reproduced**: they are historical data of a real entity and are not needed to define the process. All data used in tests is synthetic (`SYN-nnn` identifiers).

## 2. AS-IS (summary of the inspected procedure)

Source: internal procedure on appraisal operations control (private, summarised). Rule IDs below are local to this document and are used for traceability in the tests and the TO-BE.

| ID | What the source describes |
|---|---|
| A-01 | The control file tracks the *live* flow of each appraisal, not the invoice. Its purpose is to know every day which appraisals are pending, blocked, in follow-up or ready to close. |
| A-02 | An appraisal starts when a financed asset needs its mortgage value confirmed. Entry points: request mailbox, signed purchase-deposit folder, a "pending" status in management system A, financing validation, works-in-progress review, and the asset code being located. |
| A-03 | Before sending the value query, mandatory documents are prepared and stored in the asset folder of the document repository: land-registry extract under 3 months old, cadastral reference, floor plan, energy certificate if available, 3 or 4 photos, and protected-housing / parking data when applicable. Incomplete documents delay query, order and report. |
| A-04 | The order ("alta") formalises the request with the appraisal firm. Critical order data: buyer/holder, tax ID, property address, registry data, contact for the visit, attached documents, lender-approved firm, **order date**. |
| A-05 | The order date is the single bridge to billing: once it exists, a payment obligation exists. The operations file must not absorb the invoice; it only indicates whether the obligation has passed to billing control. |
| A-06 | Follow-up statuses, in order: pending query, query sent, pending order, pending visit, visit scheduled, report in progress. |
| A-07 | The follow-up table is sorted by alert and age. Control columns: days since query, days since order, alert, suggested action, priority, control observation. |
| A-08 | The dashboard filters by month, appraisal firm or status and prioritises blocked, urgent and old operations. |
| A-09 | Closure requires: correct property identified, appraised value compared with the agreed purchase value, report stored, report sent to the client, both management systems updated, value differences escalated, operational status closed. A correct closure is *report received + value validated + systems updated*. |
| A-10 | A daily checklist lists what must be seen first: blocked operations, urgent alerts, pending orders, pending visits, old queries without progress, reports in progress, works in progress, statuses not updated, orders that create a payment obligation, closures pending in systems. |

### 2.1 AS-IS pain points (derived, not measured)

These follow from the structure of the procedure. No time or error figures are claimed.

1. Status is a free spreadsheet column, so nothing prevents skipping or reversing a step (A-06).
2. Urgency, blocked and works-in-progress appear as separate reading angles in the dashboard and checklist (A-08, A-10) but share one status column with the workflow, which mixes two kinds of information.
3. Closure depends on a manual checklist spread over two systems (A-09); a closure can be recorded with one check missing.
4. The order date is mandatory in practice (A-04, A-05) but not enforced at the step where it is created.

## 3. TO-BE (prototype)

| ID | Change | Traces to |
|---|---|---|
| T-01 | One explicit workflow state per appraisal, with seven values and only forward single-step transitions. | A-06 |
| T-02 | Urgency (normal / urgent) and works status (not applicable / in progress / finished) are separate dimensions. Changing them never changes the workflow state, and vice versa. | A-02, A-08, A-10 |
| T-03 | Registering the order is rejected without an order date. | A-04, A-05 |
| T-04 | Closing is rejected unless the three closure checks are true; the rejection names the missing checks. | A-09 |
| T-05 | Closed appraisals are terminal and their dimensions are frozen. | A-09 |
| T-06 | Billing stays outside the model. The only link is the order date. | A-05 |

## 4. State machine

### 4.1 States

| Code | State | Meaning (from A-06, A-09) |
|---|---|---|
| `pendiente_consulta` | Pending query | Appraisal needed; query not yet sent. Initial state. |
| `consulta_enviada` | Query sent | Value query sent to the appraisal firm. |
| `pendiente_alta` | Pending order | Waiting for the order to be registered. |
| `pendiente_cita` | Pending visit | Order registered; visit not yet arranged. |
| `cita_agendada` | Visit scheduled | Visit date agreed. |
| `informe_en_curso` | Report in progress | Visit done; report being produced or awaited. |
| `cierre` | Closed | Terminal. Operational closure completed. |

### 4.2 Transitions

```text
pendiente_consulta -> consulta_enviada -> pendiente_alta -> pendiente_cita
   -> cita_agendada -> informe_en_curso -> cierre
```

| From | To | Guard |
|---|---|---|
| `pendiente_alta` | `pendiente_cita` | Order date present (T-03). |
| `informe_en_curso` | `cierre` | `report_received`, `value_validated` and `systems_updated` all true (T-04). |
| any other adjacent pair | next state | none |

Every other pair, including staying in place, skipping a state and going backwards, is invalid and raises `InvalidTransition`, leaving the record unchanged (T-01, T-05).

### 4.3 Dimensions (independent of the state)

| Dimension | Values |
|---|---|
| Urgency | `normal`, `urgente` |
| Works | `no_aplica`, `obra_en_curso`, `obra_terminada` |

Both can be set in any workflow state except `cierre` (T-02, T-05).

### 4.4 Open points (not decided, not invented)

- **Blocked operations.** The source counts "blocked" operations as an alert category but does not say whether blocked is a state or a flag. It is left out of the model until the owner decides; a third independent dimension is the likely option.
- **Corrections.** The source does not describe re-opening a closed appraisal or going back a step. The model forbids both; if real cases exist they need an explicit rule.
- **Value difference escalation** (A-09) is a manual step and is not modelled.

## 5. Verification

Implementation: `src/re_ops/states.py`. Tests: `tests/test_states.py`, run with `python -m unittest discover -s tests` from this folder. They cover all 49 state pairs (only the 6 adjacent ones are valid), both guards, closure with each missing check, terminal state, and independence of the two dimensions. This is self-verification by the author; QA verdict pending.
