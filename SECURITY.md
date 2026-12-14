# Security Policy

## Scope

This is a public portfolio repository with documentation, demo data built for
the portfolio and supporting scripts. It does not run production services and holds no
credentials or private data by design.

## Reporting a vulnerability

Please report privately; do not open a public issue.

- Use GitHub's **Report a vulnerability** option under the repository's
  *Security* tab (private vulnerability reporting).
- Include the affected path, a description and steps to reproduce.

Expected handling: acknowledgement on a best-effort basis; fixes land through
pull requests approved by the maintainer.

## Sensitive data

If you find confidential or private material (private originals, client data,
credentials) in this repository, report it as above. Do not copy or redistribute
it. Such material will be removed and any exposed secret rotated.

## Repository safeguards

- CI runs a secret scan and a forbidden-terms/file-types scan on every pull request.
- Demo datasets contain no confidential records: they hold either figures reported in a source study or data built for this portfolio.
- Changes reach `main` only by pull request approved by the maintainer.
