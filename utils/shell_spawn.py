"""Spawn a shell command the way ``subprocess`` does for ``shell=True``.

Callers still run a command a person typed or stored in their own config, so
pipes, redirects and interpolation stay with the shell. This module only builds
the argv (or the Windows command line) and the hidden-window startup info that
``Popen(shell=True)`` already used. It does not decide whether a command may run.
"""

from __future__ import annotations

import os
import subprocess
import sys
from typing import Any


def windows_shell_command_line(command: str, comspec: str) -> str:
    """The command line CPython builds for ``Popen(command, shell=True)`` on Windows."""
    return f'{comspec} /c "{command}"'


def _windows_comspec(executable: str | None) -> str:
    if executable:
        return executable
    comspec = os.environ.get("ComSpec")
    if not comspec:
        comspec = os.path.join(os.environ.get("SystemRoot", ""), "System32", "cmd.exe")
    if not os.path.isabs(comspec):
        raise FileNotFoundError("shell not found: neither %ComSpec% nor %SystemRoot% is set")
    return comspec


def shell_spawn(
    command: str,
    *,
    executable: str | None = None,
    startupinfo: Any = None,
) -> tuple[str | list[str], str | None, Any]:
    """Return ``(args, executable, startupinfo)`` matching ``Popen(command, shell=True)``.

    POSIX runs ``/bin/sh -c`` (``/system/bin/sh`` on Android). Windows returns the
    ``ComSpec /c "<command>"`` string and sets ``STARTF_USESHOWWINDOW`` /
    ``SW_HIDE``, which ``shell=True`` applies even when the caller passed no
    startup info.
    """
    if sys.platform == "win32":
        comspec = _windows_comspec(executable)
        info = startupinfo if startupinfo is not None else subprocess.STARTUPINFO()
        info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        info.wShowWindow = subprocess.SW_HIDE
        return windows_shell_command_line(command, comspec), comspec, info
    unix_shell = "/system/bin/sh" if hasattr(sys, "getandroidapilevel") else "/bin/sh"
    if executable:
        unix_shell = executable
    return [unix_shell, "-c", command], executable, None
