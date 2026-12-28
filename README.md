# PiZeLi Trust Bundle

**Run critical software through the trust stack, get proof.**

PiZeLi runs your command in an isolated sandbox, decides what it may send
out from a signed policy, and seals what happened into a signed evidence chain —
one command, correlated by one `run_id`. It is for teams that must run code they
do not fully trust and then hand an auditor a verifiable record of the run.

| Brick | Engine | What it does |
|---|---|---|
| **N** | naZelo | runs your command in an isolated sandbox |
| **P** | PimaTika | DECIDES what the command may send out, from a signed permit |
| **L** | Litatoli | seals what happened into a signed, chain-linked evidence log |

One command. One `run_id`. One evidence chain that an auditor can query by that
id to get the whole story of the run.

## What it costs

**Nothing.** This package is the wiring: it composes three engines that are each
free to run, and hands the result back as one chain under one `run_id`. There is
no licence to buy for the composition itself.

What the engines charge for is theirs. Pimatika sells the management of signed
manifests, keys and the agents that carry them; Litatoli sells retention,
reports and witnessing of the chains you produce. Buy those from them, when you
need them.

The one service this command can reach is opt-in: `pizeli run --submit`
hands a finished run's evidence — its chain and its signed statement — to
naZelo's hosted service at `https://api.nazelo.dev` to have it sealed there. It
is off unless you pass it, needs a token, and is open to organisations holding a
naZelo Critical licence. Nothing runs on our servers; only the evidence is sent.
See [Getting Started](docs/GETTING-STARTED.md#5-have-the-run-sealed-by-a-third-party).

**Strict by default, sealed by default.** The default `native` preset requests a
read-only workspace and deny-all network. A signed permit can grant only the
paths and network targets it authorizes. Runs are sealed by Litatoli unless
`--no-seal` is explicitly selected; unsealed runs still use naZelo isolation
and PimaTika policy when a permit is supplied, but produce no Litatoli chain,
attestation, or cryptographic assurance claim. Without a permit, no PimaTika
policy engine is involved.

## Install

```bash
pip install pizeli        # Python 3.12–3.14
```

Or from release wheels, without an index for the stack's own packages — see
[INSTALL.md](docs/INSTALL.md).

It needs the `litatoli` binary on `PATH` (or `$PIZELI_LITATOLI_BINARY`) to
seal — that binary is what signs the chain. **`pizeli doctor`** checks the
whole stack and reports which capabilities are READY (isolate → seal → egress →
three bricks) and what is missing; it exits non-zero until the three-brick path
is ready, so it works as a CI gate. Full setup of engines, keys and eBPF tooling
is in [INSTALL.md](docs/INSTALL.md).

Not a Python shop? You don't import anything. Run the command — the `run_id` and
the evidence path come back on stdout/JSON. Python is an implementation detail.

## Quickstart

```bash
# Isolated + sealed, no network (the default policy is deny-all):
pizeli run -- pytest -q
# run_id: 9f2c… · exit=0 · no egress (deny-all) · sealed → …/chain.jsonl
#   assurance: observed · witness: local-pin · admission: not-required
```

That is one sealed run: naZelo isolates, Litatoli seals, deny-all egress by
default. PiZeLi **refuses to pretend** — a run whose command passed but
whose evidence could not be sealed is reported as `NOT SEALED` and exits 3,
never as a green pass, and no attestation is written for it.

The chain is kept out of the command's reach, in your state directory
(`~/.local/state/pizeli/evidence/…`, one per workspace); a chain the
command could write — in the workspace, or under a path it is granted — is
refused before anything runs.

To add a signed permit (so PimaTika decides each egress and you get an ALLOW/DENY
with a semantic reason), then verify the chain offline, follow
**[docs/GETTING-STARTED.md](docs/GETTING-STARTED.md)**.

## Presets

`pizeli presets` lists what your install can run with. The default preset is native: TrustLevel LOCAL with read-only workspace and no network capability. dev and ci explicitly grant a read-write workspace; untrusted uses gVisor with a read-only workspace. A preset is usable only when naZelo runtime probes confirm enforcement on this host. The native name does not imply a Windows or macOS backend is installed; doctor is the source of truth. No preset speaks to anything unless an explicit permit or allow rule grants egress.

To run against a simulated peer for a critical domain — a PLC, an HL7 listener,
a FIX gateway, an ePassport chip — the matching licensed **PiZeLi Critical**
extension is required. The licensed distribution `pizeli-critical` is available
on request, with a matching `nazelo-critical` wheel. See the [Critical installation
guide](docs/INSTALL.md#run-against-a-simulated-critical-peer) for the GPV-protected
installer; a bare licence key does not open the private index. The extension
registers one preset per domain, plus a microVM variant of each, on the command
you already use: no second command. Ask for one of its presets without it, and
the refusal names the package rather than letting the run proceed against nothing.

## Documentation

**Start here**

- [Getting Started](docs/GETTING-STARTED.md) — install, a sealed run, a
  permit-governed run with an ALLOW and a DENY, and verifying the chain offline.
- [The conclusive test](docs/CONCLUSIVE-TEST.md) — the committed, reproducible
  three-brick end-to-end run.

**Before you rely on it**

- [Operating limits](docs/OPERATING-LIMITS.md) — what each control proves and
  where it stops (`enforced` is not `attested`, what TLS hides, how data-class
  detection is evaded). Read this before trusting a result.
- [Disclosure policy](docs/DISCLOSURE-POLICY.md) — what leaves the machine (your
  choice, safe default). Read this before enabling any export.

**Contracts and reference**

- [Evidence Contract](docs/EVIDENCE-CONTRACT.md) — the canonical model of what
  PiZeLi proves.

**Baseline**

- [Integration contract](docs/INTEGRATION-CONTRACT.md) — what the three
  engines guarantee together, what they need, and what they do not do. Proven
  by the composition job, run on demand and on every release tag, against
  whatever revision each engine is at.

Everything published, as a site: <https://docs.nazelo.dev/trust/>. PiZeLi documentation is currently hosted alongside naZelo's, without requiring a separate domain.

## License

Source-available under the Business Source License 1.1 (BUSL-1.1), not open
source. On the Change Date, 2030-12-23, it converts to the Apache License 2.0.
The parameters and the Additional Use Grant are in `LICENSE`.
