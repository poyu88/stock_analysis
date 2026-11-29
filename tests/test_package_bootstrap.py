"""T01 bootstrap tests for the installable app package."""

from __future__ import annotations

import hashlib
import importlib
import subprocess
import sys
from pathlib import Path

import pytest

import app
from app import get_package_info

REPO_ROOT = Path(__file__).resolve().parents[1]
PROTOTYPE_RELATIVE = Path("input") / "reference" / "stock_python_test_20261125.py"
EXPECTED_PROTOTYPE_SHA256 = "767574ce92528f26eca82da3abac5ad9352b870411b82e115b77aa826827d253"


def _configured_prototype_path() -> Path:
    """Return the configured prototype path (file may be absent in CI)."""
    return REPO_ROOT / PROTOTYPE_RELATIVE


def test_import_app_exposes_version_and_template_provenance() -> None:
    info = get_package_info()
    assert info["name"] == "stock_analysis"
    assert info["version"] == app.__version__
    assert info["template_commit"] == ("9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704")
    assert info["standards_version"] == "1.1.0-template"


def test_import_app_does_not_bind_network_or_dash_modules() -> None:
    """Importing app must not pull Dash/yfinance (business deps not installed yet)."""
    assert "dash" not in sys.modules
    assert "yfinance" not in sys.modules
    importlib.reload(app)
    assert "dash" not in sys.modules
    assert "yfinance" not in sys.modules


def test_main_module_import_does_not_start_server() -> None:
    main = importlib.import_module("app.__main__")
    assert callable(main.main)
    assert main.main() == 0


def test_runtime_python_is_3_11() -> None:
    assert sys.version_info[:2] == (3, 11)


def test_prototype_reference_path_is_outside_app_package() -> None:
    """CI-reproducible layout check: configured path is outside ``src/app``.

    Does not require the private prototype file to exist on disk.
    """
    app_root = Path(app.__file__).resolve().parent
    src_app = (REPO_ROOT / "src" / "app").resolve()
    prototype = _configured_prototype_path().resolve()

    assert prototype.name == "stock_python_test_20261125.py"
    assert prototype.parent.name == "reference"
    assert prototype.parent.parent.name == "input"
    assert app_root not in prototype.parents
    assert src_app not in prototype.parents
    assert src_app != prototype


def test_prototype_reference_sha256_when_private_copy_present() -> None:
    """Private source-integrity check; missing file is unavailable, not PASS.

    Skip means the SHA contract was not executed. It must not be treated as
    source-integrity PASS (see docs/VERIFICATION_PENDING.md).
    """
    path = _configured_prototype_path()
    if not path.is_file():
        pytest.skip(
            "PRIVATE_FIXTURE_UNAVAILABLE: prototype SHA check not executed; "
            "skip ≠ source-integrity PASS"
        )
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == EXPECTED_PROTOTYPE_SHA256


def test_uv_reports_python_3_11() -> None:
    result = subprocess.run(
        [
            "uv",
            "run",
            "--locked",
            "python",
            "-c",
            "import sys; print(sys.version_info[:2])",
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "(3, 11)"
