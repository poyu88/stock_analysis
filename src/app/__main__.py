"""CLI entry for ``python -m app``.

Importing this module must not start a server. Calling ``main`` only prints
bootstrap guidance and exits successfully.
"""

from __future__ import annotations

from app import TEMPLATE_COMMIT, __version__, get_package_info


def main() -> int:
    """Print bootstrap status and return a success exit code.

    Returns:
        Always ``0`` during T01; business CLI commands are not implemented yet.
    """
    info = get_package_info()
    print(
        "stock_analysis bootstrap "
        f"version={__version__} "
        f"template_commit={TEMPLATE_COMMIT} "
        f"standards={info['standards_version']}"
    )
    print("Business UI/CLI is not started by import or by this bootstrap entrypoint.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
