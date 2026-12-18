"""Entry point for the standalone binary (PyInstaller). Same CLI as `devready`."""

import os
import sys

from devready.cli import main


def restore_library_path(env=os.environ) -> None:
    """Undo PyInstaller's library path change, so git, node, ... load their own system libraries.

    The bootloader points LD_LIBRARY_PATH (Linux) at the bundled files and keeps the old value
    in LD_LIBRARY_PATH_ORIG; every tool DevReady runs would inherit it.
    """
    if not getattr(sys, "frozen", False):
        return
    original = env.get("LD_LIBRARY_PATH_ORIG")
    if original is None:
        env.pop("LD_LIBRARY_PATH", None)
    else:
        env["LD_LIBRARY_PATH"] = original


if __name__ == "__main__":
    restore_library_path()
    sys.exit(main())
