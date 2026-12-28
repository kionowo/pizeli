#!/usr/bin/env python3
"""Install the licensed Critical wheels, using a short-lived GPV package grant.

Requires the free engine (pizeli or nazelo) and sawabona-sdk from PyPI, Python
3.12 and a purchased, domain-scoped licence. The licence is entered locally;
neither it nor the signed grant is passed as a command argument or URL.
"""
from __future__ import annotations

import argparse
import base64
import getpass
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://api.sawabona.dev"
INDEX = "https://pypi.nazelo.dev/"
ENGINE_VERSION = "0.1.1"
BUNDLE_VERSION = "0.1.1"


class InstallRefused(RuntimeError):
    """The service refused or a safe install could not be completed."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        # Do not let a redirect carry the proof or licence to another host.
        return None


def _post(path: str, body: dict) -> dict:
    try:
        request = Request(API + path, method="POST",
                          headers={"Content-Type": "application/json"},
                          data=json.dumps(body).encode())
        with build_opener(_NoRedirect()).open(request, timeout=30) as response:
            result = json.load(response)
    except HTTPError as exc:
        raise InstallRefused(f"Licensing service refused the request (HTTP {exc.code}).") from None
    except (URLError, TimeoutError, ValueError):
        raise InstallRefused("Licensing service could not be reached or returned invalid data.") from None
    if not isinstance(result, dict):
        raise InstallRefused("Licensing service returned invalid data.")
    return result


def install(license_key: str, *, engine_only: bool = False) -> None:
    if sys.version_info[:2] != (3, 12):
        raise InstallRefused("The licensed Critical wheels require Python 3.12.")
    if not license_key or not license_key.startswith("saw_") or not license_key.isascii() or any(
        c.isspace() or c in '.:"' for c in license_key
    ):
        raise InstallRefused("Enter the licence key provided with your purchase.")
    try:
        from sawabona_sdk import LicenseClient
        from sawabona_sdk._crypto import compute_proof
    except ImportError:
        raise InstallRefused("Install sawabona-sdk from PyPI before running this script.") from None
    product = "nazelo-critical" if engine_only else "pizeli-critical"
    wheels = [f"nazelo-critical=={ENGINE_VERSION}"]
    if not engine_only:
        wheels.append(f"pizeli-critical=={BUNDLE_VERSION}")
    with tempfile.TemporaryDirectory(prefix="pizeli-critical-install-") as directory:
        root = Path(directory)
        # Reuse the SDK's actual device fingerprint. Its cache is isolated and
        # never writes to the customer's existing licence cache or settings.
        with LicenseClient(API, license_key, product, cache_dir=root / "cache",
                           enable_telemetry=False) as client:
            device = client._device_hash
        challenge = _post("/api/v1/geometric-proof/challenge", {
            "license_key": license_key, "product_slug": product, "device_hash": device,
        })
        if challenge.get("require_gpv") is not True:
            raise InstallRefused("The expected GPV second-factor challenge was not issued.")
        try:
            proof = compute_proof(license_key, device, challenge["challenge_id"],
                                  challenge["seed"], challenge["ops"],
                                  challenge["proof_version"], True)
        except Exception:
            raise InstallRefused("The SDK could not complete the GPV proof.") from None
        if not proof.get("gpv_proof"):
            raise InstallRefused("The SDK did not return a GPV proof.")
        result = _post("/api/v1/licenses/package-entitlement", {
            "license_key": license_key, "proof": proof, "device_fingerprint": device,
        })
        envelope = result.get("package_entitlement")
        if not isinstance(envelope, dict):
            raise InstallRefused("No proof-backed package entitlement was returned.")
        encoded = base64.urlsafe_b64encode(
            json.dumps(envelope, separators=(",", ":")).encode()
        ).decode().rstrip("=")
        # requests (used by pip) honours NETRC. Only the child gets this
        # temporary file, and it is destroyed even if the install fails.
        netrc = root / "netrc"
        fd = os.open(netrc, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "w", encoding="ascii") as f:
            f.write(f"machine pypi.nazelo.dev login __token__ password {license_key}.{encoded}\n")
        env = {k: v for k, v in os.environ.items() if not k.startswith("PIP_")}
        env["NETRC"] = str(netrc)
        env["PIP_CONFIG_FILE"] = os.devnull
        # No fallback or dependency lookup on the private index. The engine
        # and SDK must already have been installed from ordinary PyPI.
        command = [sys.executable, "-m", "pip", "install", "--no-input",
                   "--no-deps", "--no-cache-dir", "--only-binary=:all:",
                   "--index-url", INDEX, *wheels]
        outcome = subprocess.run(command, env=env, check=False,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        # Don't relay pip output: an unexpected dependency/plugin could emit
        # authentication material. Report only the result and retry guidance.
        if outcome.returncode:
            raise InstallRefused(
                f"Private wheel installation failed (pip exit {outcome.returncode}). "
                "Check your licence, Python 3.12, network access and available release."
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine-only", action="store_true",
                        help="Install naZelo Critical without PiZeLi Critical.")
    args = parser.parse_args()
    if not sys.stdin.isatty():
        print("Run interactively so the licence never appears in shell history.", file=sys.stderr)
        return 2
    try:
        install(getpass.getpass("Critical licence key: ").strip(), engine_only=args.engine_only)
    except (InstallRefused, EOFError, KeyboardInterrupt) as exc:
        print(str(exc) or "Installation cancelled.", file=sys.stderr)
        return 1
    except Exception:
        print("Installation could not be completed safely.", file=sys.stderr)
        return 1
    print("Licensed Critical wheels installed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
