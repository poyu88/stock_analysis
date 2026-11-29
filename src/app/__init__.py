"""Stock analysis application package (bootstrap skeleton).

Importing this package must not download market data or start a Dash server.
"""

from __future__ import annotations

from typing import TypedDict

__all__ = [
    "STANDARDS_VERSION",
    "TEMPLATE_COMMIT",
    "TEMPLATE_REPOSITORY",
    "PackageInfo",
    "__version__",
    "get_package_info",
]

__version__ = "0.1.0.dev0"

TEMPLATE_REPOSITORY = "https://github.com/poyu88/python-engineering-template"
TEMPLATE_COMMIT = "9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704"
STANDARDS_VERSION = "1.1.0-template"


class PackageInfo(TypedDict):
    """Provenance metadata exposed for bootstrap verification."""

    name: str
    version: str
    template_repository: str
    template_commit: str
    standards_version: str


def get_package_info() -> PackageInfo:
    """Return package identity and governance provenance.

    Returns:
        Typed mapping used by bootstrap tests and documentation checks.
    """
    return {
        "name": "stock_analysis",
        "version": __version__,
        "template_repository": TEMPLATE_REPOSITORY,
        "template_commit": TEMPLATE_COMMIT,
        "standards_version": STANDARDS_VERSION,
    }
