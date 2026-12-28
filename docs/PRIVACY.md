# Privacy and anonymisation rule / Regla de privacidad y anonimización

## English

### Rule

Nothing public in this repository (files, pull requests, commits, demos, logs) may name
employers, clients, mines, financial institutions or third-party individuals. Use
generic descriptors instead. Private originals (thesis, spreadsheets, slides, CV,
FIN-RISK-01) are sources only and are never copied here. Every dataset in this repository is
real: a public dataset cited with its source and licence, or my own work with every name removed.
No dataset is invented or generated.

### Allowed generic descriptors (examples)

- "multinational water-services company"
- "PropTech company"
- "small-scale copper mining operation"
- "third-party geological survey (2018)"
- "financial institution", "third-party author"

Full attribution, where needed, is kept only in a private register outside this repository.

### Enforcement

- `.github/forbidden-terms.txt` holds generic prohibited patterns only. It must not
  contain names of real companies or people, because a public list would reveal them.
- Real names live in the private secret `FORBIDDEN_TERMS_PRIVATE` (one literal term per line),
  read by `scripts/ci/scan_forbidden.py` in CI. Findings never echo private rules.
- Changes reach `main` only by pull request, approved by the repository owner.

### Legal basis (reference, not a certification)

- Spain: Regulation (EU) 2016/679 (GDPR) and Organic Law 3/2018 (LOPDGDD).
- Chile: Law 19.628 on the protection of private life and Law 21.719 on personal data protection.

This document states an internal policy and cites the relevant laws. It does not claim
certified compliance with any of them and is not legal advice.

## Español

### Regla

Nada público en este repositorio (archivos, PR, commits, demos, logs) puede nombrar
empresas empleadoras, clientes, minas, entidades financieras ni personas terceras. Se usan
descriptores genéricos. Los originales privados (tesis, Excel, PPT, CV, FIN-RISK-01) son
solo fuente y nunca se copian aquí. Todos los datos de este repositorio son reales: un
conjunto de datos público citado con su fuente y licencia, o mi propio trabajo sin ningún nombre.
Ningún dato se inventa ni se genera.

### Descriptores genéricos permitidos (ejemplos)

- «multinacional de servicios de agua»
- «empresa PropTech»
- «faena minera de cobre a pequeña escala»
- «levantamiento geológico de terceros (2018)»
- «entidad financiera», «autor tercero»

La atribución completa, cuando se necesite, se guarda solo en un registro privado fuera del repositorio.

### Aplicación

- `.github/forbidden-terms.txt` contiene solo patrones genéricos. No debe incluir nombres
  de empresas o personas reales, porque una lista pública los revelaría.
- Los nombres reales están en el secreto privado `FORBIDDEN_TERMS_PRIVATE` (un término literal
  por línea), leído por `scripts/ci/scan_forbidden.py` en CI. Los hallazgos nunca muestran las reglas privadas.
- Los cambios llegan a `main` solo por PR, aprobados por la propietaria del repositorio.

### Base legal (referencia, no certificación)

- España: Reglamento (UE) 2016/679 (RGPD) y Ley Orgánica 3/2018 (LOPDGDD).
- Chile: Ley 19.628 sobre protección de la vida privada y Ley 21.719 sobre protección de datos personales.

Este documento expresa una política interna y cita las normas aplicables. No afirma
cumplimiento certificado de ninguna y no constituye asesoramiento jurídico.
