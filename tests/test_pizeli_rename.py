from importlib import metadata, util
from click.testing import CliRunner

import pizeli
from pizeli.cli import main
from pizeli import _baseline

def test_public_api_is_native():
    assert pizeli.TrustRun.__module__ == "pizeli.run"
    assert pizeli.__version__ == "0.1.2"
    assert util.find_spec("nazelo_" + "trust") is None

def test_distribution_and_commands():
    distribution = metadata.distribution("pizeli")
    assert distribution.version == pizeli.__version__
    assert set(distribution.metadata["Requires-Python"].split(",")) == {">=3.12", "<3.15"}
    commands = {entry.name: entry.value for entry in distribution.entry_points
                if entry.group == "console_scripts"}
    assert commands == {"pizeli": "pizeli.cli:trust_main"}
    assert _baseline.versions()["pizeli"] == pizeli.__version__
    result = CliRunner().invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "PiZeLi 0.1.2" in result.output
