from importlib import metadata
from click.testing import CliRunner

import nazelo_trust
import pizeli
from nazelo_trust.cli import main
from nazelo_trust import _baseline

def test_public_api_is_identical():
    assert pizeli.TrustRun is nazelo_trust.TrustRun
    assert pizeli.__version__ == nazelo_trust.__version__ == "0.1.1"

def test_distribution_and_commands():
    distribution = metadata.distribution("pizeli")
    assert distribution.version == pizeli.__version__
    assert set(distribution.metadata["Requires-Python"].split(",")) == {">=3.12", "<3.15"}
    commands = {entry.name: entry.value for entry in distribution.entry_points
                if entry.group == "console_scripts"}
    assert commands["pizeli"] == commands["nazelo-trust"]
    assert _baseline.versions()["pizeli"] == pizeli.__version__
    result = CliRunner().invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "PiZeLi 0.1.1" in result.output
