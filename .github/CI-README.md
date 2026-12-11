# CI notes

Workflow: `.github/workflows/ci.yml`. Scanners live in `scripts/ci/`, tests in `tests/ci/`.

## Forbidden file types and the single exception

`.github/forbidden-files.txt` blocks Office files (`.xlsx`, `.xlsm`, `.xls`, ...) everywhere.
`.github/forbidden-files-exceptions.txt` lists exact paths that are exempt. There is one:
the reconstructed SCADA workbook (synthetic data only):

```text
02-scada-operational-data-processing-toolkit/excel/scada-reconstructed-workbook.xlsm
```

The match is on the exact path, not on the extension. Any other `.xlsm`, or any other
extension in that folder, still fails. Adding an exception needs the Board's approval.

## Private term list (`FORBIDDEN_TERMS_PRIVATE`)

Besides the public list (`.github/forbidden-terms.txt`), the scanner reads a private list from
the GitHub Actions secret `FORBIDDEN_TERMS_PRIVATE`. The terms are never stored in the repository.

How Paz creates the secret:

1. In GitHub open the repository, then **Settings > Secrets and variables > Actions**.
2. Click **New repository secret**.
3. Name: `FORBIDDEN_TERMS_PRIVATE`.
4. Value: one term per line, matched as literal text, case-insensitive.
5. Click **Add secret**. The next CI run uses it. To change the list, edit the secret.

Behaviour:

- A match is reported as `file:line: término privado`. The term itself is never printed.
- If the secret does not exist or is empty, the job shows a visible warning
  (`::warning`) and does not fail, so PRs are not blocked until the secret is created.
- Secrets are not passed to workflows from forks, so fork PRs also see the warning.

## Docs impact check (`docs-impact`)

On pull requests, `scripts/ci/check_docs_impact.py` fails if a project folder changes files under
`src/`, `data/` or `demo/` without any `.md` change in that project or in `docs/`. The PR body can
waive it by writing `Documentación: no aplica` followed by a reason (the template comment does not
count). Tests: `python3 -m unittest tests/ci/test_docs_impact.py`. PR template:
`.github/pull_request_template.md`.
