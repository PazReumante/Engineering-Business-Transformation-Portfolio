# Data card: mailed, unpaid road traffic fines

**Evidence label:** rebuilt on public data. Spanish version: [data-card.es.md](data-card.es.md).

## Source

de Leoni, M. and Mannhardt, F. (2015). *Road Traffic Fine Management Process*. 4TU.ResearchData. <https://doi.org/10.4121/uuid:270fd440-1057-4fb9-89a9-b699b47990f5>. The log's metadata describes it as a real-life log from a government source, with rights stated as "Public".

The case reads the copy kept in case 03, [`events.csv.gz`](../../03-real-estate-operations-optimisation/data/road-traffic-fines/README.md) (561,470 events in 150,370 fines, sha256 `9a1f0bd2720c6f95784c5c840b2e6bc7e0412a18b7d46139b094b68bc1f7de1b`). That page gives the download, the commit and every step of the conversion. No second copy is kept here.

## Which fines

`src/ai_ops/dataset.py` builds one record per fine that meets three conditions:

1. It was mailed (`Send Fine`).
2. It was not dismissed when created (`dismissal` is `NIL`).
3. No payment was recorded on or before the mailing date.

That leaves 102,914 fines. They are the queue a team would face: the letter has gone and the money has not come.

## Fields

Every feature is known on the mailing date; the label is what the log records afterwards.

| Field | Meaning |
|---|---|
| `case_id` | Identifier of the fine in the log |
| `year` | Year the fine was created |
| `amount` | Amount of the fine, euros |
| `expense` | Postal expense charged on mailing, euros |
| `points` | Licence points |
| `days_to_send` | Days from creation to mailing |
| `vehicle_class` | Vehicle class as published |
| `article` | Legal article as published |
| `collection` | 1 if the fine later reached `Send for Credit Collection`, else 0 |

## Split by time

| Part | Years created | Fines | Ended in collection |
|---|---|---|---|
| Train | 2000-2007 | 71,316 | 58.8 % |
| Validation | 2008 | 8,106 | 54.4 % |
| Test | 2009 | 8,422 | 56.5 % |

The model always meets fines later than the ones it learned from. Fines created from 2010 on are left out: the log closes on 2013-06-18, and many of them had not reached their end by then. For fines created in 2009 the log runs at least 1,265 more days; in the older years, 2.0 % of the fines that reached collection did so later than that, which bounds the share of 2009 outcomes the log could still be missing.

## Known limits

- The log records what the system did, not why a person paid or did not. Nothing in it describes the offender, so the features describe the fine alone.
- One administration and one decade; the result is evidence about this process, not a rule for every collection process.

## Privacy

Cases carry only a code. The conversion drops the `org:resource` and `matricola` columns. No person is named.

## Reproduce

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate
```
