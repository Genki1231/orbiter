"""Entry point for `python -m orbiter_app`.

Phase 0 (on-device verification) is not complete, so no application logic
exists yet. This placeholder reports that state instead of raising an
ImportError, which makes the package layout verifiable on its own.
"""

import sys

from orbiter_app import __version__


def main() -> int:
    """Report the current project state and exit successfully."""
    print(f"Orbiter {__version__} - not implemented yet.")
    print("Phase 0 verification must be completed first.")
    print("See docs/phase0_checklist.md for the outstanding items.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
