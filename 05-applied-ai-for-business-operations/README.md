# Applied AI for Business Operations

Applying data science and machine learning to business operations problems, with a
baseline to beat, honest evaluation and human review. An academic group project is
kept as complementary evidence.

**Project ID:** AI  
**Individual contribution:** member of an academic group project (2024); author of this case.  
**Nature of the work:** historical (declared) for the academic evidence; the business case (exception prioritisation) is a prototype with synthetic data. See [Evidence labels](#evidence-labels).  
**Project status:** ongoing (same value as in `projects.yaml`).  
**Demo:** not started.  
**Results at a glance:** [results page](docs/results.md) ([ES](docs/results.es.md))  
**Main evidence:** [Academic evidence: Asteroid Prediction (MOID)](docs/academic-evidence.md) (draft, pending QA); [Model card](docs/model-card.md) ([ES](docs/model-card.es.md)) and [Data card](docs/data-card.md) ([ES](docs/data-card.es.md)) for the synthetic prioritisation case.

## Status and how it works

Two pieces exist: the academic evidence (AI-01) and the exception-prioritisation case (AI-02), with a synthetic dataset, a rule baseline, a model, an evaluation and tests. On synthetic data the transparent rule baseline is kept because the model does not beat it; the [results page](docs/results.md) shows why.

```mermaid
flowchart LR
    A[Synthetic exceptions<br/>6,000 rows] --> B[Split 60/20/20<br/>before any fitting]
    B --> C[Rule baseline<br/>written protocol]
    B --> D[Logistic model<br/>threshold tuned on validation]
    C --> E{Pre-set selection rule<br/>on the test set, used once}
    D --> E
    E --> F[Ranked proposal<br/>with reasons]
    F --> G[A person reviews<br/>and decides]
```

Run from this folder (standard library only; Python 3.9+):

```bash
PYTHONPATH=src python -m ai_ops.evaluate
python -m pytest tests
```

Not written yet: the twelve standard documentation sections and the live demo.

## Evidence labels

Every claim in this case belongs to one of these categories. Each document says which one applies.

- **Historical (declared):** what happened, as stated by the author. No original artefact is published.
- **Inspected artefact:** an original artefact was reviewed; only an anonymised summary is published.
- **Reconstruction:** a new rebuild of a private or lost artefact, using synthetic data.
- **Simulation:** synthetic data and process that model the situation. No claim about the real system.
- **Prototype:** a new proposal that has not been used in operation.

## Confidentiality

No original company files, names, figures or personal data are published. Group members
are not named. Code, models and data of the academic repository are linked, not copied.
