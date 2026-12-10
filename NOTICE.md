# NOTICE — Licensing map

This repository has three distinct regimes. Each path belongs to exactly one.

| Regime | Applies to | Terms |
|--------|-----------|-------|
| **MIT** | Own code, scripts, tests, demos and configuration (see list below) | [LICENSE](LICENSE), holder Paz Reumante |
| **All rights reserved** | Case-study texts, narrative documentation, figures, own datasets | [LICENSE-CONTENT.md](LICENSE-CONTENT.md), © Paz Reumante |
| **Third party — not licensed here** | Cited works by other authors (survey authors, thesis co-author, standards and regulations) | Rights remain with their authors |

## Paths covered by MIT

- `scripts/` — automation scripts
- `tests/` — tests
- `.github/` — CI workflows and scanner configuration
- `.markdownlint-cli2.jsonc`, `.gitignore` — configuration files
- Source code and configuration inside any demo folder (e.g. `*/demo/`),
  limited to code files (`.py`, `.js`, `.ts`, `.html`, `.css`, `.bas`, `.cls`,
  `.yml`, `.yaml`, `.json`, `.jsonc`, `.toml`) and excluding any data files
  that live next to them.

## Paths NOT covered by MIT (all rights reserved)

- `01-engineering-degree-project/` and every other `NN-*/` case-study folder:
  texts, `docs/`, `assets/` (figures, diagrams, images), `data/`,
  `deliverables/`, `references/` (own commentary).
- `docs/` (including architecture decision records) and all `README.md` files.
- Any dataset, even synthetic, unless a file inside it states otherwise.

## Third-party material

Works, standards, regulations and survey material cited or referenced in the
case studies are not licensed by this repository. They keep the rights of their
authors and are cited for reference only.

## Rule for ambiguity

If a file is not listed as MIT above, it is **not** MIT: the default is all
rights reserved. New code folders must be added to the MIT list through a pull
request that updates this file.
