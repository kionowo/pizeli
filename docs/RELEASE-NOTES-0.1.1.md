# PiZeLi 0.1.1

This release renames the integration previously distributed as naZelo Trust.
The three engines and the evidence and enforcement contracts are unchanged.

- Install the distribution `pizeli` and use the command `pizeli`.
- Import the documented Python API with `from pizeli import TrustRun`.
- Python 3.12, 3.13 and 3.14 are covered by the composition matrices.
  This requires naZelo >=0.1.1 and PimaTika and pimatika-nazelo >=0.1.3.
  The optional Critical extension has separate compatibility requirements.

## Migration

In an existing environment:

```bash
python -m pip uninstall nazelo-trust
python -m pip install pizeli
pizeli doctor
```

Do not install both distributions in one environment: they share the
implementation namespace. The installed PiZeLi package provides
`nazelo-trust` as a transitional alias so existing shell scripts can migrate.
The Python module `nazelo_trust`, extension group `nazelo_trust.presets`,
existing signed evidence, state and session directories, environment variable
names and hosted service/product identifiers retain their original semantics
and spelling. No evidence is rewritten or moved.

The private naZelo Critical extension must be updated to depend on
`pizeli>=0.1.1` before migrating an environment that uses it.
Previously published 0.1.0 artifacts remain available under their original
name; do not remove or transfer ownership of that name.
