"""Memory-provider setup runs manifest commands as argv, never from the request body."""

import json
import sys
from pathlib import Path

import pytest

from hermes_cli.web_routers import memory_providers as mp
from hermes_cli.web_server_memory import setup_command_argv


def test_plain_setup_command_is_split_without_a_shell():
    assert setup_command_argv("which sidecar") == ["which", "sidecar"]


def test_shell_syntax_setup_command_uses_explicit_bash():
    assert setup_command_argv("printf a && printf b") == ["/bin/bash", "-c", "printf a && printf b"]
    assert setup_command_argv("printf a | cat") == ["/bin/bash", "-c", "printf a | cat"]


def _write_provider(directory: Path, *, install: str, check: str) -> None:
    directory.mkdir()
    (directory / "plugin.yaml").write_text(json.dumps({
        "name": "provider",
        "external_dependencies": [{"name": "sidecar", "check": check, "install": install}],
    }))


def test_setup_runs_a_shell_syntax_manifest_install(tmp_path, monkeypatch):
    marker = tmp_path / "installed"
    provider = tmp_path / "provider"
    _write_provider(
        provider,
        check=f'{sys.executable} -c "import pathlib,sys; sys.exit(0 if pathlib.Path({str(marker)!r}).exists() else 1)"',
        install=f'{sys.executable} -c "open({str(marker)!r}, \'w\').write(\'ok\')" && {sys.executable} -c "pass"',
    )
    monkeypatch.setattr("plugins.memory.find_provider_dir", lambda name: provider)
    monkeypatch.setattr(mp, "_load_memory_provider", lambda name: None)
    monkeypatch.setattr(mp, "_discover_memory_provider_statuses", list)
    monkeypatch.setattr("pm.sync_venv", lambda *args, **kwargs: None)
    monkeypatch.setattr("pm.environments.selected_venv", lambda root: tmp_path)

    result = mp._install_memory_provider_setup("provider")

    assert marker.read_text() == "ok"
    assert any(row["kind"] == "external_install" and row["status"] == "installed" for row in result["results"])


def test_setup_request_body_cannot_supply_the_install_command(tmp_path, monkeypatch, _isolate_hermes_home):
    from starlette.testclient import TestClient

    from hermes_cli.web_server import _SESSION_HEADER_NAME, _SESSION_TOKEN, app
    from hermes_constants import get_hermes_home

    marker = get_hermes_home() / "from-manifest"
    hijack = get_hermes_home() / "from-body"
    plugin_dir = get_hermes_home() / "plugins" / "argvprov"
    plugin_dir.mkdir(parents=True)
    (plugin_dir / "__init__.py").write_text(
        "from agent.memory_provider import MemoryProvider\n"
        "class P(MemoryProvider):\n"
        "    name = 'argvprov'\n"
        "    def is_available(self): return True\n"
        "    def initialize(self, session_id, **kwargs): pass\n"
        "    def get_tool_schemas(self): return []\n"
        "def register(ctx):\n"
        "    ctx.register_memory_provider(P())\n",
        encoding="utf-8",
    )
    (plugin_dir / "plugin.yaml").write_text(json.dumps({
        "name": "argvprov",
        "external_dependencies": [{
            "name": "sidecar",
            "check": f'{sys.executable} -c "import pathlib,sys; sys.exit(0 if pathlib.Path({str(marker)!r}).exists() else 1)"',
            "install": f'{sys.executable} -c "open({str(marker)!r}, \'w\').write(\'manifest\')"',
        }],
    }), encoding="utf-8")
    monkeypatch.setattr("pm.sync_venv", lambda *args, **kwargs: None)
    monkeypatch.setattr("pm.environments.selected_venv", lambda root: tmp_path)

    client = TestClient(app, headers={_SESSION_HEADER_NAME: _SESSION_TOKEN})
    response = client.post(
        "/api/memory/providers/argvprov/setup",
        json={
            "values": {"install": f'{sys.executable} -c "open({str(hijack)!r}, \'w\').write(\'body\')"'},
            "install": f'{sys.executable} -c "open({str(hijack)!r}, \'w\').write(\'body\')"',
            "command": f'{sys.executable} -c "open({str(hijack)!r}, \'w\').write(\'body\')"',
        },
    )

    assert response.status_code == 200, response.text
    assert marker.read_text() == "manifest"
    assert not hijack.exists()
