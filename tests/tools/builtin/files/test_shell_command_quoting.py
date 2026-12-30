"""CWE-78 regression: command names reach the shell as one literal argument."""

from tools.builtin.files.operations import Shell


class _StubEnv:
    is_local = False
    uses_host_filesystem = False
    cwd = "/repo"

    def __init__(self):
        self.commands: list[str] = []

    def execute(self, command, **kwargs):
        self.commands.append(command)
        return {"output": "", "returncode": 1}


def test_has_command_quotes_injection_payload_as_literal_name():
    env = _StubEnv()
    shell = Shell(env)

    assert shell.has_command("ls; echo pwned") is False
    assert env.commands == ["command -v 'ls; echo pwned' >/dev/null 2>&1 && echo 'yes'"]


def test_has_command_quotes_embedded_single_quote():
    env = _StubEnv()
    shell = Shell(env)

    assert shell.has_command("x'; echo pwned; '") is False
    assert env.commands == [
        "command -v 'x'\"'\"'; echo pwned; '\"'\"'' >/dev/null 2>&1 && echo 'yes'"
    ]
