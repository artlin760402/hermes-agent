"""The shared shell spawn matches ``Popen(shell=True)`` for pipes, status and timeout."""

import subprocess
import sys

import pytest

from utils.shell_spawn import shell_spawn, windows_shell_command_line


def test_windows_command_line_matches_cpython_shell_true():
    assert windows_shell_command_line('echo "hi there"', r"C:\Windows\System32\cmd.exe") == (
        r'C:\Windows\System32\cmd.exe /c "echo "hi there""'
    )


@pytest.mark.platforms("posix")
def test_posix_spawn_matches_popen_shell_true():
    args, executable, startupinfo = shell_spawn("printf hi")
    assert args == ["/bin/sh", "-c", "printf hi"]
    assert executable is None
    assert startupinfo is None


@pytest.mark.platforms("posix")
def test_shell_spawn_keeps_pipes_redirects_and_and_or(tmp_path):
    args, executable, startupinfo = shell_spawn("printf 'a\\nb\\n' | grep b > out.txt && printf done")
    completed = subprocess.run(
        args, executable=executable, startupinfo=startupinfo, cwd=tmp_path,
        capture_output=True, text=True, timeout=5, check=False,
    )
    assert completed.returncode == 0
    assert completed.stdout == "done"
    assert (tmp_path / "out.txt").read_text() == "b\n"


@pytest.mark.platforms("posix")
def test_shell_spawn_preserves_exit_code():
    args, executable, startupinfo = shell_spawn("exit 7")
    completed = subprocess.run(
        args, executable=executable, startupinfo=startupinfo,
        capture_output=True, text=True, timeout=5, check=False,
    )
    assert completed.returncode == 7


@pytest.mark.platforms("posix")
def test_shell_spawn_timeout_raises():
    args, executable, startupinfo = shell_spawn("sleep 30")
    with pytest.raises(subprocess.TimeoutExpired):
        subprocess.run(
            args, executable=executable, startupinfo=startupinfo,
            capture_output=True, text=True, timeout=2, check=False,
        )


def test_shell_spawn_runs_the_same_command_string_the_caller_passed():
    command = f"{sys.executable} -c \"print('kept')\""
    args, executable, startupinfo = shell_spawn(command)
    completed = subprocess.run(
        args, executable=executable, startupinfo=startupinfo,
        capture_output=True, text=True, timeout=5, check=False,
    )
    assert completed.returncode == 0
    assert completed.stdout.strip() == "kept"
