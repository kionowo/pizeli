# PiZeLi 0.1.2

The public Python implementation lives directly in `pizeli`; the previous
implementation namespace and command alias are removed.

- Install the distribution `pizeli` and use the command `pizeli`.
- Import the documented Python API with `from pizeli import TrustRun`.
- The extension discovery group is `pizeli.presets`.
- Overrides use `PIZELI_STATE_DIR` and `PIZELI_LITATOLI_BINARY`.
- Per-user state resides in `~/.local/state/pizeli` (or
  `$XDG_STATE_HOME/pizeli`); the optional account session is `~/.config/pizeli`.

The original signed examples, test keys, evidence chain, and released package
artifacts are immutable historical evidence. They are retained byte-for-byte.
New executions and telemetry use the current PiZeLi identity; the verified
formats, signatures, evidence contracts and security controls are unchanged.

The optional Critical extension must use the matching `pizeli-critical`
distribution and leave the old package uninstalled.
