# Applied AI for Business Operations

Applying data science and machine learning to business operations problems, with a
baseline to beat, honest evaluation and human review. An academic group project is
kept as complementary evidence.

**Project ID:** AI  
**Individual contribution:** member of an academic group project (2024); author of this case.  
**Nature of the work:** historical (declared) for the academic evidence; the business case will be a prototype with synthetic data. See [Evidence labels](#evidence-labels).  
**Project status:** ongoing (same value as in `projects.yaml`).  
**Demo:** not started.  
**Main evidence:** [Academic evidence: Asteroid Prediction (MOID)](docs/academic-evidence.md) (draft, pending QA); [Model card](docs/model-card.md) ([ES](docs/model-card.es.md)) and [Data card](docs/data-card.md) ([ES](docs/data-card.es.md)) for the synthetic prioritisation case.

## Status

This folder is under construction. The academic evidence (AI-01) and the synthetic dataset, baseline, model and evaluation (AI-02) exist so far. Run `PYTHONPATH=src python -m ai_ops.evaluate` and `python -m pytest tests` from this folder (standard library only; Python 3.9+). On synthetic data the transparent baseline is used because the model does not beat it. The
business case, the twelve documentation sections, the code, the tests and the demo will be
added in later pull requests, and this README will link to them when they exist.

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
