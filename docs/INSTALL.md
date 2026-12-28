# Installing PiZeLi

PiZeLi wires four moving parts (naZelo, PimaTika, Litatoli, and this harness).
This is the one place that sets them up, and one command that tells you whether
they are ready: **`pizeli doctor`**. Run it after each step below — it reports
exactly what is still missing.

What the three engines guarantee together, and what they need, is the
[integration contract](INTEGRATION-CONTRACT.md).

## Capabilities, in order

You do not need everything to start. Each capability builds on the last:

| Capability | Needs | What it gives you |
|---|---|---|
| **Isolate** | the `nazelo` package | run a command in a sandbox |
| **Seal** | + the `litatoli` binary and its keys | sign the run into an evidence chain |
| **Egress** | + eBPF tools + root | enforce and observe network egress |
| **Three bricks** | + `pimatika` + `pimatika-cli` | PimaTika decides from a signed permit |

## 1. The harness and the Python engines

Python 3.12, 3.13 or 3.14, on a platform for which PimaTika provides a wheel.

```bash
python3 -m venv ~/.venvs/pizeli && . ~/.venvs/pizeli/bin/activate
pip install "pizeli[transparency]"   # pulls in nazelo, pimatika, pimatika-nazelo
pizeli doctor                        # → Isolate READY
```

`[transparency]` adds what the TSA and SCITT anchors read (asn1crypto,
cbor2); leave it out if you anchor with Rekor, a ledger or nothing.

**From release wheels** (no index for the four packages of the stack): put
the four wheels side by side — `pizeli` from this release, `nazelo`
from naZelo's, and `pimatika-nazelo` (pure Python) and `pimatika` (built for
your platform and interpreter) from PimaTika's — and install from that
directory; everything else comes from the index as usual:

```bash
pip install --no-index --no-deps ./wheels/*.whl     # the four, and nothing in their place
pip install --find-links ./wheels "pizeli[transparency]"
pip check
```

**From checkouts**, the way CI builds them, with `<pimatika>` and `<nazelo>`
standing for checkouts of those repositories: `pip wheel --no-deps -w wheels .
<pimatika>/integrations/nazelo <nazelo>` and
`maturin build --release -i python --manifest-path <pimatika>/python/Cargo.toml --out wheels`,
then the two commands above. For development, `pip install -e ".[dev]"` after
the engines.

## 2. Litatoli — the sealing binary + keys

Put the `litatoli` binary on `PATH` (or point `$PIZELI_LITATOLI_BINARY` at it), then
provision its two keys once:

```bash
litatoli keygen              # writes ~/.config/litatoli/{signing.key,ed25519.key}
pizeli doctor             # → Seal READY
```

Now `pizeli run -- <cmd>` works and seals (isolation + evidence, no network).

## 3. eBPF tooling + privilege (for egress enforcement)

```bash
sudo apt-get install -y bpftool iproute2 clang util-linux   # bpftool, tc, clang, nsenter
sudo env "PATH=$PATH" pizeli doctor   # → Egress READY
```

A per-run network namespace needs `CAP_SYS_ADMIN`, so a run that enforces
egress is started as root, and `doctor` asks the eBPF controller the question
`run` asks, as the user it runs as: as yourself it says Egress is blocked and
why; under `sudo` it says whether a run under `sudo` would enforce.

## 4. pimatika-cli (for the three-brick permit path)

Build `pimatika-cli` and put it on `PATH` (or set `$PIMATIKA_CLI`). It signs the
permit that PimaTika verifies:

```bash
pizeli doctor             # → Three bricks READY
```

## Verify the whole stack

```bash
pizeli doctor
# every line ✓, all four capabilities READY, exit 0
```

`doctor` exits non-zero until the full three-brick path is ready — use it as a CI
gate before the E2E.

## Optional: naZelo's hosted service

Nothing above talks to a service. `pizeli run --submit` is the one
command that does, and only when you pass it: it sends a sealed run's chain and
signed statement to `https://api.nazelo.dev` (`--submit-url` or
`$NAZELO_SAAS_URL` to point elsewhere), with the token in `$NAZELO_SAAS_TOKEN`.
The service takes runs from organisations holding a naZelo Critical licence.
With the optional account client installed, `pizeli account`
(`login`, `status`, `logout`) signs in from the terminal; without it the group is
absent. See [Getting started](GETTING-STARTED.md#5-have-the-run-sealed-by-a-third-party).

## Run against a simulated critical peer

Everything above runs the workload against nothing — the default policy is
deny-all. To run it against a PLC, an HL7 listener, a FIX gateway or an
ePassport chip, the matching licensed **PiZeLi Critical** extension is required.
The commercial licence is annual, per organisation and purchased domain, on
[request](https://nazelo.dev/critical/). The licensed wheels are delivered from
`https://pypi.nazelo.dev/`, not PyPI. The product requires a proof-backed GPV
package entitlement as well as a licence key; entering the key alone in a
pip URL will be refused.

Use Python 3.12 for the licensed extension. Install the free engine and the
public Sawabona SDK from ordinary PyPI, then obtain the installer:

```bash
python -m pip install pizeli sawabona-sdk
git clone --depth 1 https://github.com/kionowo/pizeli.git
python pizeli/scripts/install-critical.py
```

If you already have this repository, update it and run
`python scripts/install-critical.py` from its root. The installer asks for
your licence key locally, obtains a short-lived proof-backed GPV grant and
installs the two matching private wheels through the dedicated index. It does
not add another index, put the credential in the command line or change your
pip settings. The temporary credential is removed when installation finishes.

For naZelo Critical alone, use the same installer with the engine-only option:

```bash
python -m pip install nazelo sawabona-sdk
python pizeli/scripts/install-critical.py --engine-only
```

Place the separately issued, signed offline licence token in your local
naZelo licence directory as directed when your order is fulfilled. Only the
domains named by that signed token are enabled. Linux and the relevant
isolation/enforcement backend are still required for actual Critical runs.

**No new command.** Installing it adds its presets to the one you already use:
the package registers them on the `pizeli.presets` entry point, and
`pizeli` picks them up the next time it runs. Uninstall it and the four
built-in presets (`native`, the default, `dev`, `ci` and `untrusted`) are what
is left.

## Run the reproducible demo

```bash
sudo env \
  PATH="/path/to/litatoli/dir:$PATH" \
  PIMATIKA_CLI=/path/to/pimatika-cli \
  examples/ci/run-deterministic.sh
```

It denies `192.0.2.123`, allows a local server, and prints: PimaTika's decisions,
naZelo's own drop count, and a chain that `verify-chain` accepts. See
[docs/CONCLUSIVE-TEST.md](CONCLUSIVE-TEST.md).
