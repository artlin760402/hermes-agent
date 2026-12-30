"""``type: exec`` quick commands spawn an explicit shell argv and ignore chat arguments."""

import subprocess
import sys

import pytest

from gateway.run_inbound_hooks import GatewayInboundHooksMixin
from utils.shell_spawn import shell_spawn


@pytest.mark.platforms("posix")
def test_posix_exec_spawn_matches_popen_shell_true():
    args, executable, startupinfo = shell_spawn("printf hi")
    assert executable is None
    assert startupinfo is None
    assert args == ["/bin/sh", "-c", "printf hi"]


@pytest.mark.platforms("windows")
def test_windows_exec_spawn_keeps_cmd_command_line(monkeypatch):
    monkeypatch.setenv("ComSpec", r"C:\Windows\System32\cmd.exe")
    args, executable, startupinfo = shell_spawn('echo "hi there"')
    assert executable == r"C:\Windows\System32\cmd.exe"
    assert args == r'C:\Windows\System32\cmd.exe /c "echo "hi there""'
    assert startupinfo is not None
    assert startupinfo.wShowWindow == subprocess.SW_HIDE


@pytest.mark.asyncio
async def test_exec_quick_command_does_not_insert_chat_arguments():
    runner = GatewayInboundHooksMixin()
    runner.config = {"quick_commands": {"probe": {"type": "exec", "command": "printf config-only"}}}
    runner._draining = False
    runner._check_slash_access = lambda source, command: None

    class Event:
        text = "/probe ; echo chat-injected"

        def get_command_args(self):
            return "; echo chat-injected"

    handled, reply, _command = await runner._hm_dispatch_quick_and_plugin_commands(Event(), object(), "probe")
    assert handled is True
    assert reply == "config-only"
    assert "chat-injected" not in (reply or "")
