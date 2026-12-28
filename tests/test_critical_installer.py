"""Secure client bootstrap behavior without contacting the licensing service."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from unittest.mock import patch
import pytest

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "install-critical.py"
_spec = importlib.util.spec_from_file_location("critical_installer", _SCRIPT)
installer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(installer)


@pytest.mark.parametrize("engine_only", [False, True])
def test_install_scopes_wheels_and_credentials(monkeypatch, engine_only):
    class FakeClient:
        def __init__(self, *args, **kwargs):
            self._device_hash = "test-device"
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass

    import sys
    from types import SimpleNamespace
    monkeypatch.setattr(installer, "sys", SimpleNamespace(version_info=(3, 12), executable=sys.executable))
    monkeypatch.setitem(sys.modules, "sawabona_sdk", SimpleNamespace(LicenseClient=FakeClient))
    monkeypatch.setitem(sys.modules, "sawabona_sdk._crypto", SimpleNamespace(
        compute_proof=lambda *a: {"challenge_id": "test", "proof": "test", "gpv_proof": "test"}))
    calls = []
    def post(path, body):
        calls.append((path, body))
        if path.endswith("/challenge"):
            return {"require_gpv": True, "challenge_id": "test", "seed": 1,
                    "ops": [], "proof_version": 1}
        return {"package_entitlement": {"payload_b64": "test", "signature": "test"}}
    monkeypatch.setattr(installer, "_post", post)
    paths = []
    def fake_run(command, env, **kwargs):
        assert "https://pypi.nazelo.dev/" in command
        assert "--no-deps" in command
        assert all("saw_internal_test" not in arg for arg in command)
        assert not env.get("PIP_EXTRA_INDEX_URL")
        assert env["PIP_CONFIG_FILE"] == os.devnull
        path = Path(env["NETRC"])
        paths.append(path)
        assert path.stat().st_mode & 0o777 == 0o600
        assert "machine pypi.nazelo.dev" in path.read_text()
        assert "saw_internal_test." in path.read_text()
        assert ("pizeli-critical==0.1.1" in command) is not engine_only
        return SimpleNamespace(returncode=0)
    monkeypatch.setenv("PIP_EXTRA_INDEX_URL", "https://unrelated.invalid")
    monkeypatch.setattr(installer.subprocess, "run", fake_run)
    installer.install("saw_internal_test", engine_only=engine_only)
    assert calls[0][1]["product_slug"] == ("nazelo-critical" if engine_only else "pizeli-critical")
    assert calls[1][1]["proof"]["gpv_proof"] == "test"
    assert not paths[0].exists()


def test_refusal_does_not_invoke_pip(monkeypatch):
    with pytest.raises(installer.InstallRefused):
        installer.install("bad credential")
