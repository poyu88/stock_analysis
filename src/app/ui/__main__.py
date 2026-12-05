"""Launch entry: ``python -m app.ui`` (does not run on ``import app``)."""

from __future__ import annotations

from app.ui.create_app import create_app


def main() -> int:
    """Start the local Dash server on 127.0.0.1 (non-debug).

    Returns:
        Process exit code (0 after server stops).
    """
    app = create_app()
    # Bind localhost only; debug disabled (SPEC §9 / NFR-05).
    app.run(host="127.0.0.1", port=8055, debug=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
