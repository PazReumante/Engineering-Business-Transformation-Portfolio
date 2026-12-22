# Applied AI for Business Operations

A model earns a place in an operation when it does better than a simpler rule, and a
person still makes the decision. This case tests that on a real public record: 102,914
road traffic fines managed by a public administration's information system, and one
question an operations team faces every day. When a fine is mailed and is still unpaid,
which ones should a person follow up first, because they are the ones heading for credit
collection? A rule a team already understands, a trained model, an evaluation on a later
year used only once, and human review of every proposal. An academic group project (2024)
is kept as complementary evidence.

**Project ID:** AI  
**Individual contribution:** member of an academic group project (2024); author of this case.  
**Nature of the work:** original work for the academic evidence; the business case is rebuilt on public data. See [Evidence labels](#evidence-labels).  
**Project status:** ongoing.  
**Demo:** not started.  
**Results at a glance:** [results page](docs/results.md) ([ES](docs/results.es.md))  
**Main evidence:** [Academic evidence: Asteroid Prediction (MOID)](docs/academic-evidence.md); [Model card](docs/model-card.md) ([ES](docs/model-card.es.md)) and [Data card](docs/data-card.md) ([ES](docs/data-card.es.md)) for the collection-risk case.  
**Spanish version:** [README.es.md](README.es.md)

## Status and how it works

Two pieces exist: the academic evidence (AI-01) and the collection-risk case (AI-02), built on the public Road Traffic Fine Management Process log that case 03 also uses. The rule that follows up the highest amounts first is kept, because the model does not beat it on the test year; the [results page](docs/results.md) shows the comparison.

```mermaid
flowchart LR
    A[Public event log<br/>102,914 mailed, unpaid fines] --> B[Split by year<br/>train 2000-2007, validation 2008, test 2009]
    B --> C[Rule<br/>highest amount first]
    B --> D[Logistic model<br/>fitted on train only]
    C --> E{Selection rule fixed in advance<br/>on the test year, used once}
    D --> E
    E --> F[Ordered follow-up list<br/>with reasons]
    F --> G[A person reviews<br/>and decides]
```

Run from this folder (standard library only; Python 3.9+). The data file is the one in [case 03](../03-real-estate-operations-optimisation/data/road-traffic-fines/README.md):

```bash
PYTHONPATH=src python -m ai_ops.evaluate
python -m pytest tests
```

Not written yet: the twelve standard documentation sections and the live demo.

## Evidence labels

Every claim in this case belongs to one of these categories. Each document says which one applies.

- **Original work:** what I did at the time, shown with the original artefact or, where the artefact is private, with its method and a summary.
- **Rebuilt on public data:** the same method run today on a real public dataset, with its source, licence and download date.
- **Today's improvement:** what I would do now with the same problem, shown next to the original.

## Confidentiality

No original company files, names, figures or personal data are published. Group members
are not named. Code, models and data of the academic repository are linked, not copied.
The fines log identifies cases only by code; it holds no names of offenders.
